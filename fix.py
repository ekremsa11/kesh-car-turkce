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

# 2. strings.xml Türkçe çeviriler (XML yapısını bozmadan düz metin değişimi)
strings_path = os.path.join(base_dir, "app/src/main/res/values/strings.xml")
if os.path.exists(strings_path):
    with open(strings_path, "r", encoding="utf-8") as f:
        content = f.read()

    exact_replacements = {
        '<string name="car_label">MY CAR</string>': '<string name="car_label">ARABAM</string>',
        '<string name="car_default_name">Your car</string>': '<string name="car_default_name">Fiat Linea 2012</string>',
        '<string name="car_default_details">Tap Edit to add its name and a photo</string>': '<string name="car_default_details">16 ALJ 169 · Gümüş</string>',
        '<string name="car_edit">✎  Edit</string>': '<string name="car_edit">✎  Düzenle</string>',
        '<string name="car_remove_photo">Remove photo</string>': '<string name="car_remove_photo">Fotoğrafı Kaldır</string>',
        '<string name="you_are_on">YOU ARE ON</string>': '<string name="you_are_on">KONUM</string>',
        '<string name="where_to">Where to?</string>': '<string name="where_to">Nereye?</string>',
        '<string name="state_off">Off</string>': '<string name="state_off">Kapalı</string>',
        '<string name="wifi_connected">Connected</string>': '<string name="wifi_connected">Bağlı</string>',
        '<string name="wifi_no_network">No network</string>': '<string name="wifi_no_network">Ağ Yok</string>',
        '<string name="bt_none_connected">None connected</string>': '<string name="bt_none_connected">Bağlı Değil</string>',
        '<string name="weather_clear">Clear</string>': '<string name="weather_clear">Açık</string>',
        '<string name="weather_overcast">Overcast</string>': '<string name="weather_overcast">Kapalı</string>',
        '<string name="media_music">MUSIC</string>': '<string name="media_music">MÜZİK  ⋮</string>',
        '<string name="media_nothing_playing">Nothing playing</string>': '<string name="media_nothing_playing">Hiçbir şey çalmıyor</string>',
        '>Settings<': '>Ayarlar<',
        '>SPEED AND DISTANCE<': '>HIZ VE MESAFE<',
        '>OFFLINE MAPS<': '>ÇEVRİMDIŞI HARİTALAR<',
        '>No offline maps yet. Choose an area to keep its map on the unit and use it without internet.<': '>Henüz çevrimdışı harita yok. Haritayı cihazda tutup internetsiz kullanmak için bir bölge seçin.<',
        '>+ Choose an area to download<': '>+ İndirilecek bölge seç<',
        '>MAP SERVER<': '>HARİTA SUNUCUSU<',
        '>OpenStreetMap (default)<': '>OpenStreetMap (varsayılan)<',
        '>Your own server or a provider that allows offline use lets you download bigger areas.<': '>Kendi sunucunuz veya çevrimdışı kullanıma izin veren sağlayıcı daha büyük alan indirmenizi sağlar.<',
        '>Change server...<': '>Sunucuyu değiştir...<',
        '>OFFLINE STREET NAMES<': '>ÇEVRİMDIŞI SOKAK İSİMLERİ<',
        '>Load a streets.bin built for your region (see the README) to show street names without internet.<': '>İnternetsiz sokak isimlerini göstermek için bölgenize özel oluşturulmuş streets.bin dosyasını yükleyin.<',
        '>Import streets.bin...<': '>streets.bin içe aktar...<',
        '>Search a city or place<': '>Şehir veya yer ara<',
        '>Search<': '>Ara<',
        '>OFFLINE MAP - MOVE AND ZOOM THE MAP TO FIT THE AREA IN THE FRAME<': '>ÇEVRİMDIŞI HARİTA - ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN<',
        '>Too big for the OpenStreetMap servers (they allow 250 detailed tiles per download). Zoom in, lower the detail or set your own map server in Settings.<': '>OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karo). Yakınlaştırın, detayı düşürün veya Ayarlar üzerinden kendi harita sunucunuzu girin.<',
        '>Detail: low<': '>Detay: düşük<',
        '>Detail: medium<': '>Detay: orta<',
        '>Detail: high<': '>Detay: yüksek<',
        '>Detail: max<': '>Detay: maksimum<',
        '>Detail: %1$s<': '>Detay: %1$s<',
        '>Cancel<': '>İptal<',
        '>Download<': '>İndir<',
        '>Close<': '>Kapat<',
    }

    for old_str, new_str in exact_replacements.items():
        content = content.replace(old_str, new_str)

    with open(strings_path, "w", encoding="utf-8") as f:
        f.write(content)

# 3. Tüm res/layout XML dosyalarında sabit İngilizce metinleri Türkçeleştir ve varsayılan araba görselini güncelle
for xml_path in glob.glob(os.path.join(base_dir, "app/src/main/res/layout*/*.xml")):
    with open(xml_path, "r", encoding="utf-8") as f:
        xml_content = f.read()
    new_xml = re.sub(r'android:src="@drawable/[^"]*car[^"]*"', 'android:src="@drawable/car_off"', xml_content, flags=re.IGNORECASE)
    new_xml = re.sub(r'app:srcCompat="@drawable/[^"]*car[^"]*"', 'app:srcCompat="@drawable/car_off"', xml_content, flags=re.IGNORECASE)
    xml_exact_map = {
        'android:text="Settings"': 'android:text="Ayarlar"',
        'android:text="SPEED AND DISTANCE"': 'android:text="HIZ VE MESAFE"',
        'android:text="OFFLINE MAPS"': 'android:text="ÇEVRİMDIŞI HARİTALAR"',
        'android:text="+ Choose an area to download"': 'android:text="+ İndirilecek bölge seç"',
        'android:text="MAP SERVER"': 'android:text="HARİTA SUNUCUSU"',
        'android:text="OpenStreetMap (default)"': 'android:text="OpenStreetMap (varsayılan)"',
        'android:text="Change server..."': 'android:text="Sunucuyu değiştir..."',
        'android:text="OFFLINE STREET NAMES"': 'android:text="ÇEVRİMDIŞI SOKAK İSİMLERİ"',
        'android:text="Import streets.bin..."': 'android:text="streets.bin içe aktar..."',
        'android:hint="Search a city or place"': 'android:hint="Şehir veya yer ara"',
        'android:text="Search"': 'android:text="Ara"',
        'android:text="Detail: low"': 'android:text="Detay: düşük"',
        'android:text="Detail: medium"': 'android:text="Detay: orta"',
        'android:text="Detail: high"': 'android:text="Detay: yüksek"',
        'android:text="Detail: max"': 'android:text="Detay: maksimum"',
        'android:text="Cancel"': 'android:text="İptal"',
        'android:text="Download"': 'android:text="İndir"',
        'android:text="Close"': 'android:text="Kapat"',
    }
    for k, v in xml_exact_map.items():
        new_xml = new_xml.replace(k, v)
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

            float activeFactor = speedKmh > 1.0f ? Math.min(speedKmh / 60f, 2.5f) : 0.18f;
            phase = (phase + dt * (0.35f + activeFactor * 1.15f)) % 1.0f;
            invalidate();
            handler.postDelayed(this, 24);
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
        invalidate();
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

        float topY = h * 0.06f;
        float botY = h * 0.98f;

        float topHalfW = w * 0.16f;
        float botHalfW = w * 0.48f;
        float cx = w * 0.5f;

        Path roadPath = new Path();
        roadPath.moveTo(cx - topHalfW, topY);
        roadPath.lineTo(cx + topHalfW, topY);
        roadPath.lineTo(cx + botHalfW, botY);
        roadPath.lineTo(cx - botHalfW, botY);
        roadPath.close();

        int topColor = isNight ? Color.parseColor("#182038") : Color.parseColor("#2E3B57");
        int botColor = isNight ? Color.parseColor("#2B3858") : Color.parseColor("#47577A");
        roadPaint.setStyle(Paint.Style.FILL);
        roadPaint.setShader(new LinearGradient(cx, topY, cx, botY, topColor, botColor, Shader.TileMode.CLAMP));
        canvas.drawPath(roadPath, roadPaint);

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

            float thickness0 = Math.max(4f, (4.5f + p0 * 11f) * (w / 800f));
            float thickness1 = Math.max(6f, (7f + p1 * 15f) * (w / 800f));

            boolean isWhite = ((i + (int) (phase * curbBlocks)) % 2) == 0;
            curbPaint.setColor(isWhite
                    ? Color.argb(252, 250, 252, 255)
                    : Color.argb(252, 10, 13, 20));

            Path leftCurb = new Path();
            leftCurb.moveTo(cx - halfW0 - thickness0, y0);
            leftCurb.lineTo(cx - halfW0, y0);
            leftCurb.lineTo(cx - halfW1, y1);
            leftCurb.lineTo(cx - halfW1 - thickness1, y1);
            leftCurb.close();
            canvas.drawPath(leftCurb, curbPaint);

            Path rightCurb = new Path();
            rightCurb.moveTo(cx + halfW0, y0);
            rightCurb.lineTo(cx + halfW0 + thickness0, y0);
            rightCurb.lineTo(cx + halfW1 + thickness1, y1);
            rightCurb.lineTo(cx + halfW1, y1);
            rightCurb.close();
            canvas.drawPath(rightCurb, curbPaint);
        }}

        edgeLinePaint.setColor(Color.argb(225, 240, 246, 255));
        edgeLinePaint.setStrokeWidth(Math.max(3f, w * 0.004f));
        canvas.drawLine(cx - topHalfW, topY, cx - botHalfW, botY, edgeLinePaint);
        canvas.drawLine(cx + topHalfW, topY, cx + botHalfW, botY, edgeLinePaint);

        int segments = 6;
        for (int i = 0; i < segments; i++) {{
            float t0 = ((i + phase) / segments);
            t0 = t0 - (float) Math.floor(t0);
            float t1 = Math.min(1.0f, t0 + 0.11f);

            float p0 = t0 * t0;
            float p1 = t1 * t1;

            float y0 = topY + (botY - topY) * p0;
            float y1 = topY + (botY - topY) * p1;

            float halfW0 = topHalfW + (botHalfW - topHalfW) * p0;
            float halfW1 = topHalfW + (botHalfW - topHalfW) * p1;

            dashPaint.setColor(Color.argb(250, 255, 255, 255));
            dashPaint.setStrokeWidth(Math.max(3f, (2.5f + p1 * 6.5f) * (w / 800f)));
            canvas.drawLine(cx, y0, cx, y1, dashPaint);

            float inner0 = halfW0 * 0.45f;
            float inner1 = halfW1 * 0.45f;
            dashPaint.setColor(Color.argb(150, 225, 235, 255));
            dashPaint.setStrokeWidth(Math.max(2f, (1.5f + p1 * 4f) * (w / 800f)));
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

    java_tr_map = {
        '"Settings"': '"Ayarlar"',
        '"SPEED AND DISTANCE"': '"HIZ VE MESAFE"',
        '"OFFLINE MAPS"': '"ÇEVRİMDIŞI HARİTALAR"',
        '"+ Choose an area to download"': '"+ İndirilecek bölge seç"',
        '"MAP SERVER"': '"HARİTA SUNUCUSU"',
        '"OpenStreetMap (default)"': '"OpenStreetMap (varsayılan)"',
        '"Change server..."': '"Sunucuyu değiştir..."',
        '"OFFLINE STREET NAMES"': '"ÇEVRİMDIŞI SOKAK İSİMLERİ"',
        '"Import streets.bin..."': '"streets.bin içe aktar..."',
        '"Search a city or place"': '"Şehir veya yer ara"',
        '"Search"': '"Ara"',
        '"Detail: low"': '"Detay: düşük"',
        '"Detail: medium"': '"Detay: orta"',
        '"Detail: high"': '"Detay: yüksek"',
        '"Detail: max"': '"Detay: maksimum"',
        '"Cancel"': '"İptal"',
        '"Download"': '"İndir"',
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

    if "main.addView(right, rp);" in content and "rightPanel = right;" not in content:
        content = content.replace(
            "main.addView(right, rp);",
            "rightPanel = right;\n    main.addView(right, rp);",
            1,
        )

    road_helper = """
private android.widget.LinearLayout rightPanel;
private RoadMotionView roadMotionView;
private android.widget.LinearLayout midWeatherStrip;
private android.widget.TextView midWeatherTempView;
private android.widget.TextView midWeatherDescView;
private AnimatedWeatherIconView midWeatherAnimIcon;
private final android.os.Handler weatherAnimHandler = new android.os.Handler(android.os.Looper.getMainLooper());
private float weatherPhase = 0f;
private final Runnable weatherAnimTicker = new Runnable() {
    @Override
    public void run() {
        if (midWeatherStrip == null) return;
        weatherPhase += 0.08f;
        float bob = (float) Math.sin(weatherPhase) * dp(2.5f);
        midWeatherStrip.setTranslationY(bob);
        if (midWeatherAnimIcon != null) {
            midWeatherAnimIcon.setPhase(weatherPhase);
        }
        weatherAnimHandler.postDelayed(this, 45);
    }
};

private static class AnimatedWeatherIconView extends android.view.View {
    private final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
    private int mode = 1; // 0: sun, 1: cloud, 2: rain
    private float phase = 0f;

    AnimatedWeatherIconView(android.content.Context c) {
        super(c);
    }

    void setWeatherText(String desc) {
        if (desc == null) {
            mode = 1;
        } else if (desc.contains("Yağmur") || desc.contains("Sağanak") || desc.contains("Çise")) {
            mode = 2;
        } else if (desc.contains("Açık") || desc.contains("Güneş")) {
            mode = 0;
        } else {
            mode = 1;
        }
        invalidate();
    }

    void setPhase(float ph) {
        this.phase = ph;
        invalidate();
    }

    @Override
    protected void onDraw(android.graphics.Canvas c) {
        super.onDraw(c);
        float w = getWidth(), h = getHeight();
        if (w <= 0 || h <= 0) return;
        float cx = w * 0.5f, cy = h * 0.52f;
        if (mode == 0) {
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setColor(0xFFFBBF24);
            c.drawCircle(cx, cy, w * 0.22f, p);
            p.setStyle(android.graphics.Paint.Style.STROKE);
            p.setStrokeWidth(Math.max(2f, w * 0.07f));
            p.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            for (int i = 0; i < 8; i++) {
                double a = (phase * 0.25f) + (Math.PI / 4.0) * i;
                float x1 = cx + (float) Math.cos(a) * w * 0.31f;
                float y1 = cy + (float) Math.sin(a) * w * 0.31f;
                float x2 = cx + (float) Math.cos(a) * w * 0.43f;
                float y2 = cy + (float) Math.sin(a) * w * 0.43f;
                c.drawLine(x1, y1, x2, y2, p);
            }
        } else {
            float drift = (float) Math.sin(phase) * w * 0.04f;
            p.setStyle(android.graphics.Paint.Style.FILL);
            p.setColor(0xFFE2E8F0);
            float by = mode == 2 ? h * 0.52f : h * 0.62f;
            c.drawCircle(cx - w * 0.14f + drift, by - h * 0.05f, w * 0.16f, p);
            c.drawCircle(cx + w * 0.08f + drift, by - h * 0.12f, w * 0.21f, p);
            c.drawRoundRect(cx - w * 0.34f + drift, by - h * 0.06f, cx + w * 0.34f + drift, by + h * 0.12f, h * 0.09f, h * 0.09f, p);
            if (mode == 2) {
                p.setStyle(android.graphics.Paint.Style.STROKE);
                p.setStrokeWidth(Math.max(2f, w * 0.06f));
                p.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                p.setColor(0xFF60A5FA);
                float dropOffset = ((phase * 6f) % 10f) * (h * 0.012f);
                for (int i = -1; i <= 1; i++) {
                    float rx = cx + i * w * 0.15f + drift;
                    float ry = by + h * 0.18f + dropOffset;
                    c.drawLine(rx, ry, rx - w * 0.04f, ry + h * 0.12f, p);
                }
            }
        }
    }
}

private void translateRuntimeTexts(android.view.View root) {
    if (root == null) return;
    if (root instanceof android.widget.TextView) {
        android.widget.TextView tv = (android.widget.TextView) root;
        CharSequence cs = tv.getText();
        if (cs != null) {
            String s = cs.toString();
            String updated = s
                    .replace("OFFLINE MAP - MOVE AND ZOOM THE MAP TO FIT THE AREA IN THE FRAME",
                            "ÇEVRİMDIŞI HARİTA - ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN")
                    .replace("Detail: low", "Detay: düşük")
                    .replace("Detail: medium", "Detay: orta")
                    .replace("Detail: high", "Detay: yüksek")
                    .replace("Detail: max", "Detay: maksimum")
                    .replace("Detail:", "Detay:")
                    .replace("Search a city or place", "Şehir veya yer ara");
            if (!updated.equals(s)) {
                tv.setText(updated);
            }
        }
    }
    if (root instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) root;
        for (int i = 0; i < vg.getChildCount(); i++) {
            translateRuntimeTexts(vg.getChildAt(i));
        }
    }
}

private void replaceWeatherTileWithAppSlot() {
    try {
        if (quick != null && quick.getChildCount() >= 3) {
            android.view.View thirdTile = quick.getChildAt(2);
            android.widget.LinearLayout slotTile = new android.widget.LinearLayout(this);
            slotTile.setOrientation(android.widget.LinearLayout.VERTICAL);
            slotTile.setGravity(android.view.Gravity.CENTER);
            slotTile.setPadding(dp(6), 0, dp(6), 0);

            android.widget.ImageView iv = new android.widget.ImageView(this);
            iv.setBackground(circleBg(0x33FFFFFF));
            iv.setImageDrawable(new Plus());
            iv.setPadding(dp(16), dp(16), dp(16), dp(16));
            iv.setElevation(dp(4));
            slotTile.addView(iv, new android.widget.LinearLayout.LayoutParams(dp(64), dp(64)));

            android.widget.TextView lbl = text(14, TXT, "sans-serif-medium");
            lbl.setText("+");
            lbl.setGravity(android.view.Gravity.CENTER);
            lbl.setPadding(0, dp(8), 0, 0);
            slotTile.addView(lbl, new android.widget.LinearLayout.LayoutParams(-1, -2));

            android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
            String savedPkg = sp.getString("extra_tile_pkg", null);
            String savedAct = sp.getString("extra_tile_act", null);
            String savedName = sp.getString("extra_tile_name", null);
            if (savedPkg != null && launchIntent(savedPkg, savedAct) != null) {
                try {
                    iv.setImageDrawable(getPackageManager().getApplicationIcon(savedPkg));
                    iv.setBackground(circleBg(0xFF10B981));
                    lbl.setText(savedName != null ? savedName : pmLabel(savedPkg));
                } catch (Exception ignored) {}
            }

            slotTile.setOnClickListener(v -> {
                String pNow = sp.getString("extra_tile_pkg", null);
                String aNow = sp.getString("extra_tile_act", null);
                if (pNow != null && open(pNow, aNow)) return;
                openExtraTilePicker(iv, lbl);
            });
            slotTile.setOnLongClickListener(v -> {
                openExtraTilePicker(iv, lbl);
                return true;
            });
            press(slotTile);

            android.view.ViewGroup.LayoutParams lp = thirdTile.getLayoutParams();
            quick.removeViewAt(2);
            quick.addView(slotTile, 2, lp);
        }
    } catch (Exception ignored) {}
}

private void openExtraTilePicker(android.widget.ImageView iv, android.widget.TextView lbl) {
    try {
        android.content.pm.PackageManager pm = getPackageManager();
        java.util.List<android.content.pm.ResolveInfo> all = pm.queryIntentActivities(
                new android.content.Intent(android.content.Intent.ACTION_MAIN).addCategory(android.content.Intent.CATEGORY_LAUNCHER), 0);
        final java.util.List<android.content.pm.ResolveInfo> apps = new java.util.ArrayList<>();
        for (android.content.pm.ResolveInfo r : all) {
            if (!r.activityInfo.packageName.equals(getPackageName())) apps.add(r);
        }
        java.util.Collections.sort(apps, (a, b) -> String.valueOf(a.loadLabel(pm)).compareToIgnoreCase(String.valueOf(b.loadLabel(pm))));
        final String[] labels = new String[apps.size()];
        for (int i = 0; i < apps.size(); i++) labels[i] = String.valueOf(apps.get(i).loadLabel(pm));
        new android.app.AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
                .setTitle("Uygulama Seç")
                .setItems(labels, (d, which) -> {
                    android.content.pm.ResolveInfo chosen = apps.get(which);
                    String pkg = chosen.activityInfo.packageName;
                    String act = chosen.activityInfo.name;
                    String title = labels[which];
                    getSharedPreferences("home", MODE_PRIVATE).edit()
                            .putString("extra_tile_pkg", pkg)
                            .putString("extra_tile_act", act)
                            .putString("extra_tile_name", title)
                            .apply();
                    try {
                        iv.setImageDrawable(chosen.loadIcon(pm));
                        iv.setBackground(circleBg(0xFF10B981));
                        lbl.setText(title);
                    } catch (Exception ignored) {}
                })
                .setNegativeButton(R.string.cancel, null)
                .show();
    } catch (Exception ignored) {}
}

private void attachRoadMotionToCarStage() {
    try {
        if (carImg != null && carImg.getParent() instanceof android.widget.FrameLayout && roadMotionView == null) {
            android.widget.FrameLayout stage = (android.widget.FrameLayout) carImg.getParent();
            for (int i = stage.getChildCount() - 1; i >= 0; i--) {
                android.view.View ch = stage.getChildAt(i);
                if (ch != carImg) {
                    stage.removeViewAt(i);
                }
            }
            roadMotionView = new RoadMotionView(this);
            android.widget.FrameLayout.LayoutParams rlp = new android.widget.FrameLayout.LayoutParams(
                    android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                    dp(160),
                    android.view.Gravity.BOTTOM);
            rlp.bottomMargin = dp(0);
            stage.addView(roadMotionView, 0, rlp);

            clip(carImg, dp(20));
            android.widget.FrameLayout.LayoutParams clp = (android.widget.FrameLayout.LayoutParams) carImg.getLayoutParams();
            if (clp != null) {
                clp.gravity = android.view.Gravity.CENTER_HORIZONTAL | android.view.Gravity.BOTTOM;
                clp.bottomMargin = dp(26);
                carImg.setLayoutParams(clp);
            }
            carImg.setElevation(dp(8));
            carImg.bringToFront();
        }
    } catch (Exception ignored) {}
}

private void attachWeatherStripAboveMusic() {
    try {
        if (rightPanel != null && quick != null && midWeatherStrip == null) {
            int quickIdx = rightPanel.indexOfChild(quick);
            if (quickIdx >= 0) {
                midWeatherStrip = new android.widget.LinearLayout(this);
                midWeatherStrip.setOrientation(android.widget.LinearLayout.HORIZONTAL);
                midWeatherStrip.setGravity(android.view.Gravity.CENTER_VERTICAL);
                midWeatherStrip.setPadding(dp(14), dp(6), dp(16), dp(6));

                android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
                bg.setColor(0x550F172A);
                bg.setCornerRadius(dp(18));
                bg.setStroke(1, LINE);
                midWeatherStrip.setBackground(bg);

                midWeatherAnimIcon = new AnimatedWeatherIconView(this);
                midWeatherStrip.addView(midWeatherAnimIcon, new android.widget.LinearLayout.LayoutParams(dp(34), dp(34)));

                midWeatherTempView = text(19, TXT, "sans-serif-black");
                midWeatherTempView.setText("--°");
                android.widget.LinearLayout.LayoutParams tempLp = new android.widget.LinearLayout.LayoutParams(
                        android.widget.LinearLayout.LayoutParams.WRAP_CONTENT,
                        android.widget.LinearLayout.LayoutParams.WRAP_CONTENT);
                tempLp.leftMargin = dp(10);
                midWeatherTempView.setLayoutParams(tempLp);

                midWeatherDescView = text(14, MUTED, "sans-serif-medium");
                midWeatherDescView.setText(getString(R.string.weather_searching));
                android.widget.LinearLayout.LayoutParams descLp = new android.widget.LinearLayout.LayoutParams(
                        0, android.widget.LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
                descLp.leftMargin = dp(10);
                midWeatherDescView.setLayoutParams(descLp);

                midWeatherStrip.addView(midWeatherTempView);
                midWeatherStrip.addView(midWeatherDescView);
                midWeatherStrip.setOnClickListener(v -> {
                    lastWeatherAt = 0;
                    maybeWeather();
                });

                android.widget.LinearLayout.LayoutParams slp = new android.widget.LinearLayout.LayoutParams(
                        android.widget.LinearLayout.LayoutParams.MATCH_PARENT, dp(48));
                slp.topMargin = dp(10);
                rightPanel.addView(midWeatherStrip, quickIdx + 1, slp);
                weatherAnimHandler.removeCallbacks(weatherAnimTicker);
                weatherAnimHandler.post(weatherAnimTicker);
                syncWeatherStrip();
            }
        }
    } catch (Exception ignored) {}
}

private void syncWeatherStrip() {
    if (midWeatherTempView == null || midWeatherDescView == null) return;
    if (wVal != null && wVal.getText() != null) {
        String rawTemp = wVal.getText().toString().trim();
        String mainTemp = rawTemp.split("\\\\s+")[0];
        if (!mainTemp.isEmpty()) {
            midWeatherTempView.setText(mainTemp);
        }
    }
    if (wSub != null && wSub.getText() != null && !wSub.getText().toString().trim().isEmpty()) {
        String desc = wSub.getText().toString().trim();
        midWeatherDescView.setText(desc);
        if (midWeatherAnimIcon != null) {
            midWeatherAnimIcon.setWeatherText(desc);
        }
    }
}

private void updateRoadSpeedFromGps() {
    if (roadMotionView == null) return;
    try {
        if (lastMps >= 0f) {
            roadMotionView.setSpeedKmh(lastMps * 3.6f);
        }
    } catch (Exception ignored) {}
}
"""

    content = re.sub(
        r"(setContentView\(build\(\)\);)",
        r"\1\n        replaceWeatherTileWithAppSlot();\n        attachRoadMotionToCarStage();\n        attachWeatherStripAboveMusic();\n        updateRoadSpeedFromGps();\n        syncWeatherStrip();\n        translateRuntimeTexts(getWindow().getDecorView());",
        content,
        count=1,
    )

    content = re.sub(
        r"(wSub\.setText\(weatherText\(code\)\);)",
        r"\1\n          syncWeatherStrip();",
        content,
    )

    content = re.sub(
        r"(showSpeed\(\);)",
        r"\1\n    updateRoadSpeedFromGps();",
        content,
    )

    last_brace = content.rfind("}")
    if last_brace != -1:
        content = content[:last_brace] + road_helper + content[last_brace:]

    with open(home_path, "w", encoding="utf-8") as f:
        f.write(content)
