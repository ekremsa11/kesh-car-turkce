import glob
import os
import re
import shutil

base_dir = "./kesh-car-launcher-1.1.0"

# 1. Resimleri drawable klasörüne kopyala
drawable_dir = os.path.join(base_dir, "app/src/main/res/drawable")
os.makedirs(drawable_dir, exist_ok=True)

for img_name in ("car_off.png", "car_on.png"):
    if os.path.exists(img_name):
        shutil.copy(img_name, os.path.join(drawable_dir, img_name))
        print(f"Kopyalandi: {img_name}")
    else:
        raise FileNotFoundError(f"HATA: {img_name} bulunamadi!")

# 2. strings.xml Türkçe çeviriler (arayüz + navigasyon ayarları)
strings_path = os.path.join(base_dir, "app/src/main/res/values/strings.xml")
if os.path.exists(strings_path):
    with open(strings_path, "r", encoding="utf-8") as f:
        content = f.read()

    replacements = {
        r'<string name="car_label">MY CAR</string>': '<string name="car_label">ARABAM</string>',
        r'<string name="car_default_name">Your car</string>': '<string name="car_default_name">Fiat Linea 2012</string>',
        r'<string name="car_default_details">Tap Edit to add its name and a photo</string>': '<string name="car_default_details">16 ALJ 169 · Gümüş</string>',
        r'<string name="car_edit">✎  Edit</string>': '<string name="car_edit">✎  Düzenle</string>',
        r'<string name="car_remove_photo">Remove photo</string>': '<string name="car_remove_photo">Fotoğrafı Kaldır</string>',
        r'<string name="you_are_on">YOU ARE ON</string>': '<string name="you_are_on">KONUM</string>',
        r'<string name="where_to">Where to\?</string>': '<string name="where_to">Nereye?</string>',
        r'<string name="state_off">Off</string>': '<string name="state_off">Kapalı</string>',
        r'<string name="wifi_connected">Connected</string>': '<string name="wifi_connected">Bağlı</string>',
        r'<string name="wifi_no_network">No network</string>': '<string name="wifi_no_network">Ağ Yok</string>',
        r'<string name="bt_none_connected">None connected</string>': '<string name="bt_none_connected">Bağlı Değil</string>',
        r'<string name="weather_clear">Clear</string>': '<string name="weather_clear">Açık</string>',
        r'<string name="weather_overcast">Overcast</string>': '<string name="weather_overcast">Kapalı</string>',
        r'<string name="media_music">MUSIC</string>': '<string name="media_music">MÜZİK  ⋮</string>',
        r'<string name="media_nothing_playing">Nothing playing</string>': '<string name="media_nothing_playing">Hiçbir şey çalmıyor</string>',
        r'>Settings<': '>Ayarlar<',
        r'>SPEED AND DISTANCE<': '>HIZ VE MESAFE<',
        r'>OFFLINE MAPS<': '>ÇEVRİMDIŞI HARİTALAR<',
        r'>No offline maps yet\. Choose an area to keep its map on the unit and use it without internet\.<': '>Henüz çevrimdışı harita yok. Haritayı cihazda tutup internetsiz kullanmak için bir bölge seçin.<',
        r'>\+ Choose an area to download<': '>+ İndirilecek bölge seç<',
        r'>MAP SERVER<': '>HARİTA SUNUCUSU<',
        r'>OpenStreetMap \(default\)<': '>OpenStreetMap (varsayılan)<',
        r'>Your own server or a provider that allows offline use lets you download bigger areas\.': '>Kendi sunucunuz veya çevrimdışı kullanıma izin veren sağlayıcı daha büyük alan indirmenizi sağlar.<',
        r'>Close<': '>Kapat<',
    }

    for pattern, replacement in replacements.items():
        content = re.sub(pattern, replacement, content)

    with open(strings_path, "w", encoding="utf-8") as f:
        f.write(content)

