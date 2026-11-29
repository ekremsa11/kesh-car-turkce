import re
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None


ROOT = Path(".")


def clean_car_assets():
    if Image is None:
        return

    candidates = [ROOT / "car_off.png", ROOT / "car_on.png"]
    for p in ROOT.rglob("car_off.png"):
        if p not in candidates:
            candidates.append(p)
    for p in ROOT.rglob("car_on.png"):
        if p not in candidates:
            candidates.append(p)

    for img_path in candidates:
        if not img_path.exists():
            continue
        im = Image.open(img_path).convert("RGBA")
        px = im.load()
        w, h = im.size

        # Köşeler siyah/koyu ise dış arka planı saydam yap; zaten şeffafsa dokunma
        corners = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
        dark_corners = sum(
            1 for x, y in corners if px[x, y][0] < 45 and px[x, y][1] < 45 and px[x, y][2] < 45
        )
        if dark_corners == 0:
            im.save(img_path, "PNG")
            continue

        visited = [[False] * w for _ in range(h)]
        stack = []
        for sx, sy in corners:
            r, g, b, _ = px[sx, sy]
            if r < 45 and g < 45 and b < 45:
                stack.append((sx, sy))
                visited[sy][sx] = True

        while stack:
            x, y = stack.pop()
            r, g, b, a = px[x, y]
            if r < 55 and g < 55 and b < 55:
                px[x, y] = (r, g, b, 0)
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                        nr, ng, nb, _ = px[nx, ny]
                        if nr < 65 and ng < 65 and nb < 65:
                            visited[ny][nx] = True
                            stack.append((nx, ny))
            elif r < 95 and g < 95 and b < 95:
                lum = (r + g + b) / 3.0
                new_a = int(max(0, min(255, ((lum - 45.0) / 50.0) * 255)))
                px[x, y] = (r, g, b, min(a, new_a))

        im.save(img_path, "PNG")


def ensure_visual_weather_classes():
    java_files = [p for p in ROOT.rglob("*.java") if "build" not in p.parts]
    if not java_files:
        return

    sample = java_files[0]
    pkg_match = re.search(
        r"^\s*package\s+([a-zA-Z0-9_.]+)\s*;",
        sample.read_text(encoding="utf-8", errors="ignore"),
        re.M,
    )
    pkg = pkg_match.group(1) if pkg_match else "com.kesh.carlauncher"
    pkg_dir = sample.parent

    icon_java = pkg_dir / "AnimatedWeatherIconView.java"
    icon_code = f"""package {pkg};

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.util.AttributeSet;
import android.view.View;
import android.view.animation.LinearInterpolator;

public class AnimatedWeatherIconView extends View {{

    private int weatherCode = 0;
    private boolean isNight = false;
    private float phase = 0f;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final RectF oval = new RectF();

    public AnimatedWeatherIconView(Context context) {{
        super(context);
        init();
    }}

    public AnimatedWeatherIconView(Context context, AttributeSet attrs) {{
        super(context, attrs);
        init();
    }}

    private void init() {{
        ValueAnimator anim = ValueAnimator.ofFloat(0f, 1f);
        anim.setDuration(2400);
        anim.setRepeatCount(ValueAnimator.INFINITE);
        anim.setInterpolator(new LinearInterpolator());
        anim.addUpdateListener(a -> {{
            phase = (float) a.getAnimatedValue();
            invalidate();
        }});
        anim.start();
    }}

    public void setWeather(int code, boolean night) {{
        this.weatherCode = code;
        this.isNight = night;
        invalidate();
    }}

    @Override
    protected void onDraw(Canvas canvas) {{
        super.onDraw(canvas);
        float w = getWidth();
        float h = getHeight();
        if (w <= 0 || h <= 0) return;

        float cx = w * 0.5f;
        float cy = h * 0.5f;
        float r = Math.min(w, h) * 0.26f;
        float bob = (float) Math.sin(phase * Math.PI * 2.0) * (h * 0.04f);

        if (weatherCode <= 2) {{
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(isNight ? Color.parseColor("#E2E8F0") : Color.parseColor("#FBBF24"));
            canvas.drawCircle(cx, cy + bob, r * 1.15f, paint);

            if (!isNight) {{
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(Math.max(2f, h * 0.06f));
                float pulse = 1f + 0.15f * (float) Math.sin(phase * Math.PI * 2.0);
                for (int i = 0; i < 8; i++) {{
                    double ang = i * Math.PI / 4.0 + phase * Math.PI * 0.5;
                    float x1 = cx + (float) Math.cos(ang) * r * 1.35f * pulse;
                    float y1 = cy + bob + (float) Math.sin(ang) * r * 1.35f * pulse;
                    float x2 = cx + (float) Math.cos(ang) * r * 1.75f * pulse;
                    float y2 = cy + bob + (float) Math.sin(ang) * r * 1.75f * pulse;
                    canvas.drawLine(x1, y1, x2, y2, paint);
                }}
            }}
        }}

        if (weatherCode >= 1) {{
            float cloudY = cy + (weatherCode <= 2 ? h * 0.10f : bob * 0.5f);
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(weatherCode >= 51 ? Color.parseColor("#94A3B8") : Color.parseColor("#F8FAFC"));

            oval.set(cx - r * 1.3f, cloudY - r * 0.4f, cx + r * 1.3f, cloudY + r * 0.65f);
            canvas.drawRoundRect(oval, r * 0.5f, r * 0.5f, paint);
            canvas.drawCircle(cx - r * 0.45f, cloudY - r * 0.35f, r * 0.65f, paint);
            canvas.drawCircle(cx + r * 0.35f, cloudY - r * 0.50f, r * 0.78f, paint);

            if ((weatherCode >= 51 && weatherCode <= 67) || (weatherCode >= 80 && weatherCode <= 82) || weatherCode >= 95) {{
                paint.setColor(Color.parseColor("#38BDF8"));
                paint.setStrokeWidth(Math.max(2f, h * 0.055f));
                float dropOffset = phase * (h * 0.22f);
                for (int i = -1; i <= 1; i++) {{
                    float rx = cx + i * r * 0.65f;
                    float ry = cloudY + r * 0.85f + dropOffset;
                    canvas.drawLine(rx, ry, rx - r * 0.15f, ry + h * 0.11f, paint);
                }}
            }}

            if ((weatherCode >= 71 && weatherCode <= 77) || (weatherCode >= 85 && weatherCode <= 86)) {{
                paint.setColor(Color.WHITE);
                float snowY = cloudY + r * 0.9f + phase * (h * 0.20f);
                for (int i = -1; i <= 1; i++) {{
                    float sx = cx + i * r * 0.65f + (float) Math.sin(phase * Math.PI * 2 + i) * 3f;
                    canvas.drawCircle(sx, snowY, Math.max(2.5f, h * 0.05f), paint);
                }}
            }}
        }}
    }}
}}
"""
    icon_java.write_text(icon_code, encoding="utf-8")


