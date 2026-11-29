#!/usr/bin/env python3
import re
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(".")

TR_STRINGS = {
    "car_label": "ARABAM", "car_default_name": "Fiat Linea 2012",
    "car_default_details": "16 ALJ 169 • Beyaz", "car_edit": "Düzenle",
    "car_edit_title": "Araç Bilgileri", "car_name_hint": "Araç adı",
    "car_details_hint": "Plaka / renk", "car_choose_photo": "Fotoğraf Seç",
    "car_remove_photo": "Fotoğrafı Kaldır", "car_photo_error": "Fotoğraf kaydedilemedi",
    "car_no_gallery": "Galeri bulunamadı", "vehicle_data": "Araç Verisi",
    "save": "Kaydet", "cancel": "İptal", "close": "Kapat", "settings": "Ayarlar",
    "settings_units": "BİRİMLER", "units_metric": "km/h • km", "units_imperial": "mph • mil",
    "settings_panel": "SAĞ PANEL GENİŞLİĞİ", "panel_auto": "Otomatik", "panel_medium": "Orta",
    "panel_small": "Dar", "panel_hidden": "Gizli", "settings_offline_maps": "ÇEVRİMDIŞI HARİTALAR",
    "offline_none": "İndirilmiş harita yok", "offline_area_info": "%1$s • %2$s%3$s",
    "offline_other_server": "Farklı sunucu", "offline_show": "Göster", "offline_delete": "Sil",
    "offline_delete_confirm": "Silinsin mi?", "offline_choose_area": "Bölge Seç",
    "offline_downloading": "İndiriliyor... %%%2$d", "offline_failed": "İndirilemedi",
    "offline_partial": "Kısmen indirildi", "offline_done": "İndirildi",
    "offline_cancel_confirm": "İptal edilsin mi?", "offline_stop": "Durdur", "offline_keep": "Devam Et",
    "detail_low": "Düşük", "detail_medium": "Orta", "detail_high": "Yüksek", "detail_max": "En Yüksek",
    "settings_server": "HARİTA SUNUCUSU", "server_osm": "OSM (Varsayılan)",
    "server_change": "Sunucuyu Değiştir", "server_title": "Sunucu URL",
    "trip": "YOLCULUK", "driving": "SÜRÜŞ", "top_speed": "EN YÜKSEK HIZ", "total": "TOPLAM",
    "trip_none": "Aktif yolculuk yok", "trip_since": "Başlangıç: %1$s",
    "you_are_on": "BULUNDUĞUNUZ YOL", "where_to": "Nereye?", "searching_gps": "GPS aranıyor...",
    "gps_off": "GPS kapalı", "gps_off_label": "GPS KAPALI", "gps_searching_label": "GPS ARANIYOR",
    "gps_last_position_label": "SON KONUM", "offline_last_street": "SON BİLİNEN SOKAK",
    "no_location_permission": "Konum izni yok", "osm_attribution": "© OpenStreetMap",
    "wifi": "Wi-Fi", "bluetooth": "Bluetooth", "state_off": "Kapalı", "wifi_no_network": "Ağ Yok",
    "wifi_connected": "Bağlı", "bt_device": "Bluetooth Cihazı", "bt_none_connected": "Cihaz yok",
    "weather_searching": "Hava durumu...", "weather_clear": "Açık", "weather_partly_cloudy": "Parçalı Bulutlu",
    "weather_overcast": "Kapalı", "weather_fog": "Sisli", "weather_thunderstorm": "Fırtına",
    "weather_showers": "Sağanak", "weather_rain": "Yağmurlu", "weather_drizzle": "Çiseleyen",
    "media_music": "MÜZİK", "media_playing": "ÇALIYOR • %1$s", "media_paused": "DURAKLATILDI • %1$s",
    "media_last_played": "SON ÇALAN • %1$s", "media_need_access": "Bildirim erişimi gerekli",
    "media_tap_to_allow": "Bildirim erişimine izin verin", "media_bluetooth": "Bluetooth Ses",
    "media_bluetooth_hint": "Telefon üzerinden çalınıyor", "media_nothing_playing": "Çalan parça yok",
    "media_tap_to_open": "Oynatıcıyı açmak için dokunun", "all_apps": "Tüm Uygulamalar",
    "choose_shortcut_app": "Kısayol Uygulaması Seç", "remove_shortcut": "Kısayolu Kaldır",
}

def clean_transparent_bg(img_path: Path):
    if Image is None or not img_path.is_file():
        return
    im = Image.open(img_path).convert("RGBA")
    px = im.load()
    w, h = im.size
    corners = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    dark_corners = sum(1 for x, y in corners if px[x, y][0] < 48 and px[x, y][1] < 48 and px[x, y][2] < 48)
    if dark_corners == 0:
        im.save(img_path, "PNG")
        return
    visited = [[False] * w for _ in range(h)]
    stack = []
    for sx, sy in corners:
        r, g, b, _ = px[sx, sy]
        if r < 48 and g < 48 and b < 48:
            stack.append((sx, sy))
            visited[sy][sx] = True
    while stack:
        x, y = stack.pop()
        r, g, b, a = px[x, y]
        if r < 52 and g < 52 and b < 52:
            px[x, y] = (r, g, b, 0)
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                    nr, ng, nb, _ = px[nx, ny]
                    if nr < 62 and ng < 62 and nb < 62:
                        visited[ny][nx] = True
                        stack.append((nx, ny))
        elif r < 95 and g < 95 and b < 95:
            lum = (r + g + b) / 3.0
            new_a = int(max(0, min(255, ((lum - 45.0) / 50.0) * 255)))
            px[x, y] = (r, g, b, min(a, new_a))
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    im.save(img_path, "PNG")

def sync_car_assets():
    targets = []
    for name in ("car_off.png", "car_on.png", "car_generic.png"):
        for p in ROOT.rglob(name):
            if "build" not in p.parts and p not in targets:
                targets.append(p)
        rc = ROOT / name
        if rc.is_file() and rc not in targets:
            targets.append(rc)
    for p in targets:
        clean_transparent_bg(p)
    res_dirs = [p for p in ROOT.rglob("res") if p.is_dir() and "build" not in p.parts]
    drawable_dirs = [p for p in ROOT.rglob("drawable*") if p.is_dir() and "build" not in p.parts]
    if not drawable_dirs and res_dirs:
        dd = res_dirs[0] / "drawable"
        dd.mkdir(parents=True, exist_ok=True)
        drawable_dirs = [dd]
    off_src = next((p for p in targets if p.name == "car_off.png" and p.is_file()), None)
    on_src = next((p for p in targets if p.name == "car_on.png" and p.is_file()), None)
    gen_src = next((p for p in targets if p.name == "car_generic.png" and p.is_file()), None)
    for dd in drawable_dirs:
        if off_src: (dd / "car_off.png").write_bytes(off_src.read_bytes())
        if on_src: (dd / "car_on.png").write_bytes(on_src.read_bytes())
        chosen = off_src or on_src or gen_src
        if chosen:
            (dd / "car_generic.png").write_bytes(chosen.read_bytes())
            for ext in (".xml", ".webp", ".jpg"):
                old_f = dd / f"car_generic{ext}"
                if old_f.is_file(): old_f.unlink()

def patch_strings_xml():
    res_dirs = [p for p in ROOT.rglob("res") if p.is_dir() and "build" not in p.parts]
    present_keys = set()
    for res_dir in res_dirs:
        strings_file = res_dir / "values" / "strings.xml"
        if not strings_file.is_file(): continue
        try:
            tree = ET.parse(strings_file)
            root = tree.getroot()
            for elem in root.findall("string"):
                k = elem.attrib.get("name", "")
                if k: present_keys.add(k)
                if k in TR_STRINGS: elem.text = TR_STRINGS[k]
            tree.write(strings_file, encoding="utf-8", xml_declaration=True)
        except Exception:
            txt = strings_file.read_text(encoding="utf-8", errors="ignore")
            new_txt = txt
            for k, tr in TR_STRINGS.items():
                present_keys.add(k)
                new_txt = re.sub(rf'(<string\s+name="{re.escape(k)}"[^>]*>)([\s\S]*?)(</string>)', rf"\g<1>{tr}\g<3>", new_txt)
            if new_txt != txt: strings_file.write_text(new_txt, encoding="utf-8")
    return present_keys