# 3. Layout XML dosyalarındaki varsayılan araba görseli ve sabit İngilizce metinler
for xml_path in glob.glob(os.path.join(base_dir, "app/src/main/res/layout/*.xml")):
    with open(xml_path, "r", encoding="utf-8") as f:
        xml_content = f.read()
    new_xml = re.sub(r'android:src="@drawable/[^"]*car[^"]*"', 'android:src="@drawable/car_off"', xml_content, flags=re.IGNORECASE)
    new_xml = re.sub(r'app:srcCompat="@drawable/[^"]*car[^"]*"', 'app:srcCompat="@drawable/car_off"', new_xml, flags=re.IGNORECASE)
    xml_map = {
        r'android:text="Settings"': 'android:text="Ayarlar"',
        r'android:text="SPEED AND DISTANCE"': 'android:text="HIZ VE MESAFE"',
        r'android:text="OFFLINE MAPS"': 'android:text="ÇEVRİMDIŞI HARİTALAR"',
        r'android:text="\+ Choose an area to download"': 'android:text="+ İndirilecek bölge seç"',
        r'android:text="MAP SERVER"': 'android:text="HARİTA SUNUCUSU"',
        r'android:text="Close"': 'android:text="Kapat"',
    }
    for k, v in xml_map.items():
        new_xml = re.sub(k, v, new_xml)
    if new_xml != xml_content:
        with open(xml_path, "w", encoding="utf-8") as f:
            f.write(new_xml)

home_path = os.path.join(base_dir, "app/src/main/java/io/github/kesh2k/keshcar/Home.java")
pkg_name = "io.github.kesh2k.keshcar"
if os.path.exists(home_path):
    with open(home_path, "r", encoding="utf-8") as f:
        first_lines = f.read()
    m_pkg = re.search(r"^\s*package\s+([a-zA-Z0-9_.]+)\s*;", first_lines, re.MULTILINE)
    if m_pkg:
        pkg_name = m_pkg.group(1)

pkg_dir = os.path.join(base_dir, "app/src/main/java", *pkg_name.split("."))
os.makedirs(pkg_dir, exist_ok=True)

