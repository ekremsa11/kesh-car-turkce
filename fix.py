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
        '>Detail: medium<': '>Detay: orta<',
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
    new_xml = re.sub(r'app:srcCompat="@drawable/[^"]*car[^"]*"', 'app:srcCompat="@drawable/car_off"', new_xml, flags=re.IGNORECASE)
    xml_exact_map = {
        'android:text="Settings"': 'android:text="Ayarlar"',
        'android:text="SPEED AND DISTANCE"': 'android:text="HIZ VE MESAFE"',
        'android:text="OFFLINE MAPS"': 'android:text="ÇEVRİMDIŞI HARİTALAR"',
        'android:text="No offline maps yet. Choose an area to keep its map on the unit and use it without internet."': 'android:text="Henüz çevrimdışı harita yok. Haritayı cihazda tutup internetsiz kullanmak için bir bölge seçin."',
        'android:text="+ Choose an area to download"': 'android:text="+ İndirilecek bölge seç"',
        'android:text="MAP SERVER"': 'android:text="HARİTA SUNUCUSU"',
        'android:text="OpenStreetMap (default)"': 'android:text="OpenStreetMap (varsayılan)"',
        'android:text="Your own server or a provider that allows offline use lets you download bigger areas."': 'android:text="Kendi sunucunuz veya çevrimdışı kullanıma izin veren sağlayıcı daha büyük alan indirmenizi sağlar."',
        'android:text="Change server..."': 'android:text="Sunucuyu değiştir..."',
        'android:text="OFFLINE STREET NAMES"': 'android:text="ÇEVRİMDIŞI SOKAK İSİMLERİ"',
        'android:text="Load a streets.bin built for your region (see the README) to show street names without internet."': 'android:text="İnternetsiz sokak isimlerini göstermek için bölgenize özel oluşturulmuş streets.bin dosyasını yükleyin."',
        'android:text="Import streets.bin..."': 'android:text="streets.bin içe aktar..."',
        'android:hint="Search a city or place"': 'android:hint="Şehir veya yer ara"',
        'android:text="Search a city or place"': 'android:text="Şehir veya yer ara"',
        'android:text="Search"': 'android:text="Ara"',
        'android:text="OFFLINE MAP - MOVE AND ZOOM THE MAP TO FIT THE AREA IN THE FRAME"': 'android:text="ÇEVRİMDIŞI HARİTA - ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN"',
        'android:text="Too big for the OpenStreetMap servers (they allow 250 detailed tiles per download). Zoom in, lower the detail or set your own map server in Settings."': 'android:text="OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karo). Yakınlaştırın, detayı düşürün veya Ayarlar üzerinden kendi harita sunucunuzu girin."',
        'android:text="Detail: medium"': 'android:text="Detay: orta"',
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

            if (speedKmh > 1.0f) {{
                float speedFactor = Math.min(speedKmh / 60f, 2.5f);
                phase = (phase + dt * (0.55f + speedFactor * 1.25f)) % 1.0f;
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

        float topY = h * 0.10f;
        float botY = h * 0.99f;

        float topHalfW = w * 0.17f;
        float botHalfW = w * 0.48f;
        float cx = w * 0.5f;

        Path roadPath = new Path();
        roadPath.moveTo(cx - topHalfW, topY);
        roadPath.lineTo(cx + topHalfW, topY);
        roadPath.lineTo(cx + botHalfW, botY);
        roadPath.lineTo(cx - botHalfW, botY);
        roadPath.close();

        int topColor = isNight ? Color.parseColor("#131826") : Color.parseColor("#273044");
        int botColor = isNight ? Color.parseColor("#1E263B") : Color.parseColor("#3B4661");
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

            float thickness0 = Math.max(3f, (3.5f + p0 * 10f) * (w / 800f));
            float thickness1 = Math.max(4f, (5f + p1 * 14f) * (w / 800f));

            boolean isWhite = ((i + (int) (phase * curbBlocks)) % 2) == 0;
            curbPaint.setColor(isWhite
                    ? Color.argb(245, 248, 250, 255)
                    : Color.argb(245, 14, 17, 24));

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

        edgeLinePaint.setColor(Color.argb(190, 235, 242, 255));
        edgeLinePaint.setStrokeWidth(Math.max(2.5f, w * 0.0035f));
        canvas.drawLine(cx - topHalfW, topY, cx - botHalfW, botY, edgeLinePaint);
        canvas.drawLine(cx + topHalfW, topY, cx + botHalfW, botY, edgeLinePaint);

        int segments = 6;
        for (int i = 0; i < segments; i++) {{
            float t0 = ((i + phase) / segments);
            t0 = t0 - (float) Math.floor(t0);
            float t1 = Math.min(1.0f, t0 + 0.095f);

            float p0 = t0 * t0;
            float p1 = t1 * t1;

            float y0 = topY + (botY - topY) * p0;
            float y1 = topY + (botY - topY) * p1;

            float halfW0 = topHalfW + (botHalfW - topHalfW) * p0;
            float halfW1 = topHalfW + (botHalfW - topHalfW) * p1;

            dashPaint.setColor(Color.argb(225, 255, 255, 255));
            dashPaint.setStrokeWidth(Math.max(2.5f, (2f + p1 * 6f) * (w / 800f)));
            canvas.drawLine(cx, y0, cx, y1, dashPaint);

            float inner0 = halfW0 * 0.45f;
            float inner1 = halfW1 * 0.45f;
            dashPaint.setColor(Color.argb(120, 220, 230, 248));
            dashPaint.setStrokeWidth(Math.max(2f, (1.5f + p1 * 3.5f) * (w / 800f)));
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
        '"Detail: medium"': '"Detay: orta"',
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

    road_helper = """
private RoadMotionView roadMotionView;
private android.widget.TextView midWeatherTempView;
private android.widget.TextView midWeatherDescView;

private android.view.View findCarAnchorView(android.view.View root) {
    if (root == null) return null;
    if (root instanceof android.widget.TextView) {
        CharSequence cs = ((android.widget.TextView) root).getText();
        if (cs != null && cs.toString().contains("Fiat Linea 2012")) {
            android.view.View p = (android.view.View) root.getParent();
            if (p instanceof android.view.ViewGroup) {
                return p;
            }
        }
    }
    if (root instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) root;
        for (int i = 0; i < vg.getChildCount(); i++) {
            android.view.View found = findCarAnchorView(vg.getChildAt(i));
            if (found != null) return found;
        }
    }
    return null;
}

private void attachRoadMotionView() {
    try {
        android.view.View carArea = findCarAnchorView(getWindow().getDecorView());
        if (carArea != null && carArea.getParent() instanceof android.view.ViewGroup && roadMotionView == null) {
            android.view.ViewGroup carCard = (android.view.ViewGroup) carArea;
            roadMotionView = new RoadMotionView(this);
            float density = getResources().getDisplayMetrics().density;
            int roadH = (int) (190 * density);
            int topOffset = (int) (96 * density);

            if (carCard instanceof android.widget.RelativeLayout) {
                android.widget.RelativeLayout.LayoutParams rlp = new android.widget.RelativeLayout.LayoutParams(
                        android.widget.RelativeLayout.LayoutParams.MATCH_PARENT, roadH);
                rlp.topMargin = topOffset;
                carCard.addView(roadMotionView, 0, rlp);
            } else {
                android.widget.LinearLayout.LayoutParams llp = new android.widget.LinearLayout.LayoutParams(
                        android.widget.LinearLayout.LayoutParams.MATCH_PARENT, roadH);
                llp.topMargin = topOffset;
                carCard.addView(roadMotionView, 1, llp);
            }
        }
    } catch (Exception ignored) {}
}

private android.view.View findMusicCardView(android.view.View root) {
    if (root == null) return null;
    if (root instanceof android.widget.TextView) {
        CharSequence cs = ((android.widget.TextView) root).getText();
        if (cs != null && (cs.toString().contains("MÜZİK") || cs.toString().contains("See what's playing"))) {
            android.view.View cur = root;
            while (cur.getParent() instanceof android.view.ViewGroup) {
                android.view.ViewGroup parent = (android.view.ViewGroup) cur.getParent();
                if (parent instanceof android.widget.LinearLayout
                        && ((android.widget.LinearLayout) parent).getOrientation() == android.widget.LinearLayout.VERTICAL
                        && parent.getChildCount() >= 2) {
                    return cur;
                }
                cur = parent;
            }
            return (android.view.View) root.getParent();
        }
    }
    if (root instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) root;
        for (int i = 0; i < vg.getChildCount(); i++) {
            android.view.View found = findMusicCardView(vg.getChildAt(i));
            if (found != null) return found;
        }
    }
    return null;
}

private void attachWeatherStripAboveMusic() {
    try {
        android.view.View musicCard = findMusicCardView(getWindow().getDecorView());
        if (musicCard != null && musicCard.getParent() instanceof android.view.ViewGroup && midWeatherTempView == null) {
            android.view.ViewGroup parent = (android.view.ViewGroup) musicCard.getParent();
            int idx = parent.indexOfChild(musicCard);
            if (idx >= 0) {
                float density = getResources().getDisplayMetrics().density;
                int stripH = (int) (48 * density);
                int padH = (int) (14 * density);

                android.widget.LinearLayout strip = new android.widget.LinearLayout(this);
                strip.setOrientation(android.widget.LinearLayout.HORIZONTAL);
                strip.setGravity(android.view.Gravity.CENTER_VERTICAL);
                strip.setPadding(padH, 0, padH, 0);

                android.graphics.drawable.GradientDrawable bg = new android.graphics.drawable.GradientDrawable();
                bg.setColor(android.graphics.Color.parseColor("#331C263B"));
                bg.setCornerRadius(16 * density);
                strip.setBackground(bg);

                midWeatherTempView = new android.widget.TextView(this);
                midWeatherTempView.setText("--°");
                midWeatherTempView.setTextColor(android.graphics.Color.WHITE);
                midWeatherTempView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 19f);
                midWeatherTempView.setTypeface(midWeatherTempView.getTypeface(), android.graphics.Typeface.BOLD);

                midWeatherDescView = new android.widget.TextView(this);
                midWeatherDescView.setText("Hava Durumu");
                midWeatherDescView.setTextColor(android.graphics.Color.parseColor("#E2E8F5"));
                midWeatherDescView.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 13f);
                android.widget.LinearLayout.LayoutParams descLp = new android.widget.LinearLayout.LayoutParams(
                        0, android.widget.LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
                descLp.leftMargin = (int) (10 * density);
                midWeatherDescView.setLayoutParams(descLp);

                strip.addView(midWeatherTempView);
                strip.addView(midWeatherDescView);

                android.widget.LinearLayout.LayoutParams llp = new android.widget.LinearLayout.LayoutParams(
                        android.widget.LinearLayout.LayoutParams.MATCH_PARENT, stripH);
                llp.bottomMargin = (int) (8 * density);

                parent.addView(strip, idx, llp);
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
