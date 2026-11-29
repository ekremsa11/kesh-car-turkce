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


def ensure_weather_icon_class(pkg: str, pkg_dir: Path):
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

    private int weatherCode = 3;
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
        float r = Math.min(w, h) * 0.25f;
        float bob = (float) Math.sin(phase * Math.PI * 2.0) * (h * 0.04f);

        if (weatherCode <= 2) {{
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(isNight ? Color.parseColor("#E2E8F0") : Color.parseColor("#FBBF24"));
            canvas.drawCircle(cx, cy + bob, r * 1.15f, paint);
        }}

        if (weatherCode >= 1) {{
            float cloudY = cy + (weatherCode <= 2 ? h * 0.08f : bob * 0.5f);
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(weatherCode >= 51 ? Color.parseColor("#94A3B8") : Color.parseColor("#F8FAFC"));

            oval.set(cx - r * 1.3f, cloudY - r * 0.4f, cx + r * 1.3f, cloudY + r * 0.65f);
            canvas.drawRoundRect(oval, r * 0.5f, r * 0.5f, paint);
            canvas.drawCircle(cx - r * 0.45f, cloudY - r * 0.35f, r * 0.65f, paint);
            canvas.drawCircle(cx + r * 0.35f, cloudY - r * 0.50f, r * 0.78f, paint);

            if ((weatherCode >= 51 && weatherCode <= 67) || (weatherCode >= 80 && weatherCode <= 82) || weatherCode >= 95) {{
                paint.setColor(Color.parseColor("#38BDF8"));
                paint.setStrokeWidth(Math.max(2f, h * 0.055f));
                float dropOffset = phase * (h * 0.20f);
                for (int i = -1; i <= 1; i++) {{
                    float rx = cx + i * r * 0.65f;
                    float ry = cloudY + r * 0.85f + dropOffset;
                    canvas.drawLine(rx, ry, rx - r * 0.15f, ry + h * 0.10f, paint);
                }}
            }}

            if ((weatherCode >= 71 && weatherCode <= 77) || (weatherCode >= 85 && weatherCode <= 86)) {{
                paint.setColor(Color.WHITE);
                float snowY = cloudY + r * 0.9f + phase * (h * 0.18f);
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


def ensure_weather_strip_in_layouts(pkg: str):
    for xml_path in ROOT.rglob("*.xml"):
        if "build" in xml_path.parts or "layout" not in str(xml_path):
            continue
        content = xml_path.read_text(encoding="utf-8", errors="ignore")
        if "weather_above_music_strip" in content:
            continue

        # Müzik kartı veya rightPanel/music id'li görünümün üstüne şerit ekle
        if "music" in content.lower():
            strip_xml = (
                f"\n    <LinearLayout\n"
                f'        android:id="@+id/weather_above_music_strip"\n'
                f'        android:layout_width="match_parent"\n'
                f'        android:layout_height="wrap_content"\n'
                f'        android:layout_marginBottom="8dp"\n'
                f'        android:gravity="center_vertical"\n'
                f'        android:orientation="horizontal"\n'
                f'        android:padding="8dp">\n'
                f'        <{pkg}.AnimatedWeatherIconView\n'
                f'            android:id="@+id/animated_weather_icon"\n'
                f'            android:layout_width="28dp"\n'
                f'            android:layout_height="28dp"\n'
                f'            android:layout_marginEnd="8dp" />\n'
                f'        <TextView\n'
                f'            android:id="@+id/weather_strip_text"\n'
                f'            android:layout_width="wrap_content"\n'
                f'            android:layout_height="wrap_content"\n'
                f'            android:text="Hava Durumu"\n'
                f'            android:textColor="#FFFFFF"\n'
                f'            android:textSize="14sp" />\n'
                f"    </LinearLayout>\n"
            )
            new_content = re.sub(
                r'(<[^>]+id="@\+id/[^"]*music[^"]*"[^>]*>)',
                strip_xml + r"\1",
                content,
                count=1,
                flags=re.I,
            )
            if new_content != content:
                xml_path.write_text(new_content, encoding="utf-8")


def patch_sources():
    java_files = [p for p in ROOT.rglob("*.java") if "build" not in p.parts]
    if not java_files:
        return

    pkg_match = re.search(
        r"^\s*package\s+([a-zA-Z0-9_.]+)\s*;",
        java_files[0].read_text(encoding="utf-8", errors="ignore"),
        re.M,
    )
    pkg = pkg_match.group(1) if pkg_match else "com.kesh.carlauncher"
    ensure_weather_icon_class(pkg, java_files[0].parent)
    ensure_weather_strip_in_layouts(pkg)

    string_map = {
        "MY CAR": "ARABAM",
        "Your car": "Fiat Linea 2012",
        "Tap Edit to add its name and a photo": "16 ALJ 169 • Gümüş",
        "Edit": "Düzenle",
        "TRIP": "YOLCULUK",
        "DRIVING": "SÜRÜŞ",
        "TOP SPEED": "EN YÜKSEK HIZ",
        "TOTAL": "TOPLAM",
        "No trip right now - measured by Kesh Car's GPS": "Aktif yolculuk yok - GPS ile ölçülüyor",
        "No network": "Ağ Yok",
        "Off": "Kapalı",
        "Overcast": "Kapalı",
        "Clear sky": "Açık",
        "Partly cloudy": "Parçalı Bulutlu",
        "Rain": "Yağmurlu",
        "Snow": "Karlı",
        "MUSIC": "MÜZİK",
        "See what's playing": "Çalan parçayı gör",
        "Tap to allow notification access": "Bildirim erişimine izin verin",
        "Offline Maps": "Çevrimdışı Haritalar",
        "Offline map": "Çevrimdışı harita",
        "Download Map": "Harita İndir",
        "Download map": "Harita indir",
        "Downloading map...": "Harita indiriliyor...",
        "Downloading...": "İndiriliyor...",
        "Map downloaded": "Harita indirildi",
        "No map data": "Harita verisi yok",
        "No maps downloaded": "İndirilmiş harita yok",
        "Search location": "Konum ara",
        "Search map": "Haritada ara",
        "Current location": "Mevcut konum",
        "My location": "Konumum",
        "Recenter": "Merkezle",
        "Center": "Ortala",
        "Zoom in": "Yakınlaştır",
        "Zoom out": "Uzaklaştır",
        "Route": "Rota",
        "Calculate route": "Rota hesapla",
        "Start navigation": "Navigasyonu başlat",
        "Stop navigation": "Navigasyonu durdur",
        "Rerouting...": "Rota yeniden hesaplanıyor...",
        "Arrived": "Varış noktasına ulaşıldı",
        "GPS signal lost": "GPS sinyali kayboldu",
        "Waiting for GPS...": "GPS bekleniyor...",
        "Turn left": "Sola dön",
        "Turn right": "Sağa dön",
        "Keep straight": "Düz devam et",
        "Meters": "Metre",
        "Kilometers": "Kilometre",
        "Loading...": "Yükleniyor...",
        "Cancel": "İptal",
        "Save": "Kaydet",
        "Delete": "Sil",
        "Select app": "Uygulama seç",
        "Choose application": "Uygulama seçin",
    }

    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".java", ".kt", ".xml"}:
            continue
        if "build" in path.parts or ".git" in path.parts:
            continue

        txt = path.read_text(encoding="utf-8", errors="ignore")
        new_txt = txt

        for eng, tr in string_map.items():
            # Java/Kotlin çift tırnak veya tek tırnaklı sabitler
            new_txt = new_txt.replace(f'"{eng}"', f'"{tr}"')
            # XML >Metin< etiketleri ve android:text="Metin" / hint="Metin" / title="Metin"
            new_txt = new_txt.replace(f">{eng}<", f">{tr}<")
            new_txt = new_txt.replace(f'android:text="{eng}"', f'android:text="{tr}"')
            new_txt = new_txt.replace(f'android:hint="{eng}"', f'android:hint="{tr}"')
            new_txt = new_txt.replace(f'android:title="{eng}"', f'android:title="{tr}"')

        if path.suffix.lower() in {".java", ".kt"} and ("speed" in new_txt.lower() or "road" in new_txt.lower()):
            new_txt = re.sub(r"(speedKmh\s*<\s*)0\.5f", r"\g<1>1.5f", new_txt)

        if new_txt != txt:
            path.write_text(new_txt, encoding="utf-8")


def main():
    clean_car_assets()
    patch_sources()


if __name__ == "__main__":
    main()