# 4. Perspektifli Yol, Siyah-Beyaz Kaldırım Bordürü ve GPS Hareket View sınıfı (RoadMotionView.java)
road_view_code = f"""package {pkg_name};

import android.content.Context;
import android.content.res.Configuration;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.Shader;
import android.os.Handler;
import android.os.Looper;
import android.util.AttributeSet;
import android.view.View;

public class RoadMotionView extends View {{
    private final Paint roadPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint edgeLinePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint dashPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint curbPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Handler handler = new Handler(Looper.getMainLooper());

    private float speedKmh = 0f;
    private float phase = 0f;
    private long lastTickMs = 0L;
    private boolean running = false;

    private final Runnable ticker = new Runnable() {{
        @Override
        public void run() {{
            if (!running) return;
            long now = System.currentTimeMillis();
            float dt = lastTickMs > 0 ? Math.min((now - lastTickMs) / 1000f, 0.1f) : 0.016f;
            lastTickMs = now;

            if (speedKmh > 2.5f) {{
                float speedFactor = Math.min(speedKmh / 65f, 2.4f);
                phase = (phase + dt * (0.45f + speedFactor * 1.15f)) % 1.0f;
                invalidate();
            }}
            handler.postDelayed(this, 16);
        }}
    }};

    public RoadMotionView(Context context) {{
        super(context);
        init();
    }}

    public RoadMotionView(Context context, AttributeSet attrs) {{
        super(context, attrs);
        init();
    }}

    private void init() {{
        edgeLinePaint.setStyle(Paint.Style.STROKE);
        edgeLinePaint.setStrokeCap(Paint.Cap.ROUND);
        dashPaint.setStyle(Paint.Style.STROKE);
        dashPaint.setStrokeCap(Paint.Cap.ROUND);
        curbPaint.setStyle(Paint.Style.FILL);
    }}

    public void setSpeedKmh(float speedKmh) {{
        this.speedKmh = Math.max(0f, speedKmh);
        if (this.speedKmh <= 2.5f) {{
            invalidate();
        }}
    }}

    @Override
    protected void onAttachedToWindow() {{
        super.onAttachedToWindow();
        running = true;
        lastTickMs = System.currentTimeMillis();
        handler.removeCallbacks(ticker);
        handler.post(ticker);
    }}

    @Override
    protected void onDetachedFromWindow() {{
        running = false;
        handler.removeCallbacks(ticker);
        super.onDetachedFromWindow();
    }}

    @Override
    protected void onDraw(Canvas canvas) {{
        super.onDraw(canvas);
        int w = getWidth();
        int h = getHeight();
        if (w <= 0 || h <= 0) return;

        boolean isNight = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK)
                == Configuration.UI_MODE_NIGHT_YES;

        float topY = h * 0.12f;
        float botY = h * 0.98f;

        float topHalfW = w * 0.16f;
        float botHalfW = w * 0.46f;
        float cx = w * 0.5f;

        // Perspektif yol yüzeyi
        Path roadPath = new Path();
        roadPath.moveTo(cx - topHalfW, topY);
        roadPath.lineTo(cx + topHalfW, topY);
        roadPath.lineTo(cx + botHalfW, botY);
        roadPath.lineTo(cx - botHalfW, botY);
        roadPath.close();

        int topColor = isNight ? Color.parseColor("#111622") : Color.parseColor("#252D3F");
        int botColor = isNight ? Color.parseColor("#1B2234") : Color.parseColor("#353F57");
        roadPaint.setStyle(Paint.Style.FILL);
        roadPaint.setShader(new LinearGradient(cx, topY, cx, botY, topColor, botColor, Shader.TileMode.CLAMP));
        canvas.drawPath(roadPath, roadPaint);

        // Siyah-beyaz kenar kaldırım bordürleri (sol ve sağ)
        int curbBlocks = 10;
        for (int i = 0; i < curbBlocks; i++) {{
            float t0 = ((i + phase) / curbBlocks);
            t0 = t0 - (float) Math.floor(t0);
            float t1 = Math.min(1.0f, t0 + (1.0f / curbBlocks));

            float p0 = t0 * t0;
            float p1 = t1 * t1;

            float y0 = topY + (botY - topY) * p0;
            float y1 = topY + (botY - topY) * p1;

            float halfW0 = topHalfW + (botHalfW - topHalfW) * p0;
            float halfW1 = topHalfW + (botHalfW - topHalfW) * p1;

            float thickness0 = Math.max(2f, (2.5f + p0 * 9f) * (w / 800f));
            float thickness1 = Math.max(3f, (3.5f + p1 * 12f) * (w / 800f));

            boolean isWhite = ((i + (int) (phase * curbBlocks)) % 2) == 0;
            curbPaint.setColor(isWhite
                    ? Color.argb(isNight ? 210 : 235, 245, 248, 255)
                    : Color.argb(isNight ? 220 : 225, 15, 18, 26));

            // Sol bordür bloğu
            Path leftCurb = new Path();
            leftCurb.moveTo(cx - halfW0 - thickness0, y0);
            leftCurb.lineTo(cx - halfW0, y0);
            leftCurb.lineTo(cx - halfW1, y1);
            leftCurb.lineTo(cx - halfW1 - thickness1, y1);
            leftCurb.close();
            canvas.drawPath(leftCurb, curbPaint);

            // Sağ bordür bloğu
            Path rightCurb = new Path();
            rightCurb.moveTo(cx + halfW0, y0);
            rightCurb.lineTo(cx + halfW0 + thickness0, y0);
            rightCurb.lineTo(cx + halfW1 + thickness1, y1);
            rightCurb.lineTo(cx + halfW1, y1);
            rightCurb.close();
            canvas.drawPath(rightCurb, curbPaint);
        }}

        // Sol ve sağ şerit çizgileri
        edgeLinePaint.setColor(isNight ? Color.argb(140, 220, 228, 245) : Color.argb(155, 255, 255, 255));
        edgeLinePaint.setStrokeWidth(Math.max(2f, w * 0.003f));
        canvas.drawLine(cx - topHalfW, topY, cx - botHalfW, botY, edgeLinePaint);
        canvas.drawLine(cx + topHalfW, topY, cx + botHalfW, botY, edgeLinePaint);

        // Orta kesik şerit ve iç şerit çizgileri
        int segments = 6;
        for (int i = 0; i < segments; i++) {{
            float t0 = ((i + phase) / segments);
            t0 = t0 - (float) Math.floor(t0);
            float t1 = Math.min(1.0f, t0 + 0.09f);

            float p0 = t0 * t0;
            float p1 = t1 * t1;

            float y0 = topY + (botY - topY) * p0;
            float y1 = topY + (botY - topY) * p1;

            float halfW0 = topHalfW + (botHalfW - topHalfW) * p0;
            float halfW1 = topHalfW + (botHalfW - topHalfW) * p1;

            dashPaint.setColor(isNight ? Color.argb(185, 245, 248, 255) : Color.argb(200, 255, 255, 255));
            dashPaint.setStrokeWidth(Math.max(2f, (1.5f + p1 * 5.5f) * (w / 800f)));
            canvas.drawLine(cx, y0, cx, y1, dashPaint);

            float inner0 = halfW0 * 0.45f;
            float inner1 = halfW1 * 0.45f;
            dashPaint.setColor(isNight ? Color.argb(90, 200, 210, 230) : Color.argb(100, 240, 245, 255));
            dashPaint.setStrokeWidth(Math.max(1.5f, (1.0f + p1 * 3.0f) * (w / 800f)));
            canvas.drawLine(cx - inner0, y0, cx - inner1, y1, dashPaint);
            canvas.drawLine(cx + inner0, y0, cx + inner1, y1, dashPaint);
        }}
    }}
}}
"""
with open(os.path.join(pkg_dir, "RoadMotionView.java"), "w", encoding="utf-8") as f:
    f.write(road_view_code)

