#!/usr/bin/env python3
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape
try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = Path(".")
APP_NAME = "ŞAHİN-Launcher"

TR_STRINGS = {
    "app_name": APP_NAME,
    "car_label": "ARABAM",
    "car_default_name": "Fiat Linea 2012",
    "car_default_details": "16 ALJ 169 • Beyaz",
    "car_edit": "Düzenle",
    "car_edit_title": "Araç Bilgileri",
    "car_name_hint": "Araç adı",
    "car_details_hint": "Plaka / renk",
    "car_choose_photo": "Fotoğraf Seç",
    "car_remove_photo": "Fotoğrafı Kaldır",
    "car_photo_error": "Fotoğraf kaydedilemedi",
    "car_no_gallery": "Galeri bulunamadı",
    "vehicle_data": "Araç Verisi",
    "save": "Kaydet",
    "cancel": "İptal",
    "close": "Kapat",
    "settings": "Ayarlar",
    "settings_units": "BİRİMLER",
    "units_metric": "km/h • km",
    "units_imperial": "mph • mil",
    "settings_panel": "SAĞ PANEL GENİŞLİĞİ",
    "panel_auto": "Otomatik",
    "panel_medium": "Orta",
    "panel_small": "Dar",
    "panel_hidden": "Gizli",
    "settings_offline_maps": "ÇEVRİMDIŞI HARİTALAR",
    "offline_none": "İndirilmiş harita yok",
    "offline_area_info": "%1$s • %2$s%3$s",
    "offline_other_server": "Farklı sunucu",
    "offline_show": "Göster",
    "offline_delete": "Sil",
    "offline_delete_confirm": "Silinsin mi?",
    "offline_choose_area": "Bölge Seç",
    "offline_downloading": "İndiriliyor... %%%2$d",
    "offline_failed": "İndirilemedi",
    "offline_partial": "Kısmen indirildi",
    "offline_done": "İndirildi",
    "offline_cancel_confirm": "İptal edilsin mi?",
    "offline_stop": "Durdur",
    "offline_keep": "Devam Et",
    "detail_low": "Düşük",
    "detail_medium": "Orta",
    "detail_high": "Yüksek",
    "detail_max": "En Yüksek",
    "settings_server": "HARİTA SUNUCUSU",
    "server_osm": "OSM (Varsayılan)",
    "server_desc": "Kendi sunucunuz veya çevrimdışı indirmeye izin veren sağlayıcı daha büyük alanları indirmenizi sağlar.",
    "server_hint": "Kendi sunucunuz veya çevrimdışı indirmeye izin veren sağlayıcı daha büyük alanları indirmenizi sağlar.",
    "server_help": "Döşeme URL şablonunu girin (z, x, y ve isteğe bağlı s değerleriyle). Açık bırakmak varsayılan OpenStreetMap'i kullanır.",
    "server_invalid": "Geçerli bir http(s) URL'si girin ve z, x, y değerlerini ekleyin.",
    "server_osm_short": "OSM Varsayılanı",
    "server_change": "Sunucuyu Değiştir",
    "server_title": "Sunucu URL",
    "offline_streets": "ÇEVRİMDİŞİ SOKAK İSİMLERİ",
    "offline_streets_desc": "İnternet olmadan sokak isimlerini göstermek için bölgeniz için oluşturulmuş streets.bin dosyasını yükleyin (README'ye bakın).",
    "settings_streets": "ÇEVRİMDİŞİ SOKAK İSİMLERİ",
    "settings_streets_hint": "İnternet olmadan sokak isimlerini göstermek için bölgeniz için oluşturulmuş streets.bin dosyasını yükleyin (README'ye bakın).",
    "settings_streets_import": "streets.bin İçe Aktar...",
    "import_streets_bin": "streets.bin İçe Aktar...",
    "streets_imported": "Çevrimdışı sokak dosyası yüklendi.",
    "streets_invalid": "Geçersiz streets.bin dosyası (KCR1 başlığı bekleniyor).",
    "search_city_or_place": "Şehir veya yer ara",
    "area_search_hint": "Şehir veya yer ara",
    "search": "Ara",
    "area_search": "Ara",
    "offline_map_hint": "ÇEVRİMDIŞI HARİTA • ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN",
    "area_title": "ÇEVRİMDIŞI HARİTA • ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN",
    "too_big_for_osm": "OpenStreetMap sunucuları için çok büyük (indirme başına daha fazla karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "area_osm_limit": "OpenStreetMap sunucuları için çok büyük (indirme başına daha fazla karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "area_too_big": "Seçilen alan çok büyük (karo sınırını aşıyor). Yakınlaştırın veya detayı düşürün.",
    "area_size": "Yaklaşık %1$s karo (%2$s)",
    "area_detail": "Detay: %1$s",
    "area_download": "İndir",
    "area_not_found": "Konum bulunamadı.",
    "area_name_title": "Çevrimdışı Alan Adı",
    "area_name_hint": "Örn. Bozüyük - Eskişehir",
    "area_default_name": "Alan %1$d",
    "download": "İndir",
    "detail_prefix": "Detay:",
    "trip": "YOLCULUK",
    "driving": "SÜRÜŞ",
    "top_speed": "EN YÜKSEK HIZ",
    "total": "TOPLAM",
    "trip_none": "Aktif yolculuk yok",
    "trip_since": "Başlangıç: %1$s",
    "you_are_on": "BULUNDUĞUNUZ YOL",
    "where_to": "Nereye?",
    "searching_gps": "GPS aranıyor...",
    "gps_off": "GPS kapalı",
    "gps_off_label": "GPS KAPALI",
    "gps_searching_label": "GPS ARANIYOR",
    "gps_last_position_label": "SON KONUM",
    "offline_last_street": "SON BİLİNEN SOKAK",
    "no_location_permission": "Konum izni yok",
    "osm_attribution": "© OpenStreetMap",
    "wifi": "Wi-Fi",
    "bluetooth": "Bluetooth",
    "state_off": "Kapalı",
    "wifi_no_network": "Ağ Yok",
    "wifi_connected": "Bağlı",
    "bt_device": "Bluetooth Cihazı",
    "bt_none_connected": "Cihaz yok",
    "weather_searching": "Hava durumu...",
    "weather_clear": "Açık",
    "weather_partly_cloudy": "Parçalı Bulutlu",
    "weather_overcast": "Kapalı",
    "weather_fog": "Sisli",
    "weather_thunderstorm": "Fırtına",
    "weather_showers": "Sağanak",
    "weather_rain": "Yağmurlu",
    "weather_snow": "Karlı",
    "weather_sleet": "Sulu Kar",
    "weather_drizzle": "Çiseleyen",
    "media_music": "MÜZİK",
    "media_playing": "ÇALIYOR • %1$s",
    "media_paused": "DURAKLATILDI • %1$s",
    "media_last_played": "SON ÇALAN • %1$s",
    "media_need_access": "Bildirim erişimi gerekli",
    "media_tap_to_allow": "Bildirim erişimine izin verin",
    "media_bluetooth": "Bluetooth Ses",
    "media_bluetooth_hint": "Telefon üzerinden çalınıyor",
    "media_nothing_playing": "Çalan parça yok",
    "media_tap_to_open": "Oynatıcıyı açmak için dokunun",
    "all_apps": "Tüm Uygulamalar",
    "choose_shortcut_app": "Kısayol Uygulaması Seç",
    "remove_shortcut": "Kısayolu Kaldır",
}

PHRASE_REPLACEMENTS = {
    "Your own server or a provider that allows offline use lets you download bigger areas.": "Kendi sunucunuz veya çevrimdışı indirmeye izin veren sağlayıcı daha büyük alanları indirmenizi sağlar.",
    "OFFLINE STREET NAMES": "ÇEVRİMDİŞİ SOKAK İSİMLERİ",
    "Load a streets.bin built for your region (see the README) to show street names without internet.": "İnternet olmadan sokak isimlerini göstermek için bölgeniz için oluşturulmuş streets.bin dosyasını yükleyin (README'ye bakın).",
    "Import streets.bin...": "streets.bin İçe Aktar...",
    "Search a city or place": "Şehir veya yer ara",
    "OFFLINE MAP · MOVE AND ZOOM THE MAP TO FIT THE AREA IN THE FRAME": "ÇEVRİMDIŞI HARİTA • ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN",
    "OFFLINE MAP • MOVE AND ZOOM THE MAP TO FIT THE AREA IN THE FRAME": "ÇEVRİMDIŞI HARİTA • ALANI ÇERÇEVEYE SIĞDIRMAK İÇİN HARİTAYI KAYDIRIN VE YAKINLAŞTIRIN",
    "Too big for the OpenStreetMap servers (they allow 250 detailed tiles per download). Zoom in, lower the detail or set your own map server in Settings.": "OpenStreetMap sunucuları için çok büyük. Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "Search": "Ara",
    "Download": "İndir",
}

REQUIRED_PERMISSIONS = [
    "android.permission.RECORD_AUDIO",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.INTERNET",
    "android.permission.ACCESS_NETWORK_STATE",
    "android.permission.WAKE_LOCK",
]


def to_android_xml_text(val: str) -> str:
    cleaned = val.replace("\\", "")
    return escape(cleaned, entities={"'": "\\'", '"': '\\"'})


def inject_manifest_permissions(manifest_xml: str) -> str:
    missing = [p for p in REQUIRED_PERMISSIONS if p not in manifest_xml]
    if not missing:
        return manifest_xml
    perm_lines = "".join(f'    <uses-permission android:name="{p}" />\n' for p in missing)
    if "<application" in manifest_xml:
        return manifest_xml.replace("<application", perm_lines + "<application", 1)
    if "</manifest>" in manifest_xml:
        return manifest_xml.replace("</manifest>", perm_lines + "</manifest>", 1)
    return manifest_xml


def patch_app_branding_and_permissions():
    for path in ROOT.rglob("*"):
        if not path.is_file() or "build" in path.parts or ".git" in path.parts:
            continue
        if path.name in {"settings.gradle", "settings.gradle.kts", "AndroidManifest.xml"}:
            txt = path.read_text(encoding="utf-8", errors="ignore")
            new_txt = re.sub(
                r'(rootProject\.name\s*=\s*["\'])([^"\']+)(["\'])',
                rf'\g<1>{APP_NAME}\g<3>',
                txt,
            )
            new_txt = re.sub(
                r'(android:label\s*=\s*["\'])(?!@)([^"\']+)(["\'])',
                rf'\g<1>{APP_NAME}\g<3>',
                new_txt,
            )
            if path.name == "AndroidManifest.xml":
                new_txt = inject_manifest_permissions(new_txt)
            if new_txt != txt:
                path.write_text(new_txt, encoding="utf-8")


def clean_transparent_bg(img_path: Path):
    if Image is None or not img_path.is_file():
        return
    im = Image.open(img_path).convert("RGBA")
    px = im.load()
    w, h = im.size
    corners = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    dark_corners = sum(
        1 for x, y in corners if px[x, y][0] < 48 and px[x, y][1] < 48 and px[x, y][2] < 48
    )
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
    drawable_dirs = [p for p in ROOT.rglob("drawable*") if p.is_dir() and "build" not in p.parts]
    off_src = next((p for p in targets if p.name == "car_off.png" and p.is_file()), None)
    on_src = next((p for p in targets if p.name == "car_on.png" and p.is_file()), None)
    gen_src = next((p for p in targets if p.name == "car_generic.png" and p.is_file()), None)
    for dd in drawable_dirs:
        if off_src:
            (dd / "car_off.png").write_bytes(off_src.read_bytes())
        if on_src:
            (dd / "car_on.png").write_bytes(on_src.read_bytes())
        chosen = off_src or on_src or gen_src
        if chosen:
            (dd / "car_generic.png").write_bytes(chosen.read_bytes())
        for ext in (".xml", ".webp", ".jpg"):
            old_f = dd / f"car_generic{ext}"
            if old_f.is_file():
                old_f.unlink()


def patch_strings_xml():
    res_dirs = [p for p in ROOT.rglob("res") if p.is_dir() and "build" not in p.parts]
    present_keys = set()
    for res_dir in res_dirs:
        strings_file = res_dir / "values" / "strings.xml"
        if not strings_file.is_file():
            continue
        txt = strings_file.read_text(encoding="utf-8", errors="ignore")
        new_txt = txt
        try:
            tree = ET.parse(strings_file)
            root = tree.getroot()
            for elem in root.findall("string"):
                k = elem.attrib.get("name", "")
                if k:
                    present_keys.add(k)
        except Exception:
            for m in re.finditer(r'<string\s+name="([^"]+)"', txt):
                present_keys.add(m.group(1))
        for k, tr in TR_STRINGS.items():
            safe_val = to_android_xml_text(tr)
            pattern = rf'(<string\s+name="{re.escape(k)}"[^>]*>)([\s\S]*?)(</string>)'
            if re.search(pattern, new_txt):
                new_txt = re.sub(pattern, rf"\g<1>{safe_val}\g<3>", new_txt, count=1)
            else:
                entry = f'    <string name="{k}">{safe_val}</string>\n'
                if "</resources>" in new_txt:
                    new_txt = new_txt.replace("</resources>", entry + "</resources>", 1)
        if new_txt != txt:
            strings_file.write_text(new_txt, encoding="utf-8")
    return present_keys


def replace_status_tile_block(src: str) -> str:
    lines = src.splitlines(keepends=True)
    out = []
    in_build_status = False
    brace_depth = 0
    replaced = False
    for line in lines:
        if not in_build_status and re.search(r"\bvoid\s+buildStatus\s*\(\s*\)\s*\{", line):
            in_build_status = True
            brace_depth = line.count("{") - line.count("}")
            out.append(line)
            continue
        if in_build_status and not replaced:
            stripped = line.strip()
            if "statusTile(" in stripped and ("\"--°\"" in stripped or ", 2)" in stripped):
                out.append("    buildQuickPlusTile();\n")
                brace_depth += line.count("{") - line.count("}")
                if brace_depth <= 0:
                    in_build_status = False
                continue
            if stripped.startswith("t.setOnClickListener("):
                replaced = True
                out.append("    if (wSub != null) wSub.setText(R.string.weather_searching);\n")
                brace_depth += line.count("{") - line.count("}")
                if brace_depth <= 0:
                    in_build_status = False
                continue
            out.append(line)
            if in_build_status:
                brace_depth += line.count("{") - line.count("}")
                if brace_depth <= 0:
                    in_build_status = False
            continue
        out.append(line)
    return "".join(out)


def inject_home_features(src: str) -> str:
    if "openWhereToDialog()" in src:
        # Yine de kritik iki bloğu yamalıyoruz (sesli arama fix)
        src = _patch_voice_dialog_fix(src)
        return src

    helper_block = r"""
String cachedWeatherSub = "";
String cachedWeatherVal = "";
boolean restoringWeatherCache = false;
boolean normalizingWeatherText = false;
boolean testWeatherOverride = false;
boolean simMotionActive = false;
float simSpeedMps = 0f;
float smoothedSpeedMps = 0f;
long lastWeatherFetchMs = 0L;
long lastTripSaveMs = 0L;
long lastPermissionPromptMs = 0L;
boolean tripRestoredOnce = false;
boolean restoringTripState = false;
boolean rightColumnLockedOnce = false;
TextView winterIconView;
TextView weatherAlertView;
TextView weatherRefreshBtnTv;
View winterCardView;
ImageView quickPlusIv;
final android.os.Handler lightUiHandler = new android.os.Handler(android.os.Looper.getMainLooper());
final Runnable simMotionRunnable = new Runnable() {
    @Override
    public void run() {
        if (!simMotionActive) return;
        float spd = Math.max(1.0f, simSpeedMps);
        lastMps = spd;
        double stepM = spd * 0.5;
        for (String fname : new String[]{"tripDist", "tripMeters", "distanceM", "distMeters"}) {
            try {
                java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
                f.setAccessible(true);
                if (f.getType() == double.class) f.setDouble(Home.this, f.getDouble(Home.this) + stepM);
                else if (f.getType() == float.class) f.setFloat(Home.this, f.getFloat(Home.this) + (float) stepM);
            } catch (Exception ignored) {}
        }
        for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}) {
            try {
                java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
                f.setAccessible(true);
                if (f.getType() == float.class && f.getFloat(Home.this) < spd) f.setFloat(Home.this, spd);
                else if (f.getType() == double.class && f.getDouble(Home.this) < (double) spd) f.setDouble(Home.this, (double) spd);
            } catch (Exception ignored) {}
        }
        for (String fname : new String[]{"driveMs", "movingMs", "tripMs", "elapsedMs"}) {
            try {
                java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
                f.setAccessible(true);
                if (f.getType() == long.class) f.setLong(Home.this, f.getLong(Home.this) + 500L);
            } catch (Exception ignored) {}
        }
        updateCarMotion(spd);
        if (speedNum != null) {
            speedNum.setText(String.valueOf(Math.round(spd * 3.6f)));
        }
        lightUiHandler.postDelayed(this, 500L);
    }
};
final Runnable hourlyWeatherRunnable = new Runnable() {
    @Override
    public void run() {
        triggerWeatherRefreshFromGps(false);
        lightUiHandler.postDelayed(this, 3600000L);
    }
};
java.util.List<String> getMissingRuntimePermissions() {
    java.util.List<String> needed = new java.util.ArrayList<>();
    if (android.os.Build.VERSION.SDK_INT >= 23) {
        for (String p : new String[]{
                android.Manifest.permission.ACCESS_FINE_LOCATION,
                android.Manifest.permission.ACCESS_COARSE_LOCATION,
                android.Manifest.permission.RECORD_AUDIO
        }) {
            if (checkSelfPermission(p) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                needed.add(p);
            }
        }
        if (android.os.Build.VERSION.SDK_INT >= 33) {
            String notifPerm = "android.permission.POST_NOTIFICATIONS";
            if (checkSelfPermission(notifPerm) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                needed.add(notifPerm);
            }
        }
    }
    return needed;
}
void requestRuntimePermissionsOnce(boolean forcePrompt) {
    if (android.os.Build.VERSION.SDK_INT < 23) return;
    java.util.List<String> needed = getMissingRuntimePermissions();
    if (needed.isEmpty()) return;
    long now = SystemClock.uptimeMillis();
    if (!forcePrompt && (now - lastPermissionPromptMs) < 3000L) return;
    lastPermissionPromptMs = now;
    try {
        requestPermissions(needed.toArray(new String[0]), 9501);
    } catch (Exception ignored) {}
}
boolean hasRecordAudioPermission() {
    if (android.os.Build.VERSION.SDK_INT < 23) return true;
    return checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)
            == android.content.pm.PackageManager.PERMISSION_GRANTED;
}
Double parseTemperatureCelsius() {
    if (wVal != null && wVal.getText() != null) {
        String raw = wVal.getText().toString().trim();
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("(-?\\d+(?:[.,]\\d+)?)").matcher(raw);
        if (m.find()) {
            try {
                double v = Double.parseDouble(m.group(1).replace(",", "."));
                if (raw.toLowerCase(java.util.Locale.ROOT).contains("f")) {
                    v = (v - 32.0) * 5.0 / 9.0;
                }
                return v;
            } catch (Exception ignored) {}
        }
    }
    return null;
}
String normalizeWeatherConditionLabel(String raw) {
    if (raw == null) return "";
    String trimmed = raw.trim();
    if (trimmed.isEmpty()) return "";
    String low = trimmed.toLowerCase(java.util.Locale.ROOT);
    if (low.contains("kar") || low.contains("snow") || low.contains("sleet") || low.contains("blizzard")) {
        return low.contains("sulu") || low.contains("sleet") ? "Sulu Kar" : "Karlı";
    }
    if (low.contains("sağanak") || low.contains("shower")) return "Sağanak";
    if (low.contains("yağmur") || low.contains("rain")) return "Yağmurlu";
    if (low.contains("çise") || low.contains("drizzle")) return "Çiseleyen";
    if (low.contains("fırtına") || low.contains("thunder")) return "Fırtına";
    if (low.contains("sis") || low.contains("fog") || low.contains("mist")) return "Sisli";
    if (low.contains("parçalı") || low.contains("partly")) return "Parçalı Bulutlu";
    if (low.contains("kapalı") || low.contains("bulut") || low.contains("cloud") || low.contains("overcast")) return "Kapalı";
    if (low.contains("açık") || low.contains("clear")) return "Açık";
    return trimmed;
}
void refreshIcingAlertStatus() {
    Double tempC = parseTemperatureCelsius();
    boolean icy = (tempC != null && tempC <= 1.5);
    if (roadView != null) {
        roadView.setFrostyRoad(icy);
    }
    if (weatherAlertView == null) return;
    if (icy) {
        weatherAlertView.setText("DİKKAT BUZLANMA OLABİLİR");
        weatherAlertView.setTextColor(0xFFFDE047);
        weatherAlertView.setVisibility(View.VISIBLE);
    } else {
        weatherAlertView.setText("");
        weatherAlertView.setVisibility(View.GONE);
    }
}
void persistWeatherSnapshot() {
    if (restoringWeatherCache || normalizingWeatherText || testWeatherOverride) return;
    String s = (wSub != null && wSub.getText() != null) ? wSub.getText().toString().trim() : "";
    String v = (wVal != null && wVal.getText() != null) ? wVal.getText().toString().trim() : "";
    String low = s.toLowerCase(java.util.Locale.ROOT);
    boolean validSub = !s.isEmpty() && !low.contains("aranıyor") && !low.contains("searching") && !low.contains("güncellen");
    boolean validVal = !v.isEmpty() && !v.startsWith("--");
    if (!validSub && !validVal) return;
    if (s.equals(cachedWeatherSub) && v.equals(cachedWeatherVal)) return;
    cachedWeatherSub = s;
    cachedWeatherVal = v;
    getSharedPreferences("weather_cache", MODE_PRIVATE).edit()
            .putString("sub", s).putString("val", v).apply();
}
void restoreWeatherSnapshotIfNeeded() {
    if (testWeatherOverride) return;
    android.content.SharedPreferences sp = getSharedPreferences("weather_cache", MODE_PRIVATE);
    String savedSub = sp.getString("sub", "");
    String savedVal = sp.getString("val", "");
    if ((savedSub == null || savedSub.isEmpty()) && (savedVal == null || savedVal.isEmpty())) return;
    cachedWeatherSub = normalizeWeatherConditionLabel(savedSub != null ? savedSub : "");
    cachedWeatherVal = savedVal != null ? savedVal : "";
    restoringWeatherCache = true;
    try {
        if (wSub != null && !cachedWeatherSub.isEmpty()) {
            String curSub = wSub.getText() == null ? "" : wSub.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
            if (curSub.isEmpty() || curSub.contains("aranıyor") || curSub.contains("searching") || curSub.contains("hata")) {
                wSub.setText(cachedWeatherSub);
            }
        }
        if (wVal != null && !cachedWeatherVal.isEmpty()) {
            String curVal = wVal.getText() == null ? "" : wVal.getText().toString().trim();
            if (curVal.isEmpty() || curVal.startsWith("--")) {
                wVal.setText(cachedWeatherVal);
            }
        }
    } finally {
        restoringWeatherCache = false;
    }
}
void syncWeatherIconKind(String s) {
    if (winterIconView == null) return;
    int badgeBg = 0xFFF59E0B;
    String emoji = "☀️";
    if (s.contains("kar") || s.contains("snow") || s.contains("sleet")) {
        badgeBg = 0xFF38BDF8; emoji = "❄️";
    } else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına")
            || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) {
        badgeBg = 0xFF0284C7; emoji = "🌧️";
    } else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) {
        badgeBg = 0xFF64748B; emoji = "🌫️";
    } else if (s.contains("bulut") || s.contains("kapalı") || s.contains("cloud") || s.contains("overcast")) {
        badgeBg = 0xFF475569; emoji = "☁️";
    }
    if (!emoji.contentEquals(winterIconView.getText())) {
        winterIconView.setBackground(circleBg(badgeBg));
        winterIconView.setText(emoji);
    }
}
void syncWeatherFxFromLabel(CharSequence label) {
    String raw = label == null ? "" : label.toString().trim();
    String norm = normalizeWeatherConditionLabel(raw);
    if (!normalizingWeatherText && wSub != null && !norm.isEmpty() && !norm.equals(raw)) {
        normalizingWeatherText = true;
        try { wSub.setText(norm); } finally { normalizingWeatherText = false; }
        raw = norm;
    }
    String s = raw.toLowerCase(java.util.Locale.ROOT);
    syncWeatherIconKind(s);
    refreshIcingAlertStatus();
    if (roadView == null) return;
    int mode = RoadMotionView.FX_NONE;
    if (s.contains("kar") || s.contains("snow") || s.contains("sleet")) mode = RoadMotionView.FX_SNOW;
    else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına")
            || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) mode = RoadMotionView.FX_RAIN;
    else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) mode = RoadMotionView.FX_FOG;
    roadView.setWeatherMode(mode);
}
GeoPoint getBestGpsOrMapPoint() {
    if (lastLoc != null) return new GeoPoint(lastLoc);
    try {
        android.location.LocationManager lm = (android.location.LocationManager) getSystemService(Context.LOCATION_SERVICE);
        if (lm != null && (checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED
                || checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED)) {
            android.location.Location g = lm.getLastKnownLocation(android.location.LocationManager.GPS_PROVIDER);
            if (g == null) g = lm.getLastKnownLocation(android.location.LocationManager.NETWORK_PROVIDER);
            if (g != null) return new GeoPoint(g.getLatitude(), g.getLongitude());
        }
    } catch (Exception ignored) {}
    if (map != null) return new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
    return new GeoPoint(39.908, 30.004);
}
String mapOpenMeteoCodeTr(int code) {
    if (code == 0) return "Açık";
    if (code == 1 || code == 2) return "Parçalı Bulutlu";
    if (code == 3) return "Kapalı";
    if (code == 45 || code == 48) return "Sisli";
    if (code >= 51 && code <= 57) return "Çiseleyen";
    if (code >= 61 && code <= 67) return "Yağmurlu";
    if (code >= 71 && code <= 77) return "Karlı";
    if (code >= 80 && code <= 82) return "Sağanak";
    if (code >= 85 && code <= 86) return "Karlı";
    if (code >= 95) return "Fırtına";
    return "Kapalı";
}
void triggerWeatherRefreshFromGps(boolean manual) {
    long now = SystemClock.uptimeMillis();
    if (!manual && (now - lastWeatherFetchMs) < 3500000L) {
        restoreWeatherSnapshotIfNeeded();
        return;
    }
    lastWeatherFetchMs = now;
    testWeatherOverride = false;
    restoreWeatherSnapshotIfNeeded();
    if (manual) {
        Toast.makeText(this, "GPS konumundan hava durumu güncelleniyor...", Toast.LENGTH_SHORT).show();
    }
    final GeoPoint gp = getBestGpsOrMapPoint();
    new Thread(() -> {
        try {
            String u = String.format(java.util.Locale.US,
                    "https://api.open-meteo.com/v1/forecast?latitude=%.4f&longitude=%.4f&current=temperature_2m,weather_code&timezone=auto",
                    gp.getLatitude(), gp.getLongitude());
            java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
            c.setRequestProperty("User-Agent", USER_AGENT);
            c.setConnectTimeout(6000);
            c.setReadTimeout(6000);
            String body;
            try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
                body = sc.hasNext() ? sc.next() : "";
            }
            JSONObject root = new JSONObject(body);
            JSONObject cur = root.optJSONObject("current");
            if (cur != null) {
                final int tempC = (int) Math.round(cur.optDouble("temperature_2m", 0.0));
                final String cond = mapOpenMeteoCodeTr(cur.optInt("weather_code", 3));
                ui.post(() -> {
                    normalizingWeatherText = true;
                    try {
                        if (wSub != null) wSub.setText(cond);
                        if (wVal != null) wVal.setText(tempC + "°");
                    } finally {
                        normalizingWeatherText = false;
                    }
                    persistWeatherSnapshot();
                    syncWeatherFxFromLabel(cond);
                    if (manual) Toast.makeText(this, cond + " • " + tempC + "°", Toast.LENGTH_SHORT).show();
                });
                return;
            }
        } catch (Exception ignored) {}
        ui.post(() -> {
            restoreWeatherSnapshotIfNeeded();
            if (manual) Toast.makeText(this, "İnternet yok; son kayıtlı hava durumu gösteriliyor", Toast.LENGTH_SHORT).show();
        });
    }).start();
}
void applyTestCarSpeed(float mps, boolean enableMotion) {
    simMotionActive = enableMotion && mps > 0.2f;
    simSpeedMps = simMotionActive ? mps : 0f;
    lightUiHandler.removeCallbacks(simMotionRunnable);
    lastMps = simMotionActive ? mps : 0f;
    updateCarMotion(lastMps);
    if (speedNum != null) {
        speedNum.setText(String.valueOf(Math.round(lastMps * 3.6f)));
    }
    if (simMotionActive) {
        lightUiHandler.postDelayed(simMotionRunnable, 500L);
    }
}
void exitTestModeCompletely() {
    simMotionActive = false;
    simSpeedMps = 0f;
    testWeatherOverride = false;
    lightUiHandler.removeCallbacks(simMotionRunnable);
    lastMps = 0f;
    smoothedSpeedMps = 0f;
    updateCarMotion(0f);
    if (speedNum != null) speedNum.setText("0");
    restoreWeatherSnapshotIfNeeded();
    if (wSub != null) syncWeatherFxFromLabel(wSub.getText());
    Toast.makeText(this, "Test modu kapatıldı, gerçek sensör aktif", Toast.LENGTH_SHORT).show();
}
void applyTestWeather(String condLabel, String tempText, int fxMode, boolean icy) {
    testWeatherOverride = true;
    normalizingWeatherText = true;
    try {
        if (wSub != null) wSub.setText(condLabel);
        if (wVal != null) wVal.setText(tempText);
    } finally {
        normalizingWeatherText = false;
    }
    syncWeatherIconKind(condLabel.toLowerCase(java.util.Locale.ROOT));
    if (roadView != null) {
        roadView.setFrostyRoad(icy);
        roadView.setWeatherMode(fxMode);
        roadView.invalidate();
    }
    refreshIcingAlertStatus();
}
void openSimulationTestMenu() {
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(true);
    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(20), dp(14), dp(20), dp(14));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams
