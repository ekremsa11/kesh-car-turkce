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

        # 1. ESKİ KODLARI TEMİZLE (Hava durumu, eski yol vs.)
        src = re.sub(r"\n?\s*RoadMotionView\s+roadView;\s*\n\s*boolean\s+carMoving;\s*", "\n", src)
        src = re.sub(r"\n?\s*void\s+updateCarMotion\s*\(\s*float\s+mps\s*\)\s*\{[\s\S]*?\n\s*\}\s*\n(?=\s*class\s+RoadMotionView\b)", "\n", src)
        src = re.sub(r"\n?\s*class\s+RoadMotionView\s+extends\s+View\s*\{[\s\S]*?\n\s*\}\s*\n", "\n", src)
        src = re.sub(r"\s*roadView\s*=\s*new\s+RoadMotionView\(this\);\s*\n\s*FrameLayout\.LayoutParams\s+rvl\s*=\s*new\s+FrameLayout\.LayoutParams\([^;]*\);\s*\n\s*rvl\.bottomMargin\s*=\s*dp\(\d+\);\s*\n\s*stage\.addView\(roadView,\s*rvl\);\s*\n", "\n", src)
        src = re.sub(r"\n\s*updateCarMotion\(lastMps\);\s*", "\n", src)
        src = re.sub(r"\n\s*carImg\.setTranslationY\([^;]*\);\s*", "\n", src)
        
        # Hava durumu widget'ını sil
        src = re.sub(r"LinearLayout\.LayoutParams wlp = new LinearLayout\.LayoutParams\(-1, dp\(92\)\);\s*wlp\.topMargin = dp\(12\);\s*right\.addView\(buildWeatherWidget\(\), wlp\);", "", src)
        src = re.sub(r"View buildWeatherWidget\(\)\s*\{[\s\S]*?return card;\s*\}", "", src)
        src = re.sub(r"String buildWeatherAlertText\(int tempC, int code\)\s*\{[\s\S]*?return \"\";\s*\}", "", src)
        src = re.sub(r"boolean isWinterTireSeason\(\)\s*\{[\s\S]*?return false;\s*\}", "", src)
        src = re.sub(r"TextView wLoc, wRange, wAlert, qAppVal, qAppSub;", "", src)
        src = re.sub(r"if \(wAlert != null\) \{[\s\S]*?\}", "", src)
        src = re.sub(r"card\.setOnClickListener\(v -> \{ lastWeatherAt = 0; maybeWeather\(\); \}\);", "", src)


        # 2. YENİ KODLARI EKLE (Yol Çizgileri, Kısayollar vs.)
        helper_methods = """  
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

    // Sağ üstteki widget'ları özelleştirme metodu
    void buildCustomShortcuts() {
        if (quick == null) return;
        quick.removeAllViews();
        quick.setWeightSum(3); 
        
        // İSTEDİĞİN UYGULAMALARI BURAYA EKLE (Paket adı, İsim, İkon)
        // İkonlar için projeye resim eklemen gerekebilir. Şimdilik android varsayılan ikonlarını kullanıyoruz.
        addAppShortcut("com.spotify.music", "Spotify", android.R.drawable.ic_media_play);
        addAppShortcut("com.google.android.youtube", "YouTube", android.R.drawable.ic_media_play);
        addAppShortcut("com.google.android.apps.maps", "Maps", android.R.drawable.ic_dialog_map);
    }

    void addAppShortcut(String pkg, String label, int iconRes) {
        LinearLayout ll = new LinearLayout(this);
        ll.setOrientation(LinearLayout.VERTICAL);
        ll.setGravity(Gravity.CENTER);
        ll.setLayoutParams(new LinearLayout.LayoutParams(0, -1, 1f));

        ImageView iv = new ImageView(this);
        iv.setImageResource(iconRes);
        iv.setColorFilter(0xFFFFFFFF);
        int pad = dp(12);
        iv.setPadding(pad, pad, pad, pad);
        ll.addView(iv, new LinearLayout.LayoutParams(dp(48), dp(48)));

        TextView tv = new TextView(this);
        tv.setText(label);
        tv.setTextColor(0xFFFFFFFF);
        tv.setTextSize(10);
        ll.addView(tv);

        ll.setOnClickListener(v -> {
            Intent intent = getPackageManager().getLaunchIntentForPackage(pkg);
            if (intent != null) startActivity(intent);
        });
        quick.addView(ll);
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

        # Metotları showSpeed'in üstüne ekle
        if "RoadMotionView roadView;" not in src:
            src = re.sub(r"(void\s+showSpeed\s*\(\s*\)\s*\{)", helper_methods + r"\n  \1", src, count=1)

        # 3. ARABAYI VE YOLU STAGE'E EKLE (Çizgilerin geri gelmesi için kritik kısım)
        # Önce RoadMotionView'ı, sonra carImg'yi ekliyoruz ki araba çizgilerin üstünde kalsın.
        if "stage.addView(roadView" not in src:
            src = re.sub(
                r"([ \t]*)stage\.addView\(\s*carImg\b([^\n]*\);)",  
                r"\1// Asfalt ve çizgileri en arkaya ekle\n\1roadView = new RoadMotionView(this);\n\1stage.addView(roadView, new FrameLayout.LayoutParams(-1, -1));\n\1// Arabayı çizgilerin önüne ekle\n\1stage.addView(carImg\2\n\1carImg.setTranslationY(dp(44));",  
                src,  
                count=1,  
            )  

        # 4. WIDGET'LARI DEĞİŞTİR (buildStatus yerine kendi ikonlarımızı koy)
        if "buildCustomShortcuts()" not in src:
            src = re.sub(r"buildStatus\(\);", "buildCustomShortcuts();", src)

        # 5. "NEREYE?" BUTONUNU TÜM UYGULAMALARI AÇACAK ŞEKİLDE DEĞİŞTİR
        # Orijinal koddaki harita açma intentini bulup, tüm uygulamaları listeleyen chooser ile değiştiriyoruz.
        src = re.sub(
            r"startActivity\(new Intent\(.*?\)\);", 
            "Intent intent = new Intent(Intent.ACTION_MAIN); intent.addCategory(Intent.CATEGORY_LAUNCHER); startActivity(Intent.createChooser(intent, \"Harita Uygulaması Seç\"));", 
            src, 
            count=1
        )

        # Hız güncellemelerinde çizgilerin de hareket etmesini sağla
        if "updateCarMotion(lastMps);" not in src:
            src = re.sub(
                r"(void\s+showSpeed\s*\(\s*\)\s*\{[\s\S]*?)(setIfChanged\(\s*speedNum\s*,[^;]+;\s*\n)(\s*\})",  
                r"\1\2        updateCarMotion(lastMps);\n\3",  
                src,  
                count=1,  
            )  

        # Araba ismini ve plakasını varsayılan yap
        src = re.sub(r"carName\.setText\([^;]+\);", 'carName.setText(n.isEmpty() ? "Fiat Linea 2012" : n);', src, count=1)
        src = re.sub(r"carDetails\.setText\([^;]+\);", 'carDetails.setText(d.isEmpty() ? "16 ALJ 169 • Beyaz" : d);', src, count=1)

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