# 5. Home.java güncellemesi
if os.path.exists(home_path):
    with open(home_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Diyalog/ayar metinlerinde kalan İngilizce ifadeleri Türkçeye çevir
    java_tr_map = {
        '"Settings"': '"Ayarlar"',
        '"SPEED AND DISTANCE"': '"HIZ VE MESAFE"',
        '"OFFLINE MAPS"': '"ÇEVRİMDIŞI HARİTALAR"',
        '"+ Choose an area to download"': '"+ İndirilecek bölge seç"',
        '"MAP SERVER"': '"HARİTA SUNUCUSU"',
        '"Close"': '"Kapat"',
    }
    for src_s, dst_s in java_tr_map.items():
        content = content.replace(src_s, dst_s)

    pattern_play = re.compile(r"bPlay\.setOnClickListener\(v -> \{.*?\}\);", re.DOTALL)
    new_play = """bPlay.setOnClickListener(v -> {
    if (ctl == null) {
        android.content.Intent intent = new android.content.Intent(android.content.Intent.ACTION_MAIN);
        intent.addCategory(android.content.Intent.CATEGORY_APP_MUSIC);
        android.content.Intent chooser = android.content.Intent.createChooser(intent, "Müzik Uygulaması Seçin");
        startActivity(chooser);
        return;
    }
    PlaybackState s = ctl.getPlaybackState();
    if (s != null && s.getState() == PlaybackState.STATE_PLAYING) ctl.getTransportControls().pause();
    else ctl.getTransportControls().play();
});"""
    content = pattern_play.sub(new_play, content)

    pattern_go = re.compile(r"go\.setOnClickListener\(v -> \{.*?\}\);", re.DOTALL)
    new_go = """go.setOnClickListener(v -> {
    android.content.Intent intent = new android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse("geo:0,0?q="));
    android.content.Intent chooser = android.content.Intent.createChooser(intent, "Navigasyon Uygulaması Seçin");
    startActivity(chooser);
});"""
    content = pattern_go.sub(new_go, content)

    night_expr = (
        "((getResources().getConfiguration().uiMode & android.content.res.Configuration.UI_MODE_NIGHT_MASK) "
        "== android.content.res.Configuration.UI_MODE_NIGHT_YES ? R.drawable.car_on : R.drawable.car_off)"
    )
    content = re.sub(r"R\.drawable\.[a-zA-Z0-9_]*car[a-zA-Z0-9_]*", night_expr, content, flags=re.IGNORECASE)

    road_helper = """
private RoadMotionView roadMotionView;
private android.widget.TextView midWeatherTempView;
private android.widget.TextView midWeatherDescView;

private android.view.View findCarContainerView(android.view.View root) {
    if (root == null) return null;
    if (root instanceof android.widget.ImageView) {
        android.graphics.drawable.Drawable d = ((android.widget.ImageView) root).getDrawable();
        if (d != null) return root;
    }
    if (root instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) root;
        for (int i = 0; i < vg.getChildCount(); i++) {
            android.view.View found = findCarContainerView(vg.getChildAt(i));
            if (found != null) return found;
        }
    }
    return null;
}

private void attachRoadMotionView() {
    try {
        android.view.View carTarget = findViewById(getResources().getIdentifier("carImg", "id", getPackageName()));
        if (carTarget == null) {
            carTarget = findViewById(getResources().getIdentifier("car_image", "id", getPackageName()));
        }
        if (carTarget == null) {
            carTarget = findCarContainerView(getWindow().getDecorView());
        }
        if (carTarget != null && carTarget.getParent() instanceof android.view.ViewGroup) {
            android.view.ViewGroup parent = (android.view.ViewGroup) carTarget.getParent();
            if (roadMotionView == null) {
                roadMotionView = new RoadMotionView(this);
                int idx = Math.max(0, parent.indexOfChild(carTarget));
                parent.addView(roadMotionView, idx, new android.view.ViewGroup.LayoutParams(
                        android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                        android.view.ViewGroup.LayoutParams.MATCH_PARENT));
            }
        }
    } catch (Exception ignored) {}
}

private android.view.View findMusicContainerView(android.view.View root) {
    if (root == null) return null;
    if (root instanceof android.widget.TextView) {
        CharSequence cs = ((android.widget.TextView) root).getText();
        if (cs != null && cs.toString().contains("MÜZİK")) {
            android.view.View p = (android.view.View) root.getParent();
            if (p != null && p.getParent() instanceof android.view.ViewGroup) {
                return p;
            }
            return root;
        }
    }
    if (root instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) root;
        for (int i = 0; i < vg.getChildCount(); i++) {
            android.view.View found = findMusicContainerView(vg.getChildAt(i));
            if (found != null) return found;
        }
    }
    return null;
}

private void attachWeatherStripAboveMusic() {
    try {
        android.view.View musicTarget = findViewById(getResources().getIdentifier("bPlay", "id", getPackageName()));
        if (musicTarget == null) {
            musicTarget = findViewById(getResources().getIdentifier("musicCard", "id", getPackageName()));
        }
        if (musicTarget == null) {
            musicTarget = findViewById(getResources().getIdentifier("mediaCard", "id", getPackageName()));
        }
        if (musicTarget == null) {
            musicTarget = findMusicContainerView(getWindow().getDecorView());
        }
        if (musicTarget != null && musicTarget.getParent() instanceof android.view.ViewGroup) {
            android.view.ViewGroup parent = (android.view.ViewGroup) musicTarget.getParent();
            int idx = parent.indexOfChild(musicTarget);
            if (idx >= 0 && midWeatherTempView == null) {
                float density = getResources().getDisplayMetrics().density;
                int stripH = (int) (52 * density);
                int padH = (int) (14 * density);

                android.view.ViewGroup.LayoutParams lp = musicTarget.getLayoutParams();
                if (lp instanceof android.view.ViewGroup.MarginLayoutParams) {
                    android.view.ViewGroup.MarginLayoutParams mlp = (android.view.ViewGroup.MarginLayoutParams) lp;
                    mlp.topMargin = mlp.topMargin + stripH + (int) (6 * density);
                    musicTarget.setLayoutParams(mlp);
                }

                android.widget.LinearLayout strip = new android.widget.LinearLayout(this);
                strip.setOrientation(android.widget.LinearLayout.HORIZONTAL);
                strip.setGravity(android.view.Gravity.CENTER_VERTICAL);
                strip.setPadding(padH, 0, padH, 0);

                android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
                bg.setColor(android.graphics.Color.parseColor("#24192B3E"));
                bg.setCornerRadius(16 * density);
                strip.setBackground(bg);

                midWeatherTempView = new android.widget.TextView(this);
                midWeatherTempView.setText("--°");
                midWeatherTempView.setTextColor(android.graphics.Color.WHITE);
                midWeatherTempView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 20f);
                midWeatherTempView.setTypeface(midWeatherTempView.getTypeface(), android.graphics.Typeface.BOLD);

                midWeatherDescView = new android.widget.TextView(this);
                midWeatherDescView.setText("Hava Durumu");
                midWeatherDescView.setTextColor(android.graphics.Color.parseColor("#D6DCEB"));
                midWeatherDescView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 13f);
                android.widget.LinearLayout.LayoutParams descLp = new android.widget.LinearLayout.LayoutParams(
                        0, android.widget.LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
                descLp.leftMargin = (int) (10 * density);
                midWeatherDescView.setLayoutParams(descLp);

                strip.addView(midWeatherTempView);
                strip.addView(midWeatherDescView);

                android.view.ViewGroup.LayoutParams stripLp;
                if (parent instanceof android.widget.RelativeLayout) {
                    android.widget.RelativeLayout.LayoutParams rlp = new android.widget.RelativeLayout.LayoutParams(
                            android.widget.RelativeLayout.LayoutParams.MATCH_PARENT, stripH);
                    if (musicTarget.getId() != android.view.View.NO_ID) {
                        rlp.addRule(android.widget.RelativeLayout.ABOVE, musicTarget.getId());
                        rlp.bottomMargin = (int) (6 * density);
                    }
                    stripLp = rlp;
                } else {
                    android.widget.LinearLayout.LayoutParams llp = new android.widget.LinearLayout.LayoutParams(
                            android.widget.LinearLayout.LayoutParams.MATCH_PARENT, stripH);
                    llp.bottomMargin = (int) (6 * density);
                    stripLp = llp;
                }

                parent.addView(strip, idx, stripLp);
                syncWeatherFromExistingViews(getWindow().getDecorView());
            }
        }
    } catch (Exception ignored) {}
}

private void syncWeatherFromExistingViews(android.view.View root) {
    if (root == null || (midWeatherTempView == null && midWeatherDescView == null)) return;
    if (root instanceof android.widget.TextView && root != midWeatherTempView && root != midWeatherDescView) {
        CharSequence cs = ((android.widget.TextView) root).getText();
        if (cs != null) {
            String t = cs.toString().trim();
            if (t.matches("^-?\\\\d+\\\\s*°[CF]?$")) {
                if (midWeatherTempView != null) midWeatherTempView.setText(t);
            } else if (t.equalsIgnoreCase("Fog") || t.equalsIgnoreCase("Clear") || t.equalsIgnoreCase("Overcast")
                    || t.equals("Açık") || t.equals("Kapalı") || t.equals("Sisli")) {
                if (midWeatherDescView != null) midWeatherDescView.setText(t);
            }
        }
    }
    if (root instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) root;
        for (int i = 0; i < vg.getChildCount(); i++) {
            syncWeatherFromExistingViews(vg.getChildAt(i));
        }
    }
}

private void updateRoadSpeedFromGps() {
    if (roadMotionView == null) return;
    try {
        android.location.LocationManager lm = (android.location.LocationManager) getSystemService(LOCATION_SERVICE);
        if (lm != null && checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION)
                == android.content.pm.PackageManager.PERMISSION_GRANTED) {
            android.location.Location loc = lm.getLastKnownLocation(android.location.LocationManager.GPS_PROVIDER);
            if (loc == null) {
                loc = lm.getLastKnownLocation(android.location.LocationManager.NETWORK_PROVIDER);
            }
            if (loc != null && loc.hasSpeed()) {
                roadMotionView.setSpeedKmh(loc.getSpeed() * 3.6f);
            }
        }
    } catch (Exception ignored) {}
}

@Override
public void onConfigurationChanged(android.content.res.Configuration newConfig) {
    super.onConfigurationChanged(newConfig);
    recreate();
}
"""

    content = re.sub(
        r"(setContentView\([^\)]+\);)",
        r"\1\n        attachRoadMotionView();\n        attachWeatherStripAboveMusic();\n        updateRoadSpeedFromGps();",
        content,
        count=1,
    )

    content = re.sub(
        r"(onLocationChanged\s*\(\s*android\.location\.Location\s+([a-zA-Z0-9_]+)\s*\)\s*\{)",
        r"\1\n        if (roadMotionView != null && \2 != null && \2.hasSpeed()) { roadMotionView.setSpeedKmh(\2.getSpeed() * 3.6f); }\n        syncWeatherFromExistingViews(getWindow().getDecorView());",
        content,
    )

    last_brace = content.rfind("}")
    if last_brace != -1:
        content = content[:last_brace] + road_helper + content[last_brace:]

    with open(home_path, "w", encoding="utf-8") as f:
        f.write(content)