def attach_weather_icon_to_layouts():
    for xml_path in ROOT.rglob("*.xml"):
        if "build" in xml_path.parts or "layout" not in str(xml_path):
            continue
        content = xml_path.read_text(encoding="utf-8", errors="ignore")
        if "AnimatedWeatherIconView" in content:
            continue
        if "weather" in content.lower() and ("LinearLayout" in content or "RelativeLayout" in content or "ConstraintLayout" in content):
            pkg_match = re.search(
                r'package="([a-zA-Z0-9_.]+)"',
                (ROOT / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8", errors="ignore")
            ) if (ROOT / "app/src/main/AndroidManifest.xml").exists() else None
            pkg = pkg_match.group(1) if pkg_match else "com.kesh.carlauncher"
            widget = (
                f"\n    <{pkg}.AnimatedWeatherIconView\n"
                f'        android:id="@+id/animated_weather_icon"\n'
                f'        android:layout_width="32dp"\n'
                f'        android:layout_height="32dp"\n'
                f'        android:layout_marginEnd="8dp" />'
            )
            new_content = re.sub(r"(<TextView[^>]*weather[^>]*/>)", widget + r"\n    \1", content, count=1, flags=re.I)
            if new_content != content:
                xml_path.write_text(new_content, encoding="utf-8")


def wire_visual_weather_in_ui():
    for file_path in ROOT.rglob("*.java"):
        if "build" in file_path.parts:
            continue
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        if "weather" not in content.lower() or "AnimatedWeatherIconView" in content:
            continue

        if "void updateWeatherUI" in content or "private void updateWeatherUI" in content:
            hook = (
                "\n        try {\n"
                "            android.view.View wv = findViewById(getResources().getIdentifier(\"animated_weather_icon\", \"id\", getPackageName()));\n"
                "            if (wv instanceof AnimatedWeatherIconView) {\n"
                "                int hr = java.util.Calendar.getInstance().get(java.util.Calendar.HOUR_OF_DAY);\n"
                "                ((AnimatedWeatherIconView) wv).setWeather(currentWeatherCode, hr < 6 || hr >= 19);\n"
                "            }\n"
                "        } catch (Exception ignored) {}\n"
            )
            new_content = re.sub(
                r"((?:private\s+|public\s+|protected\s+)?void\s+updateWeatherUI\s*\([^)]*\)\s*\{)",
                r"\1" + hook,
                content,
                count=1,
            )
            if new_content != content:
                file_path.write_text(new_content, encoding="utf-8")


def localize_turkish_ui():
    replacements = {
        '"Offline Maps"': '"Çevrimdışı Haritalar"',
        '"Offline map"': '"Çevrimdışı harita"',
        '"Download Map"': '"Harita İndir"',
        '"Download map"': '"Harita indir"',
        '"Downloading map..."': '"Harita indiriliyor..."',
        '"Downloading..."': '"İndiriliyor..."',
        '"Map downloaded"': '"Harita indirildi"',
        '"No map data"': '"Harita verisi yok"',
        '"No maps downloaded"': '"İndirilmiş harita yok"',
        '"Search location"': '"Konum ara"',
        '"Search map"': '"Haritada ara"',
        '"Current location"': '"Mevcut konum"',
        '"My location"': '"Konumum"',
        '"Recenter"': '"Merkezle"',
        '"Center"': '"Ortala"',
        '"Zoom in"': '"Yakınlaştır"',
        '"Zoom out"': '"Uzaklaştır"',
        '"Route"': '"Rota"',
        '"Calculate route"': '"Rota hesapla"',
        '"Start navigation"': '"Navigasyonu başlat"',
        '"Stop navigation"': '"Navigasyonu durdur"',
        '"Rerouting..."': '"Rota yeniden hesaplanıyor..."',
        '"Arrived"': '"Varış noktasına ulaşıldı"',
        '"GPS signal lost"': '"GPS sinyali kayboldu"',
        '"Waiting for GPS..."': '"GPS bekleniyor..."',
        '"Turn left"': '"Sola dön"',
        '"Turn right"': '"Sağa dön"',
        '"Keep straight"': '"Düz devam et"',
        '"Meters"': '"Metre"',
        '"Kilometers"': '"Kilometre"',
        '"Clear sky"': '"Açık"',
        '"Mostly clear"': '"Az bulutlu"',
        '"Partly cloudy"': '"Parçalı bulutlu"',
        '"Overcast"': '"Kapalı"',
        '"Fog"': '"Sisli"',
        '"Drizzle"': '"Çiseleyen yağmur"',
        '"Rain"': '"Yağmurlu"',
        '"Snow"': '"Karlı"',
        '"Thunderstorm"': '"Gök gürültülü"',
        '"Loading..."': '"Yükleniyor..."',
        '"Cancel"': '"İptal"',
        '"Save"': '"Kaydet"',
        '"Delete"': '"Sil"',
        '"Select app"': '"Uygulama seç"',
        '"Choose application"': '"Uygulama seçin"',
        ">Offline Maps<": ">Çevrimdışı Haritalar<",
        ">Download Map<": ">Harita İndir<",
        ">Search location<": ">Konum ara<",
        ">Navigation<": ">Navigasyon<",
        ">Settings<": ">Ayarlar<",
        ">Weather<": ">Hava Durumu<",
        ">Select app<": ">Uygulama seç<",
        ">Cancel<": ">İptal<",
        ">Save<": ">Kaydet<",
    }

    target_exts = {".java", ".kt", ".xml"}
    for file_path in ROOT.rglob("*"):
        if not file_path.is_file() or file_path.suffix.lower() not in target_exts:
            continue
        if "build" in file_path.parts or ".git" in file_path.parts:
            continue

        content = file_path.read_text(encoding="utf-8", errors="ignore")
        new_content = content

        for eng, tr in replacements.items():
            new_content = new_content.replace(eng, tr)

        if any(k in file_path.name for k in ("Map", "Offline", "Nav", "Weather", "Home")):
            new_content = re.sub(r'"Offline map([^"]*)"', r'"Çevrimdışı harita\1"', new_content, flags=re.I)
            new_content = re.sub(r'"Download([^"]*map[^"]*)"', r'"Harita indir"', new_content, flags=re.I)

        if new_content != content:
            file_path.write_text(new_content, encoding="utf-8")


def main():
    clean_car_assets()
    ensure_visual_weather_classes()
    attach_weather_icon_to_layouts()
    wire_visual_weather_in_ui()
    localize_turkish_ui()


if __name__ == "__main__":
    main()