def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts]
    for hf in home_files:
        src = hf.read_text(encoding="utf-8", errors="ignore")

        # 1. YOL ÇİZGİLERİNİ (RoadMotionView) EKLE
        road_motion = """
    RoadMotionView roadView;
    boolean carMoving;

    void updateCarMotion(float mps) {
        boolean moving = mps > 0.6f;
        if (roadView != null) {
            roadView.setSpeedMps(moving ? mps : 0f);
            roadView.setHeadlightGlow(moving);
        }
        if (moving != carMoving) {
            carMoving = moving;
            if (carImg != null && !new File(getFilesDir(), CAR_PHOTO).isFile()) {
                int resId = getResources().getIdentifier(moving ? "car_on" : "car_off", "drawable", getPackageName());
                carImg.setImageResource(resId != 0 ? resId : R.drawable.car_generic);
            }
        }
    }

    class RoadMotionView extends View {
        final Paint roadFill = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Paint groundShadow = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Paint beamPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Paint edgeLine = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Paint centerDash = new Paint(Paint.ANTI_ALIAS_FLAG);
        final Path roadPath = new Path();
        final android.graphics.RectF shadowRect = new android.graphics.RectF();
        float phase = 0f, speedMps = 0f;
        boolean headlightGlow = false;
        long lastFrame = 0L;

        RoadMotionView(Context c) {  
            super(c);  
            roadFill.setColor(0x58050914);  
            groundShadow.setColor(0xBC02040A);  
            edgeLine.setColor(0xF5FFFFFF);  
            edgeLine.setStyle(Paint.Style.STROKE);  
            edgeLine.setStrokeCap(Paint.Cap.ROUND);  
            centerDash.setColor(0xFCFFFFFF);  
            centerDash.setStyle(Paint.Style.STROKE);  
            centerDash.setStrokeCap(Paint.Cap.ROUND);  
        }  

        void setSpeedMps(float mps) {  
            speedMps = mps;  
            if (mps > 0.6f) {  
                lastFrame = SystemClock.uptimeMillis();  
                invalidate();  
            }  
        }  

        void setHeadlightGlow(boolean active) {  
            if (headlightGlow != active) {  
                headlightGlow = active;  
                invalidate();  
            }  
        }  

        @Override protected void onDraw(Canvas cv) {  
            float w = getWidth(), h = getHeight();  
            if (w <= 0 || h <= 0) return;  
            float cx = w * 0.5f;  
            float topY = 0f;  
            float botY = h * 0.99f;  
            float topHalf = w * 0.12f;  
            float botHalf = w * 0.49f;  

            shadowRect.set(cx - w * 0.16f, 0f, cx + w * 0.16f, dp(12f));  
            cv.drawOval(shadowRect, groundShadow);  

            roadPath.reset();  
            roadPath.moveTo(cx - topHalf, topY);  
            roadPath.lineTo(cx + topHalf, topY);  
            roadPath.lineTo(cx + botHalf, botY);  
            roadPath.lineTo(cx - botHalf, botY);  
            roadPath.close();  
            cv.drawPath(roadPath, roadFill);  

            if (headlightGlow || speedMps > 0.6f) {  
                float beamTop = dp(2f);  
                float beamBot = h * 0.74f;  
                float beamRadius = w * 0.36f;  
                android.graphics.RadialGradient rg = new android.graphics.RadialGradient(  
                        cx, beamTop + (beamBot - beamTop) * 0.22f, beamRadius,  
                        new int[]{0x70FFF3C4, 0x34E0F2FE, 0x00000000},  
                        new float[]{0f, 0.55f, 1f},  
                        android.graphics.Shader.TileMode.CLAMP  
                );  
                beamPaint.setShader(rg);  
                cv.save();  
                cv.clipPath(roadPath);  
                cv.drawRect(cx - beamRadius, beamTop, cx + beamRadius, beamBot, beamPaint);  
                cv.restore();  
            }  

            edgeLine.setStrokeWidth(dp(3.5f));  
            cv.drawLine(cx - topHalf, topY, cx - botHalf, botY, edgeLine);  
            cv.drawLine(cx + topHalf, topY, cx + botHalf, botY, edgeLine);  

            float span = botY - topY;  
            int segs = 5;  
            for (int i = -1; i <= segs; i++) {  
                float t0 = (i + phase) / (float) segs;  
                float t1 = t0 + 0.13f;  
                float ct0 = Math.max(0f, Math.min(1f, t0));  
                float ct1 = Math.max(0f, Math.min(1f, t1));  
                if (ct1 > ct0) {  
                    float p0 = ct0 * ct0 * 0.5f + ct0 * 0.5f;  
                    float p1 = ct1 * ct1 * 0.5f + ct1 * 0.5f;  
                    float y0 = topY + span * p0;  
                    float y1 = topY + span * p1;  
                    centerDash.setStrokeWidth(dp(2.5f) + dp(3.5f) * p1);  
                    cv.drawLine(cx, y0, cx, y1, centerDash);  
                }  
            }  

            if (speedMps > 0.6f) {  
                long now = SystemClock.uptimeMillis();  
                float dt = Math.min(0.05f, (now - lastFrame) / 1000f);  
                lastFrame = now;  
                phase = (phase + speedMps * 0.24f * dt) % 1.0f;  
                postInvalidateOnAnimation();  
            }  
        }  
    }
    """
        if "RoadMotionView roadView;" not in src:
            src = re.sub(r"(void\s+showSpeed\s*\(\s*\)\s*\{)", road_motion + r"\n  \1", src, count=1)

        # Yolu arabanın arkasına yerleştir
        if "stage.addView(roadView" not in src:
            src = re.sub(
                r"([ \t]*)stage\.addView\(\s*carImg\b([^\n]*\);)",  
                r"\1// Asfalt ve çizgileri en arkaya ekle\n\1roadView = new RoadMotionView(this);\n\1stage.addView(roadView, new FrameLayout.LayoutParams(-1, -1));\n\1// Arabayı çizgilerin önüne ekle\n\1stage.addView(carImg\2\n\1carImg.setTranslationY(dp(44));",  
                src,  
                count=1,  
            )  

        # Hız güncellenirken çizgilerin de dönmesini sağla
        if "updateCarMotion(lastMps);" not in src:
            src = re.sub(
                r"(void\s+showSpeed\s*\(\s*\)\s*\{[\s\S]*?)(setIfChanged\(\s*speedNum\s*,[^;]+;\s*\n)(\s*\})",  
                r"\1\2        updateCarMotion(lastMps);\n\3",  
                src,  
                count=1,  
            )  

        # 2. "NEREYE?" BUTONUNU TÜM UYGULAMALARI AÇACAK ŞEKİLDE DEĞİŞTİR
        src = re.sub(
            r"go\.setOnClickListener\(v\s*->\s*\{\s*if\s*\(!open\(\"com\.waze\",\s*null\)\)\s*open\(\"com\.google\.android\.apps\.maps\",\s*null\);\s*\}\);", 
            "go.setOnClickListener(v -> {\n"
            "                Intent intent = new Intent(Intent.ACTION_MAIN);\n"
            "                intent.addCategory(Intent.CATEGORY_LAUNCHER);\n"
            "                startActivity(Intent.createChooser(intent, \"Navigasyon Uygulaması Seç\"));\n"
            "            });", 
            src, 
            count=1
        )

        # 3. WI-FI / BLUETOOTH YANINDAKİ MİNİ KUTUYU KALDIR VE KENDİ UYGULAMA SEÇİCİNİ KOY
        src = src.replace(
            'View t = statusTile(circleBg(0xFF10B981), new Glyph(Glyph.SUN), "Navigasyon", 2); // İkonu ve rengi değiştirdik',
            'View t = statusTile(circleBg(0xFF3B82F6), new Glyph(Glyph.NAV), "Uygulama", 2);\n'
            '        if (wVal != null) wVal.setVisibility(View.GONE);\n'
            '        if (wSub != null) wSub.setVisibility(View.GONE);'
        )
        src = src.replace(
            'View t = statusTile(circleBg(0xFFF59E0B), wIc, "--°", 2);',
            'View t = statusTile(circleBg(0xFF3B82F6), new Glyph(Glyph.NAV), "Uygulama", 2);\n'
            '        if (wVal != null) wVal.setVisibility(View.GONE);\n'
            '        if (wSub != null) wSub.setVisibility(View.GONE);'
        )
        src = re.sub(
            r"([ \t]*)quick\.addView\(\s*t\s*,[^\n]*\);",
            r"\1// Wi-Fi ve Bluetooth yanındaki mavi simge kaldırıldı",
            src,
            count=1,
        )
        if "Intent.createChooser(pickAppIntent" not in src:
            src = re.sub(
                r"([ \t]*)(quick\.addView\(\s*btTile\b[^\n]*;)",
                r"\1\2\n"
                r"\1View appPickBtn = new View(this);\n"
                r"\1GradientDrawable appPickBg = new GradientDrawable();\n"
                r"\1appPickBg.setColor(0x33FFFFFF);\n"
                r"\1appPickBg.setCornerRadius(dp(14));\n"
                r"\1appPickBtn.setBackground(appPickBg);\n"
                r"\1appPickBtn.setOnClickListener(v -> {\n"
                r"\1    Intent pickAppIntent = new Intent(Intent.ACTION_MAIN);\n"
                r"\1    pickAppIntent.addCategory(Intent.CATEGORY_LAUNCHER);\n"
                r"\1    startActivity(Intent.createChooser(pickAppIntent, \"Uygulama Seç\"));\n"
                r"\1});\n"
                r"\1LinearLayout.LayoutParams apLp = new LinearLayout.LayoutParams(dp(44), dp(44));\n"
                r"\1apLp.leftMargin = dp(8);\n"
                r"\1quick.addView(appPickBtn, apLp);",
                src,
                count=1,
            )

        src = re.sub(
            r"t\.setOnClickListener\(v\s*->\s*\{\s*lastWeatherAt\s*=\s*0;\s*maybeWeather\(\);\s*\}\);",
            "t.setOnClickListener(v -> {\n"
            "                Intent pickAppIntent = new Intent(Intent.ACTION_MAIN);\n"
            "                pickAppIntent.addCategory(Intent.CATEGORY_LAUNCHER);\n"
            "                startActivity(Intent.createChooser(pickAppIntent, \"Uygulama Seç\"));\n"
            "            });",
            src
        )

        # 4. KIŞ LASTİĞİ UYARI KARTINDA KONUMA GÖRE HAVA DURUMUNU DA GÖSTER
        winter_widget_method = """
    View buildWinterWidget() {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.HORIZONTAL);
        card.setGravity(Gravity.CENTER_VERTICAL);
        card.setPadding(dp(16), dp(8), dp(18), dp(8));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(0xFF831843); 
        bg.setCornerRadius(dp(20));
        card.setBackground(bg);

        if (wIc == null) wIc = new Glyph(Glyph.SUN);
        ImageView iv = new ImageView(this);
        iv.setBackground(circleBg(0xFFF59E0B));
        iv.setImageDrawable(wIc);
        iv.setPadding(dp(10), dp(10), dp(10), dp(10));
        card.addView(iv, new LinearLayout.LayoutParams(dp(44), dp(44)));

        LinearLayout texts = new LinearLayout(this);
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setPadding(dp(12), 0, 0, 0);
        if (wSub == null) wSub = text(13, TXT, "sans-serif-medium");
        else {
            wSub.setTextColor(TXT);
            wSub.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
        }
        wSub.setText(R.string.weather_searching);
        texts.addView(wSub);
        TextView winterSub = text(11, 0xFFFBBF24, "sans-serif-medium");
        winterSub.setText("Kış Lastiği Uyarısı • 15 Kasım - 15 Nisan arası kış lastiği zorunludur");
        texts.addView(winterSub);
        card.addView(texts, new LinearLayout.LayoutParams(0, -2, 1));

        if (wVal == null) wVal = text(20, TXT, "sans-serif-black");
        else {
            wVal.setTextColor(TXT);
            wVal.setTextSize(TypedValue.COMPLEX_UNIT_SP, 20);
        }
        wVal.setText("--°");
        card.addView(wVal, new LinearLayout.LayoutParams(-2, -2));

        card.setOnClickListener(v -> {
            lastWeatherAt = 0;
            maybeWeather();
        });
        return card;
    }
    """
        if "buildWinterWidget()" not in src:
            src = re.sub(r"(void\s+buildStatus\s*\(\s*\)\s*\{)", winter_widget_method + r"\n  \1", src, count=1)
            src = src.replace(
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));",
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));\n    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(84));\n    wlp.topMargin = dp(12);\n    right.addView(buildWinterWidget(), wlp);"
            )

        # 5. GLYPH SINIFINA NAVIGASYON OKU EKLE
        if "static final int NAV = 5;" not in src:
            src = src.replace("static final int WIFI = 0, BT = 1, SUN = 2, CLOUD = 3, RAIN = 4;", "static final int WIFI = 0, BT = 1, SUN = 2, CLOUD = 3, RAIN = 4, NAV = 5;")
            nav_draw = """
      } else if (kind == NAV) {
        p.setStyle(Paint.Style.FILL);
        Path t = new Path();
        float cx = x + w / 2, cy = y + h / 2;
        t.moveTo(cx, y + h * 0.15f);
        t.lineTo(cx + w * 0.35f, y + h * 0.85f);
        t.lineTo(cx, y + h * 0.65f);
        t.lineTo(cx - w * 0.35f, y + h * 0.85f);
        t.close();
        c.drawPath(t, p);
      """
            src = src.replace("      } else {\n        p.setStyle(Paint.Style.FILL);\n        float by = kind == RAIN", nav_draw + "\n      } else {\n        p.setStyle(Paint.Style.FILL);\n        float by = kind == RAIN")

        hf.write_text(src, encoding="utf-8")

def patch_map_limits():
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".java", ".kt"}: continue
        if "build" in path.parts or ".git" in path.parts: continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        new_txt = txt
        new_txt = re.sub(r"\b(MAX_TILES|maxTiles)\s*=\s*\d+", r"\1 = 250000", new_txt)
        new_txt = re.sub(r"\btiles\s*>\s*5000\b", "tiles > 120000", new_txt)
        new_txt = re.sub(r"\btiles\s*>\s*15000\b", "tiles > 250000", new_txt)
        new_txt = re.sub(r"\btiles\s*>\s*25000\b", "tiles > 250000", new_txt)
        if new_txt != txt: path.write_text(new_txt, encoding="utf-8")

def patch_remaining_strings(present_keys: set):
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".java", ".kt"}: continue
        if "build" in path.parts or ".git" in path.parts: continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        new_txt = txt
        for k, tr in TR_STRINGS.items():
            if k not in present_keys:
                escaped = tr.replace("\\", "\\\\").replace('"', '\\"')
                new_txt = re.sub(rf"\bgetString\(\s*R\.string\.{re.escape(k)}\s*\)", f'"{escaped}"', new_txt)
                new_txt = re.sub(rf"\bR.string.{re.escape(k)}\b", f'"{escaped}"', new_txt)
        if new_txt != txt: path.write_text(new_txt, encoding="utf-8")

def main():
    sync_car_assets()
    present_keys = patch_strings_xml()
    patch_home_java()
    patch_map_limits()
    patch_remaining_strings(present_keys)

if __name__ == "__main__":
    main()
