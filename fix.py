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
    "too_big_for_osm": "OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "area_osm_limit": "OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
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
    "Too big for the OpenStreetMap servers (they allow 250 detailed tiles per download). Zoom in, lower the detail or set your own map server in Settings.": "OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "Search": "Ara",
    "Download": "İndir",
}


def to_android_xml_text(val: str) -> str:
    cleaned = val.replace("\\", "")
    return escape(cleaned, entities={"'": "\\'", '"': '\\"'})


def patch_app_branding():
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

    return "".join(out)


def inject_weather_fx_hooks(src: str) -> str:
    if "syncWeatherFxFromLabel(" in src:
        return src

    hook_helper = r"""
  String cachedWeatherSub = "";
  String cachedWeatherVal = "";
  boolean restoringWeatherCache = false;
  long lastWeatherPersistMs = 0L;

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

  void refreshIcingAlertStatus() {
    if (weatherAlertView == null) return;
    Double tempC = parseTemperatureCelsius();
    if (tempC != null && tempC < 2.0) {
      if (!"DİKKAT BUZLANMA OLABİLİR".contentEquals(weatherAlertView.getText())) {
        weatherAlertView.setText("DİKKAT BUZLANMA OLABİLİR");
        weatherAlertView.setTextColor(0xFFFDE047);
      }
      if (weatherAlertView.getVisibility() != View.VISIBLE) {
        weatherAlertView.setVisibility(View.VISIBLE);
      }
    } else {
      if (weatherAlertView.getVisibility() != View.GONE) {
        weatherAlertView.setText("");
        weatherAlertView.setVisibility(View.GONE);
      }
    }
  }

  void persistWeatherSnapshot() {
    if (restoringWeatherCache) return;
    long now = SystemClock.uptimeMillis();
    if (now - lastWeatherPersistMs < 3000L) return;
    lastWeatherPersistMs = now;
    String s = (wSub != null && wSub.getText() != null) ? wSub.getText().toString().trim() : "";
    String v = (wVal != null && wVal.getText() != null) ? wVal.getText().toString().trim() : "";
    String low = s.toLowerCase(java.util.Locale.ROOT);
    boolean validSub = !s.isEmpty() && !low.contains("aranıyor") && !low.contains("searching") && !low.contains("güncellen");
    boolean validVal = !v.isEmpty() && !v.startsWith("--");
    if (!validSub && !validVal) return;
    if (s.equals(cachedWeatherSub) && v.equals(cachedWeatherVal)) return;
    android.content.SharedPreferences.Editor ed = getSharedPreferences("weather_cache", MODE_PRIVATE).edit();
    if (validSub) {
      cachedWeatherSub = s;
      ed.putString("sub", s);
    }
    if (validVal) {
      cachedWeatherVal = v;
      ed.putString("val", v);
    }
    ed.apply();
  }

  void restoreWeatherSnapshotIfNeeded() {
    if (!cachedWeatherSub.isEmpty() || !cachedWeatherVal.isEmpty()) return;
    android.content.SharedPreferences sp = getSharedPreferences("weather_cache", MODE_PRIVATE);
    String savedSub = sp.getString("sub", "");
    String savedVal = sp.getString("val", "");
    if ((savedSub == null || savedSub.isEmpty()) && (savedVal == null || savedVal.isEmpty())) return;
    cachedWeatherSub = savedSub != null ? savedSub : "";
    cachedWeatherVal = savedVal != null ? savedVal : "";
    restoringWeatherCache = true;
    try {
      if (wSub != null && !cachedWeatherSub.isEmpty()) {
        String curSub = wSub.getText() == null ? "" : wSub.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
        if (curSub.isEmpty() || curSub.contains("aranıyor") || curSub.contains("searching") || curSub.contains("hata") || curSub.contains("yok")) {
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
    if (winterIconView != null) {
      int badgeBg = 0xFFF59E0B;
      if (s.contains("kar") || s.contains("snow")) badgeBg = 0xFF38BDF8;
      else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına") || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) badgeBg = 0xFF0284C7;
      else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) badgeBg = 0xFF64748B;
      else if (s.contains("bulut") || s.contains("kapalı") || s.contains("cloud") || s.contains("overcast")) badgeBg = 0xFF475569;

      String emoji = "☀️";
      if (s.contains("kar") || s.contains("snow")) emoji = "❄️";
      else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına") || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) emoji = "🌧️";
      else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) emoji = "🌫️";
      else if (s.contains("bulut") || s.contains("kapalı") || s.contains("cloud") || s.contains("overcast")) emoji = "☁️";

      if (!emoji.contentEquals(winterIconView.getText())) {
        winterIconView.setBackground(circleBg(badgeBg));
        winterIconView.setText(emoji);
      }
    }
  }

  void syncWeatherFxFromLabel(CharSequence label) {
    String s = label == null ? "" : label.toString().toLowerCase(java.util.Locale.ROOT);
    syncWeatherIconKind(s);
    refreshIcingAlertStatus();
    if (roadView == null) return;
    int mode = RoadMotionView.FX_NONE;
    if (s.contains("kar") || s.contains("snow")) {
      mode = RoadMotionView.FX_SNOW;
    } else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına") || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) {
      mode = RoadMotionView.FX_RAIN;
    } else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) {
      mode = RoadMotionView.FX_FOG;
    }
    roadView.setWeatherMode(mode);
  }
"""
    m = re.search(r"void\s+showSpeed\s*\(\s*\)\s*\{", src)
    if m:
        src = src[:m.start()] + hook_helper + "\n  " + src[m.start():]

    lines = src.splitlines(keepends=True)
    out = []
    for line in lines:
        out.append(line)
        if "wSub.setText(" in line or "wSub.append(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            out.append(f"{indent}persistWeatherSnapshot();\n")
            out.append(f"{indent}syncWeatherFxFromLabel(wSub != null ? wSub.getText() : null);\n")
        elif "wVal.setText(" in line or "wVal.append(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            out.append(f"{indent}persistWeatherSnapshot();\n")
            out.append(f"{indent}refreshIcingAlertStatus();\n")
    return "".join(out)


def inject_trip_reset_hooks(src: str) -> str:
    if "confirmResetTripStats(" in src:
        return src

    reset_helper = """
  boolean restoringTripState = false;
  boolean tripRestoredOnce = false;
  boolean tabletLayoutInitialized = false;
  boolean layoutListenerAttached = false;
  String lastPanelModeSignature = "";
  long lastTripSaveMs = 0L;
  long lastMediaTuneMs = 0L;

  void saveTripStateToPrefs(boolean clearAll) {
    if (restoringTripState) return;
    long now = SystemClock.uptimeMillis();
    if (!clearAll && (now - lastTripSaveMs) < 5000L) return;
    lastTripSaveMs = now;
    android.content.SharedPreferences sp = getSharedPreferences("trip_persist", MODE_PRIVATE);
    android.content.SharedPreferences.Editor ed = sp.edit();
    if (clearAll) {
      ed.clear().apply();
      return;
    }
    for (String fname : new String[]{"tripDist", "tripMeters"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        double d = (f.getType() == double.class) ? f.getDouble(this)
            : (f.getType() == float.class) ? f.getFloat(this) : 0.0;
        if (d > 0.0) ed.putString("f_" + fname, String.valueOf(d));
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        float fl = (f.getType() == float.class) ? f.getFloat(this)
            : (f.getType() == double.class) ? (float) f.getDouble(this) : 0f;
        if (fl > 0f) ed.putString("f_" + fname, String.valueOf(fl));
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"driveMs", "movingMs"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        long lv = (f.getType() == long.class) ? f.getLong(this) : 0L;
        if (lv > 0L) ed.putLong("f_" + fname, lv);
      } catch (Exception ignored) {}
    }
    try {
      java.lang.reflect.Field fStart = Home.class.getDeclaredField("tripStartMs");
      fStart.setAccessible(true);
      if (fStart.getType() == long.class) {
        long st = fStart.getLong(this);
        if (st > 0L) ed.putLong("f_tripStartMs", st);
      }
    } catch (Exception ignored) {}
    ed.apply();
  }

  void restoreTripStateFromPrefs() {
    if (tripRestoredOnce) return;
    tripRestoredOnce = true;
    android.content.SharedPreferences sp = getSharedPreferences("trip_persist", MODE_PRIVATE);
    if (sp.getAll().isEmpty()) return;
    restoringTripState = true;
    try {
      for (String fname : new String[]{"tripDist", "tripMeters"}) {
        String raw = sp.getString("f_" + fname, null);
        if (raw != null) {
          try {
            double saved = Double.parseDouble(raw);
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(true);
            if (f.getType() == double.class && f.getDouble(this) < saved) f.setDouble(this, saved);
            else if (f.getType() == float.class && f.getFloat(this) < (float) saved) f.setFloat(this, (float) saved);
          } catch (Exception ignored) {}
        }
      }
      for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}) {
        String raw = sp.getString("f_" + fname, null);
        if (raw != null) {
          try {
            float saved = Float.parseFloat(raw);
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(true);
            if (f.getType() == float.class && f.getFloat(this) < saved) f.setFloat(this, saved);
            else if (f.getType() == double.class && f.getDouble(this) < (double) saved) f.setDouble(this, (double) saved);
          } catch (Exception ignored) {}
        }
      }
      for (String fname : new String[]{"driveMs", "movingMs"}) {
        long saved = sp.getLong("f_" + fname, 0L);
        if (saved > 0L) {
          try {
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(true);
            if (f.getType() == long.class && f.getLong(this) < saved) f.setLong(this, saved);
          } catch (Exception ignored) {}
        }
      }
      long savedStart = sp.getLong("f_tripStartMs", 0L);
      if (savedStart > 0L) {
        try {
          java.lang.reflect.Field fStart = Home.class.getDeclaredField("tripStartMs");
          fStart.setAccessible(true);
          if (fStart.getType() == long.class) fStart.setLong(this, savedStart);
        } catch (Exception ignored) {}
      }
    } finally {
      restoringTripState = false;
    }
  }

  void confirmResetTripStats() {
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(R.string.vehicle_data)
        .setMessage("Yolculuk, sürüş ve en yüksek hız verileri sıfırlansın mı?")
        .setPositiveButton(R.string.save, (dlg, which) -> {
          saveTripStateToPrefs(true);
          for (String fname : new String[]{"tripDist", "tripMeters"}) {
            try {
              java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
              f.setAccessible(true);
              if (f.getType() == double.class) f.setDouble(this, 0.0);
              else if (f.getType() == float.class) f.setFloat(this, 0f);
            } catch (Exception ignored) {}
          }
          for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}) {
            try {
              java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
              f.setAccessible(true);
              if (f.getType() == float.class) f.setFloat(this, 0f);
              else if (f.getType() == double.class) f.setDouble(this, 0.0);
            } catch (Exception ignored) {}
          }
          try {
            java.lang.reflect.Field fStart = Home.class.getDeclaredField("tripStartMs");
            fStart.setAccessible(true);
            if (fStart.getType() == long.class) fStart.setLong(this, System.currentTimeMillis());
          } catch (Exception ignored) {}
          for (String fname : new String[]{"driveMs", "movingMs"}) {
            try {
              java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
              f.setAccessible(true);
              if (f.getType() == long.class) f.setLong(this, 0L);
            } catch (Exception ignored) {}
          }
          for (String mname : new String[]{"showTrip", "showSpeed"}) {
            try {
              java.lang.reflect.Method m = Home.class.getDeclaredMethod(mname);
              m.setAccessible(true);
              m.invoke(this);
            } catch (Exception ignored) {}
          }
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();
  }

  View buildResetTripBtn() {
    TextView btn = new TextView(this);
    btn.setText("↺ Sıfırla");
    btn.setTextColor(0xFFFFFFFF);
    btn.setTextSize(12);
    btn.setTypeface(btn.getTypeface(), android.graphics.Typeface.BOLD);
    btn.setGravity(Gravity.CENTER);
    btn.setMinHeight(dp(36));
    btn.setPadding(dp(12), dp(6), dp(12), dp(6));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0x99334155);
    bg.setCornerRadius(dp(12));
    btn.setBackground(bg);
    press(btn);
    btn.setOnClickListener(v -> confirmResetTripStats());
    return btn;
  }

  void attachResetNextToEdit(android.view.ViewGroup rootGroup) {
    if (rootGroup == null) return;
    for (int i = 0; i < rootGroup.getChildCount(); i++) {
      View ch = rootGroup.getChildAt(i);
      if ("reset_trip_next_edit".equals(ch.getTag())) return;
      if (ch instanceof TextView) {
        CharSequence tx = ((TextView) ch).getText();
        if (tx != null && "Düzenle".contentEquals(tx)) {
          android.view.ViewGroup parent = (ch.getParent() instanceof android.view.ViewGroup)
              ? (android.view.ViewGroup) ch.getParent() : null;
          if (parent != null) {
            View b = buildResetTripBtn();
            b.setTag("reset_trip_next_edit");
            if (parent instanceof LinearLayout) {
              LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
              lp.rightMargin = dp(8);
              int idx = parent.indexOfChild(ch);
              parent.addView(b, Math.max(0, idx), lp);
              return;
            }
          }
        }
      }
      if (ch instanceof android.view.ViewGroup) {
        attachResetNextToEdit((android.view.ViewGroup) ch);
      }
    }
  }

  class MediaSwipeInterceptorHost extends FrameLayout {
    float localStartX = 0f;
    float localStartY = 0f;
    float localLastDx = 0f;
    boolean localIntercepted = false;

    MediaSwipeInterceptorHost(Context c) {
      super(c);
      setClickable(true);
    }

    @Override
    public boolean onInterceptTouchEvent(android.view.MotionEvent ev) {
      switch (ev.getActionMasked()) {
        case android.view.MotionEvent.ACTION_DOWN:
          localStartX = ev.getRawX();
          localStartY = ev.getRawY();
          localLastDx = 0f;
          localIntercepted = false;
          swipeStartX = ev.getRawX();
          swipeStartY = ev.getRawY();
          swipeLastDx = 0f;
          swipeDragging = false;
          return false;
        case android.view.MotionEvent.ACTION_MOVE: {
          float dx = ev.getRawX() - localStartX;
          float dy = ev.getRawY() - localStartY;
          localLastDx = dx;
          swipeLastDx = dx;
          if (Math.abs(dx) > dp(18) && Math.abs(dx) > Math.abs(dy) * 1.15f) {
            localIntercepted = true;
            swipeDragging = true;
            mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
            requestDisallowInterceptTouchEvent(true);
            applyPageVisualState(dx);
            return true;
          }
          return false;
        }
        case android.view.MotionEvent.ACTION_UP:
        case android.view.MotionEvent.ACTION_CANCEL:
          if (localIntercepted) {
            mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
            return true;
          }
          return false;
        default:
          return false;
      }
    }

    @Override
    public boolean onTouchEvent(android.view.MotionEvent ev) {
      float dx = ev.getRawX() - localStartX;
      localLastDx = dx;
      swipeLastDx = dx;
      switch (ev.getActionMasked()) {
        case android.view.MotionEvent.ACTION_DOWN:
          localStartX = ev.getRawX();
          localStartY = ev.getRawY();
          localIntercepted = true;
          swipeDragging = true;
          mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
          return true;
        case android.view.MotionEvent.ACTION_MOVE:
          localIntercepted = true;
          swipeDragging = true;
          mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
          applyPageVisualState(dx);
          return true;
        case android.view.MotionEvent.ACTION_UP:
        case android.view.MotionEvent.ACTION_CANCEL: {
          boolean wasInt = localIntercepted;
          float finalDx = localLastDx;
          localIntercepted = false;
          swipeDragging = false;
          localLastDx = 0f;
          swipeLastDx = 0f;
          if (wasInt) {
            mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
            if (Math.abs(finalDx) > dp(36)) {
              setRadioMode(finalDx < 0f, true);
            } else {
              applyPageVisualState(0f);
            }
            return true;
          }
          return false;
        }
        default:
          return wasSwipeActive();
      }
    }

    boolean wasSwipeActive() {
      return localIntercepted || swipeDragging;
    }
  }

  TextView musicModeHeaderTv;
  TextView musicAppPickerBtnTv;
  TextView musicAppBadgeTv;
  TextView radioPageTitleTv;
  TextView radioPageSubTv;
  TextView radioPageLaunchBtnTv;
  LinearLayout radioPagePanelView;
  ImageView musicCoverArtIv;
  View modeDotMusicView;
  View modeDotRadioView;
  View modeDotsRowView;
  ViewGroup activeMediaCardRoot;
  MediaSwipeInterceptorHost mediaSwipeHost;
  final java.util.List<View> musicOnlyViews = new java.util.ArrayList<>();
  boolean hasActiveTrackInfo = false;
  boolean radioModeActive = false;
  String lastBadgeKey = "";
  float swipeStartX = 0f;
  float swipeStartY = 0f;
  float swipeLastDx = 0f;
  boolean swipeDragging = false;
  long mediaSwipeSuppressClicksUntilMs = 0L;

  boolean isSwipeClickBlocked() {
    return swipeDragging || SystemClock.uptimeMillis() < mediaSwipeSuppressClicksUntilMs;
  }

  boolean isRadioMode() {
    return radioModeActive;
  }

  void updateModeDotsVisual() {
    if (modeDotMusicView != null) {
      android.view.ViewGroup.LayoutParams lp = modeDotMusicView.getLayoutParams();
      if (lp != null) {
        lp.width = dp(radioModeActive ? 6 : 14);
        lp.height = dp(6);
        modeDotMusicView.setLayoutParams(lp);
      }
      GradientDrawable d = new GradientDrawable();
      d.setColor(radioModeActive ? 0x55FFFFFF : 0xFFFFFFFF);
      d.setCornerRadius(dp(4));
      modeDotMusicView.setBackground(d);
    }
    if (modeDotRadioView != null) {
      android.view.ViewGroup.LayoutParams lp = modeDotRadioView.getLayoutParams();
      if (lp != null) {
        lp.width = dp(radioModeActive ? 14 : 6);
        lp.height = dp(6);
        modeDotRadioView.setLayoutParams(lp);
      }
      GradientDrawable d = new GradientDrawable();
      d.setColor(radioModeActive ? 0xFFFBBF24 : 0x55FFFFFF);
      d.setCornerRadius(dp(4));
      modeDotRadioView.setBackground(d);
    }
  }

  void applyPageVisualState(float dragDx) {
    float cardW = (mediaSwipeHost != null && mediaSwipeHost.getWidth() > 0)
        ? mediaSwipeHost.getWidth()
        : ((activeMediaCardRoot != null && activeMediaCardRoot.getWidth() > 0) ? activeMediaCardRoot.getWidth() : dp(240));
    float clampedDrag = Math.max(-cardW * 0.55f, Math.min(cardW * 0.55f, dragDx));

    for (View v : musicOnlyViews) {
      if (v != null && v != modeDotsRowView && v != musicAppPickerBtnTv && v != mediaSwipeHost) {
        if (radioModeActive && Math.abs(dragDx) < dp(6)) {
          v.setVisibility(View.GONE);
          v.setAlpha(0f);
          v.setTranslationX(-cardW);
        } else if (!radioModeActive && Math.abs(dragDx) < dp(6)) {
          v.setVisibility(View.VISIBLE);
          v.setAlpha(1f);
          v.setTranslationX(0f);
        } else {
          v.setVisibility(View.VISIBLE);
          float tx = radioModeActive ? (-cardW + clampedDrag) : clampedDrag;
          v.setTranslationX(tx);
          float ratio = Math.min(1f, Math.abs(tx) / Math.max(1f, cardW * 0.65f));
          v.setAlpha(1f - ratio * 0.85f);
        }
      }
    }

    if (radioPagePanelView != null) {
      if (radioModeActive && Math.abs(dragDx) < dp(6)) {
        radioPagePanelView.setVisibility(View.VISIBLE);
        radioPagePanelView.setAlpha(1f);
        radioPagePanelView.setTranslationX(0f);
      } else if (!radioModeActive && Math.abs(dragDx) < dp(6)) {
        radioPagePanelView.setVisibility(View.GONE);
        radioPagePanelView.setAlpha(0f);
        radioPagePanelView.setTranslationX(cardW);
      } else {
        radioPagePanelView.setVisibility(View.VISIBLE);
        float tx = radioModeActive ? clampedDrag : (cardW + clampedDrag);
        radioPagePanelView.setTranslationX(tx);
        float ratio = Math.min(1f, Math.abs(tx) / Math.max(1f, cardW * 0.65f));
        radioPagePanelView.setAlpha(1f - ratio * 0.85f);
      }
    }
  }

  void animatePageTransition(final boolean targetRadio) {
    radioModeActive = targetRadio;
    getSharedPreferences("home", MODE_PRIVATE).edit().putBoolean("media_radio_mode", targetRadio).apply();
    lastBadgeKey = "";
    updateModeDotsVisual();
    if (musicModeHeaderTv != null) {
      musicModeHeaderTv.setText(targetRadio ? "RADYO" : "MÜZİK");
    }
    refreshMusicAppBadge();
    applyPageVisualState(0f);
  }

  void setRadioMode(boolean isRadio, boolean showToast) {
    mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
    animatePageTransition(isRadio);
    if (showToast) {
      Toast.makeText(this, isRadio ? "Radyo sayfası" : "Müzik sayfası", Toast.LENGTH_SHORT).show();
    }
  }

  String activePkgKey() {
    return isRadioMode() ? "radio_app_pkg" : "music_app_pkg";
  }

  String activeActKey() {
    return isRadioMode() ? "radio_app_act" : "music_app_act";
  }

  String activeLabelKey() {
    return isRadioMode() ? "radio_app_label" : "music_app_label";
  }

  void syncMusicAppIntoNativeSlot(String pkg, String act, String label) {
    if (pkg == null || pkg.isEmpty()) return;
    for (String fname : new String[]{"musicPkg", "mediaPkg", "selectedMusicPkg", "playerPkg", "lastMusicPkg"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        if (f.getType() == String.class) f.set(this, pkg);
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"musicAct", "mediaAct", "selectedMusicAct", "playerAct"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        if (f.getType() == String.class && act != null) f.set(this, act);
      } catch (Exception ignored) {}
    }
  }

  void openSelectedOrPickMusicApp(boolean forcePicker) {
    if (isSwipeClickBlocked()) return;
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String pkg = sp.getString(activePkgKey(), null);
    String act = sp.getString(activeActKey(), null);
    if (!forcePicker && pkg != null && !pkg.isEmpty() && open(pkg, act)) {
      return;
    }
    openMusicAppPicker();
  }

  void refreshMusicAppBadge() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    radioModeActive = sp.getBoolean("media_radio_mode", false);
    updateModeDotsVisual();
    if (musicModeHeaderTv != null) {
      musicModeHeaderTv.setText(radioModeActive ? "RADYO" : "MÜZİK");
    }
    String mPkg = sp.getString("music_app_pkg", null);
    String mAct = sp.getString("music_app_act", null);
    String mLabel = sp.getString("music_app_label", null);
    String rPkg = sp.getString("radio_app_pkg", null);
    String rLabel = sp.getString("radio_app_label", null);

    String pkg = radioModeActive ? rPkg : mPkg;
    String label = radioModeActive ? rLabel : mLabel;
    String curKey = (radioModeActive ? "R:" : "M:") + (pkg == null ? "" : pkg) + "|" + (label == null ? "" : label);

    PackageManager pm = getPackageManager();
    String appName = label;
    Drawable ic = null;
    if (pkg != null && !pkg.isEmpty()) {
      try {
        android.content.pm.ApplicationInfo ai = pm.getApplicationInfo(pkg, 0);
        if (appName == null || appName.isEmpty()) appName = String.valueOf(pm.getApplicationLabel(ai));
        ic = pm.getApplicationIcon(ai);
      } catch (Exception ignored) {}
    }

    if (radioPageTitleTv != null) {
      radioPageTitleTv.setText(appName != null && !appName.isEmpty() ? appName : "Radyo seçilmedi");
    }
    if (radioPageSubTv != null) {
      radioPageSubTv.setText(appName != null && !appName.isEmpty()
          ? "Dokun: radyoyu aç • Sola/Sağa çek: Müzik"
          : "Sağ üstten veya buradan radyo uygulaması seç");
    }
    if (radioPageLaunchBtnTv != null) {
      radioPageLaunchBtnTv.setText(appName != null && !appName.isEmpty() ? ("▶ " + appName + " Aç") : "Radyo Seç");
    }

    if (curKey.equals(lastBadgeKey)) {
      return;
    }
    lastBadgeKey = curKey;

    if (mPkg != null && !mPkg.isEmpty()) {
      syncMusicAppIntoNativeSlot(mPkg, mAct, mLabel);
    }

    if (musicAppBadgeTv != null) {
      if (!radioModeActive) {
        musicAppBadgeTv.setText(appName != null && !appName.isEmpty() ? appName : "Müzik seçilmedi");
        musicAppBadgeTv.setTextColor(appName != null && !appName.isEmpty() ? 0xFF38BDF8 : 0xFF94A3B8);
        musicAppBadgeTv.setVisibility(View.VISIBLE);
      } else {
        musicAppBadgeTv.setVisibility(View.GONE);
      }
    }

    if (musicAppPickerBtnTv != null) {
      if (appName != null && !appName.isEmpty()) {
        String shortName = appName.length() > 10 ? appName.substring(0, 9) + "…" : appName;
        musicAppPickerBtnTv.setText(shortName + " ▾");
      } else {
        musicAppPickerBtnTv.setText("Seç ▾");
      }
    }

    if (!radioModeActive && musicCoverArtIv != null && ic != null && !hasActiveTrackInfo && musicCoverArtIv.getDrawable() == null) {
      musicCoverArtIv.clearColorFilter();
      musicCoverArtIv.setPadding(dp(14), dp(14), dp(14), dp(14));
      musicCoverArtIv.setScaleType(ImageView.ScaleType.FIT_CENTER);
      musicCoverArtIv.setImageDrawable(ic);
      musicCoverArtIv.setVisibility(View.VISIBLE);
      musicCoverArtIv.setAlpha(1f);
    }
  }

  void openMusicAppPicker() {
    if (isSwipeClickBlocked()) return;
    PackageManager pm = getPackageManager();
    Intent mainLauncher = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
    List<ResolveInfo> all = pm.queryIntentActivities(mainLauncher, 0);
    final List<ResolveInfo> filtered = new ArrayList<>();
    final java.util.Set<String> seenPkgs = new java.util.HashSet<>();
    String[] keywords = radioModeActive
        ? new String[]{"radio", "radyo", "fm", "tunein", "streema", "music", "müzik", "audio", "podcast"}
        : new String[]{
            "music", "müzik", "mp3", "player", "audio", "radio", "radyo",
            "spotify", "youtube", "newpipe", "soundcloud", "deezer", "tidal", "podcast", "vlc", "poweramp", "jetaudio"
        };
    for (ResolveInfo r : all) {
      String pkg = r.activityInfo.packageName;
      if (pkg.equals(getPackageName()) || seenPkgs.contains(pkg)) continue;
      String labelLow = String.valueOf(r.loadLabel(pm)).toLowerCase(java.util.Locale.ROOT);
      String pkgLow = pkg.toLowerCase(java.util.Locale.ROOT);
      boolean isMatch = false;
      for (String kw : keywords) {
        if (labelLow.contains(kw) || pkgLow.contains(kw)) {
          isMatch = true;
          break;
        }
      }
      if (isMatch) {
        seenPkgs.add(pkg);
        filtered.add(r);
      }
    }
    if (filtered.isEmpty()) {
      for (ResolveInfo r : all) {
        String pkg = r.activityInfo.packageName;
        if (!pkg.equals(getPackageName()) && !pkg.toLowerCase(java.util.Locale.ROOT).contains("chrome") && seenPkgs.add(pkg)) {
          filtered.add(r);
        }
      }
    }
    Collections.sort(filtered, (a, b) ->
        String.valueOf(a.loadLabel(pm)).compareToIgnoreCase(String.valueOf(b.loadLabel(pm))));

    String[] labels = new String[filtered.size()];
    for (int i = 0; i < filtered.size(); i++) {
      labels[i] = String.valueOf(filtered.get(i).loadLabel(pm));
    }

    String dialogTitle = radioModeActive ? "Radyo uygulaması seç" : "Müzik uygulaması seç";
    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(dialogTitle)
        .setItems(labels, (d, which) -> {
          ResolveInfo chosen = filtered.get(which);
          String chosenLabel = String.valueOf(chosen.loadLabel(pm));
          lastBadgeKey = "";
          getSharedPreferences("home", MODE_PRIVATE).edit()
              .putString(activePkgKey(), chosen.activityInfo.packageName)
              .putString(activeActKey(), chosen.activityInfo.name)
              .putString(activeLabelKey(), chosenLabel)
              .apply();
          if (musicCoverArtIv != null) {
            musicCoverArtIv.setImageDrawable(null);
          }
          refreshMusicAppBadge();
          open(chosen.activityInfo.packageName, chosen.activityInfo.name);
        })
        .setNeutralButton("Tüm Uygulamalar", (d, which) -> {
          Intent pickAll = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
          start(Intent.createChooser(pickAll, dialogTitle));
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    dlg.setOnDismissListener(x -> {
      immersive();
      tabletLayoutInitialized = false;
      applyTabletLayoutPolish();
    });
    dlg.show();
  }

  boolean isTransportControlText(String s) {
    return s.equals("⏮") || s.equals("⏪") || s.equals("◀◀") || s.equals("◀") || s.equals("|<")
        || s.equals("▶") || s.equals("⏸") || s.equals("❚❚") || s.equals("||")
        || s.equals("⏭") || s.equals("⏩") || s.equals("▶▶") || s.equals(">|");
  }

  boolean isInsideSideDock(View v) {
    View cur = v;
    while (cur != null) {
      if (cur == quick || cur == winterCardView) return true;
      android.view.ViewParent vp = cur.getParent();
      if (!(vp instanceof View)) break;
      View pv = (View) vp;
      if (pv.getWidth() > 0 && cur.getWidth() > 0 && cur.getWidth() < pv.getWidth() * 0.22f && cur.getLeft() < pv.getWidth() * 0.20f) {
        return true;
      }
      cur = pv;
    }
    return false;
  }

  boolean isInsideMusicCardArea(View v) {
    if (v == null || isInsideSideDock(v)) return false;
    View cur = v;
    while (cur != null) {
      if (cur == musicAppBadgeTv || cur == musicCoverArtIv || cur == musicModeHeaderTv
          || cur == musicAppPickerBtnTv || cur == modeDotMusicView || cur == modeDotRadioView
          || cur == modeDotsRowView || cur == radioPagePanelView || cur == mediaSwipeHost) return true;
      if (cur instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) cur;
        for (int i = 0; i < vg.getChildCount(); i++) {
          View c = vg.getChildAt(i);
          if (c instanceof TextView) {
            CharSequence cs = ((TextView) c).getText();
            String s = cs == null ? "" : cs.toString().trim().toUpperCase(java.util.Locale.ROOT);
            if (s.startsWith("MÜZİK") || s.startsWith("RADYO") || isTransportControlText(((TextView) c).getText() == null ? "" : ((TextView) c).getText().toString().trim())
                || ((TextView) c).getText().toString().contains("Çalan parça")
                || ((TextView) c).getText().toString().contains("Bildirim erişimi")
                || ((TextView) c).getText().toString().contains("Oynatıcıyı açmak")) {
              return true;
            }
          }
        }
      }
      android.view.ViewParent vp = cur.getParent();
      cur = (vp instanceof View) ? (View) vp : null;
    }
    return false;
  }

  void wrapChildWithSwipeGuard(ViewGroup parent, View targetChild) {
    if (parent == null || targetChild == null || targetChild == mediaSwipeHost
        || targetChild == modeDotsRowView || targetChild == musicAppPickerBtnTv || targetChild == radioPagePanelView) {
      return;
    }
    if ("guarded_child".equals(targetChild.getTag())) return;
    targetChild.setTag("guarded_child");
    if (!musicOnlyViews.contains(targetChild)) {
      musicOnlyViews.add(targetChild);
    }
    if (targetChild instanceof ViewGroup) {
      ViewGroup cg = (ViewGroup) targetChild;
      for (int i = 0; i < cg.getChildCount(); i++) {
        View grand = cg.getChildAt(i);
        if (grand instanceof TextView || grand instanceof ImageView || grand instanceof android.widget.ImageButton) {
          final View.OnClickListener origClick = grand.hasOnClickListeners() ? null : null;
          grand.setOnTouchListener((v, ev) -> {
            if (ev.getActionMasked() == android.view.MotionEvent.ACTION_DOWN) {
              swipeStartX = ev.getRawX();
              swipeStartY = ev.getRawY();
              swipeLastDx = 0f;
              swipeDragging = false;
            } else if (ev.getActionMasked() == android.view.MotionEvent.ACTION_MOVE) {
              float dx = ev.getRawX() - swipeStartX;
              float dy = ev.getRawY() - swipeStartY;
              swipeLastDx = dx;
              if (Math.abs(dx) > dp(16) && Math.abs(dx) > Math.abs(dy) * 1.15f) {
                swipeDragging = true;
                mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
                applyPageVisualState(dx);
                return true;
              }
            } else if (ev.getActionMasked() == android.view.MotionEvent.ACTION_UP || ev.getActionMasked() == android.view.MotionEvent.ACTION_CANCEL) {
              if (swipeDragging) {
                float finalDx = swipeLastDx;
                swipeDragging = false;
                swipeLastDx = 0f;
                mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1200L;
                if (Math.abs(finalDx) > dp(36)) {
                  setRadioMode(finalDx < 0f, true);
                } else {
                  applyPageVisualState(0f);
                }
                return true;
              }
            }
            return false;
          });
        }
      }
    }
  }

  void attachSwipeAndPickerToCardContainer(View container) {
    if (container == null || isInsideSideDock(container)) return;
    if (container instanceof ViewGroup) {
      ViewGroup vg = (ViewGroup) container;
      for (int i = 0; i < vg.getChildCount(); i++) {
        View child = vg.getChildAt(i);
        wrapChildWithSwipeGuard(vg, child);
      }
      applyPageVisualState(0f);
    }
  }

  boolean bindMusicPickerIfCandidate(View v) {
    if (v == null || isInsideSideDock(v) || !isInsideMusicCardArea(v)) return false;
    if (v == musicAppPickerBtnTv) {
      v.setOnClickListener(view -> { if (!isSwipeClickBlocked()) openMusicAppPicker(); });
      v.setOnLongClickListener(view -> { if (!isSwipeClickBlocked()) openMusicAppPicker(); return true; });
      return true;
    }
    if (v == modeDotMusicView) {
      v.setOnClickListener(view -> { if (!isSwipeClickBlocked()) setRadioMode(false, true); });
      return true;
    }
    if (v == modeDotRadioView) {
      v.setOnClickListener(view -> { if (!isSwipeClickBlocked()) setRadioMode(true, true); });
      return true;
    }
    if (v == musicModeHeaderTv) {
      v.setOnClickListener(view -> { if (!isSwipeClickBlocked()) setRadioMode(!isRadioMode(), true); });
      v.setOnLongClickListener(view -> { if (!isSwipeClickBlocked()) openMusicAppPicker(); return true; });
      return true;
    }
    if (v instanceof android.widget.SeekBar) return false;
    v.setOnClickListener(view -> {
      if (isSwipeClickBlocked()) return;
      if (v instanceof TextView) {
        CharSequence cs = ((TextView) v).getText();
        String s = cs == null ? "" : cs.toString().trim();
        if (isTransportControlText(s)) {
          openSelectedOrPickMusicApp(false);
          return;
        }
      }
      openSelectedOrPickMusicApp(false);
    });
    v.setOnLongClickListener(view -> { if (!isSwipeClickBlocked()) openMusicAppPicker(); return true; });
    return true;
  }

  String computePanelModeSignature() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    StringBuilder sb = new StringBuilder();
    java.util.Map<String, ?> all = sp.getAll();
    if (all != null) {
      java.util.TreeMap<String, Object> sorted = new java.util.TreeMap<>(all);
      for (java.util.Map.Entry<String, Object> e : sorted.entrySet()) {
        sb.append(e.getKey()).append("=").append(String.valueOf(e.getValue())).append(";");
      }
    }
    if (quick != null) {
      sb.append("qw=").append(quick.getWidth()).append(";qh=").append(quick.getHeight());
      if (quick.getParent() instanceof View) {
        View p = (View) quick.getParent();
        sb.append(";pw=").append(p.getWidth()).append(";ph=").append(p.getHeight());
      }
    }
    return sb.toString();
  }

  void enforceCompactQuickAndExpandedMedia() {
    int quickH = dp(66);
    if (quick != null) {
      quick.setMinimumHeight(quickH);
      android.view.ViewGroup.LayoutParams qlp = quick.getLayoutParams();
      if (qlp instanceof LinearLayout.LayoutParams) {
        LinearLayout.LayoutParams lq = (LinearLayout.LayoutParams) qlp;
        if (lq.height != quickH || lq.weight != 0f) {
          lq.height = quickH;
          lq.weight = 0f;
          quick.setLayoutParams(lq);
        }
      } else if (qlp != null && qlp.height != quickH) {
        qlp.height = quickH;
        quick.setLayoutParams(qlp);
      }
      quick.setPadding(dp(8), dp(1), dp(8), dp(1));
      for (int i = 0; i < quick.getChildCount(); i++) {
        View tile = quick.getChildAt(i);
        tile.setPadding(dp(4), dp(0), dp(4), dp(0));
        if (tile instanceof android.view.ViewGroup) {
          android.view.ViewGroup tg = (android.view.ViewGroup) tile;
          for (int j = 0; j < tg.getChildCount(); j++) {
            View sub = tg.getChildAt(j);
            if (sub instanceof ImageView) {
              ImageView ivSub = (ImageView) sub;
              android.view.ViewGroup.LayoutParams ilp = ivSub.getLayoutParams();
              if (ilp != null && (ilp.width != dp(38) || ilp.height != dp(38))) {
                ilp.width = dp(38);
                ilp.height = dp(38);
                ivSub.setLayoutParams(ilp);
              }
              ivSub.setScaleType(ImageView.ScaleType.FIT_CENTER);
              ivSub.setAdjustViewBounds(true);
              if (ivSub != quickPlusIv) {
                ivSub.setPadding(dp(4), dp(4), dp(4), dp(4));
              }
            } else if (sub instanceof TextView) {
              TextView tv = (TextView) sub;
              tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 10f);
              tv.setSingleLine(true);
              tv.setPadding(0, 0, 0, 0);
            }
          }
        }
      }
    }
    if (quick != null && quick.getParent() instanceof LinearLayout) {
      LinearLayout rightCol = (LinearLayout) quick.getParent();
      for (int i = 0; i < rightCol.getChildCount(); i++) {
        View child = rightCol.getChildAt(i);
        if (child != quick && child != winterCardView) {
          android.view.ViewGroup.LayoutParams clp = child.getLayoutParams();
          if (clp instanceof LinearLayout.LayoutParams) {
            LinearLayout.LayoutParams lc = (LinearLayout.LayoutParams) clp;
            if (lc.height != 0 || lc.weight != 1f) {
              lc.height = 0;
              lc.weight = 1f;
              child.setLayoutParams(lc);
            }
          }
        }
      }
    }
  }

  ViewGroup findMediaCardRoot(View fromView) {
    View cur = fromView;
    ViewGroup best = null;
    while (cur != null && cur != quick && cur != winterCardView) {
      if (cur instanceof ViewGroup && cur.getParent() instanceof ViewGroup) {
        ViewGroup vg = (ViewGroup) cur;
        ViewGroup pv = (ViewGroup) cur.getParent();
        if (pv == quick || (pv.getParent() instanceof ViewGroup && vg.getWidth() > dp(160) && vg.getHeight() > dp(160))) {
          best = vg;
          break;
        }
      }
      android.view.ViewParent vp = cur.getParent();
      cur = (vp instanceof View) ? (View) vp : null;
    }
    if (best == null && fromView != null && fromView.getParent() instanceof ViewGroup) {
      best = (ViewGroup) fromView.getParent();
    }
    return best;
  }

  void ensureRadioPageView() {
    if (radioPagePanelView != null) return;
    LinearLayout panel = new LinearLayout(this);
    panel.setOrientation(LinearLayout.VERTICAL);
    panel.setGravity(Gravity.CENTER);
    panel.setPadding(dp(18), dp(34), dp(18), dp(18));
    panel.setVisibility(View.GONE);

    TextView badge = new TextView(this);
    badge.setText("SAYFA 2 • RADYO");
    badge.setTextColor(0xFFFBBF24);
    badge.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 11f);
    badge.setTypeface(badge.getTypeface(), android.graphics.Typeface.BOLD);
    badge.setGravity(Gravity.CENTER);
    panel.addView(badge, new LinearLayout.LayoutParams(-2, -2));

    radioPageTitleTv = new TextView(this);
    radioPageTitleTv.setText("Radyo seçilmedi");
    radioPageTitleTv.setTextColor(0xFFFFFFFF);
    radioPageTitleTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 20f);
    radioPageTitleTv.setTypeface(radioPageTitleTv.getTypeface(), android.graphics.Typeface.BOLD);
    radioPageTitleTv.setGravity(Gravity.CENTER);
    radioPageTitleTv.setSingleLine(true);
    LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-1, -2);
    tlp.topMargin = dp(12);
    panel.addView(radioPageTitleTv, tlp);

    radioPageSubTv = new TextView(this);
    radioPageSubTv.setText("Dokun: radyoyu aç • Sola/Sağa çek: Müzik");
    radioPageSubTv.setTextColor(0xFFCBD5E1);
    radioPageSubTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 12f);
    radioPageSubTv.setGravity(Gravity.CENTER);
    LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(-1, -2);
    slp.topMargin = dp(6);
    panel.addView(radioPageSubTv, slp);

    radioPageLaunchBtnTv = new TextView(this);
    radioPageLaunchBtnTv.setText("Radyo Seç");
    radioPageLaunchBtnTv.setTextColor(0xFFFFFFFF);
    radioPageLaunchBtnTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 13f);
    radioPageLaunchBtnTv.setTypeface(radioPageLaunchBtnTv.getTypeface(), android.graphics.Typeface.BOLD);
    radioPageLaunchBtnTv.setGravity(Gravity.CENTER);
    radioPageLaunchBtnTv.setPadding(dp(18), dp(10), dp(18), dp(10));
    GradientDrawable bbg = new GradientDrawable();
    bbg.setColor(0xCC92400E);
    bbg.setCornerRadius(dp(14));
    bbg.setStroke(dp(1), 0xFFFBBF24);
    radioPageLaunchBtnTv.setBackground(bbg);
    press(radioPageLaunchBtnTv);
    radioPageLaunchBtnTv.setOnClickListener(v -> {
      if (isSwipeClickBlocked()) return;
      android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
      String rPkg = sp.getString("radio_app_pkg", null);
      String rAct = sp.getString("radio_app_act", null);
      if (rPkg != null && !rPkg.isEmpty() && open(rPkg, rAct)) return;
      openMusicAppPicker();
    });
    radioPageLaunchBtnTv.setOnLongClickListener(v -> {
      if (!isSwipeClickBlocked()) openMusicAppPicker();
      return true;
    });
    LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(-2, -2);
    blp.topMargin = dp(16);
    panel.addView(radioPageLaunchBtnTv, blp);

    panel.setOnClickListener(v -> {
      if (isSwipeClickBlocked()) return;
      android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
      String rPkg = sp.getString("radio_app_pkg", null);
      String rAct = sp.getString("radio_app_act", null);
      if (rPkg != null && !rPkg.isEmpty() && open(rPkg, rAct)) return;
      openMusicAppPicker();
    });

    radioPagePanelView = panel;
  }

  void ensureMediaCardTopControls(View anyMediaChild) {
    ensureRadioPageView();
    if (modeDotMusicView == null || modeDotRadioView == null) {
      LinearLayout dotsRow = new LinearLayout(this);
      dotsRow.setOrientation(LinearLayout.HORIZONTAL);
      dotsRow.setGravity(Gravity.CENTER);
      dotsRow.setPadding(dp(8), dp(3), dp(8), dp(3));

      modeDotMusicView = new View(this);
      LinearLayout.LayoutParams d1 = new LinearLayout.LayoutParams(dp(14), dp(6));
      d1.rightMargin = dp(5);
      dotsRow.addView(modeDotMusicView, d1);

      modeDotRadioView = new View(this);
      LinearLayout.LayoutParams d2 = new LinearLayout.LayoutParams(dp(6), dp(6));
      dotsRow.addView(modeDotRadioView, d2);

      modeDotsRowView = dotsRow;
      updateModeDotsVisual();
      bindMusicPickerIfCandidate(modeDotMusicView);
      bindMusicPickerIfCandidate(modeDotRadioView);
    }

    if (musicAppPickerBtnTv == null) {
      musicAppPickerBtnTv = new TextView(this);
      musicAppPickerBtnTv.setText("Seç ▾");
      musicAppPickerBtnTv.setTextColor(0xFFFFFFFF);
      musicAppPickerBtnTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 11f);
      musicAppPickerBtnTv.setTypeface(musicAppPickerBtnTv.getTypeface(), android.graphics.Typeface.BOLD);
      musicAppPickerBtnTv.setGravity(Gravity.CENTER);
      musicAppPickerBtnTv.setSingleLine(true);
      musicAppPickerBtnTv.setPadding(dp(10), dp(4), dp(10), dp(4));
      GradientDrawable pbg = new GradientDrawable();
      pbg.setColor(0xCC1E293B);
      pbg.setCornerRadius(dp(10));
      pbg.setStroke(dp(1), 0x8838BDF8);
      musicAppPickerBtnTv.setBackground(pbg);
      press(musicAppPickerBtnTv);
      bindMusicPickerIfCandidate(musicAppPickerBtnTv);
    }

    ViewGroup cardRoot = findMediaCardRoot(anyMediaChild);
    if (cardRoot != null) {
      activeMediaCardRoot = cardRoot;
      attachSwipeAndPickerToCardContainer(cardRoot);
      if (cardRoot instanceof FrameLayout) {
        if (modeDotsRowView.getParent() != cardRoot) {
          if (modeDotsRowView.getParent() instanceof ViewGroup) {
            ((ViewGroup) modeDotsRowView.getParent()).removeView(modeDotsRowView);
          }
          FrameLayout.LayoutParams dotLp = new FrameLayout.LayoutParams(-2, -2);
          dotLp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL;
          dotLp.topMargin = dp(8);
          cardRoot.addView(modeDotsRowView, dotLp);
        }
        if (musicAppPickerBtnTv.getParent() != cardRoot) {
          if (musicAppPickerBtnTv.getParent() instanceof ViewGroup) {
            ((ViewGroup) musicAppPickerBtnTv.getParent()).removeView(musicAppPickerBtnTv);
          }
          FrameLayout.LayoutParams btnLp = new FrameLayout.LayoutParams(-2, -2);
          btnLp.gravity = Gravity.TOP | Gravity.END;
          btnLp.topMargin = dp(8);
          btnLp.rightMargin = dp(10);
          cardRoot.addView(musicAppPickerBtnTv, btnLp);
        }
        if (radioPagePanelView.getParent() != cardRoot) {
          if (radioPagePanelView.getParent() instanceof ViewGroup) {
            ((ViewGroup) radioPagePanelView.getParent()).removeView(radioPagePanelView);
          }
          FrameLayout.LayoutParams rLp = new FrameLayout.LayoutParams(-1, -1);
          rLp.topMargin = dp(24);
          cardRoot.addView(radioPagePanelView, rLp);
        }
      } else if (cardRoot instanceof LinearLayout) {
        LinearLayout llCard = (LinearLayout) cardRoot;
        if (modeDotsRowView.getParent() != llCard) {
          if (modeDotsRowView.getParent() instanceof ViewGroup) {
            ((ViewGroup) modeDotsRowView.getParent()).removeView(modeDotsRowView);
          }
          LinearLayout.LayoutParams dotLp = new LinearLayout.LayoutParams(-2, -2);
          dotLp.gravity = Gravity.CENTER_HORIZONTAL;
          dotLp.topMargin = dp(6);
          llCard.addView(modeDotsRowView, 0, dotLp);
        }
        if (musicAppPickerBtnTv.getParent() != llCard) {
          if (musicAppPickerBtnTv.getParent() instanceof ViewGroup) {
            ((ViewGroup) musicAppPickerBtnTv.getParent()).removeView(musicAppPickerBtnTv);
          }
          LinearLayout.LayoutParams btnLp = new LinearLayout.LayoutParams(-2, -2);
          btnLp.gravity = Gravity.END;
          btnLp.topMargin = dp(6);
          btnLp.rightMargin = dp(10);
          llCard.addView(musicAppPickerBtnTv, Math.min(1, llCard.getChildCount()), btnLp);
        }
        if (radioPagePanelView.getParent() != llCard) {
          if (radioPagePanelView.getParent() instanceof ViewGroup) {
            ((ViewGroup) radioPagePanelView.getParent()).removeView(radioPagePanelView);
          }
          llCard.addView(radioPagePanelView, new LinearLayout.LayoutParams(-1, 0, 1f));
        }
      }
      applyPageVisualState(0f);
    }
  }

  void tuneTabletMediaControls(android.view.ViewGroup rootGroup) {
    if (rootGroup == null) return;
    if (rootGroup == quick || isInsideSideDock(rootGroup)) {
      return;
    }
    hasActiveTrackInfo = false;
    for (int i = 0; i < rootGroup.getChildCount(); i++) {
      View ch = rootGroup.getChildAt(i);
      if (isInsideSideDock(ch) || ch == radioPagePanelView) continue;
      if (ch instanceof TextView && ch != musicAppBadgeTv && ch != musicModeHeaderTv && ch != musicAppPickerBtnTv) {
        CharSequence cs = ((TextView) ch).getText();
        String s = cs == null ? "" : cs.toString().trim();
        if (!s.isEmpty() && !s.equalsIgnoreCase("MÜZİK") && !s.equalsIgnoreCase("RADYO")
            && !s.contains("Çalan parça") && !s.contains("Bildirim erişimi")
            && !s.contains("Oynatıcıyı açmak") && !isTransportControlText(s)
            && isInsideMusicCardArea(ch)) {
          hasActiveTrackInfo = true;
        }
      }
      if (ch instanceof android.view.ViewGroup) {
        tuneTabletMediaControls((android.view.ViewGroup) ch);
      }
    }

    for (int i = 0; i < rootGroup.getChildCount(); i++) {
      View ch = rootGroup.getChildAt(i);
      if (isInsideSideDock(ch) || ch == radioPagePanelView) continue;
      if (ch instanceof android.view.ViewGroup) {
        android.view.ViewGroup.LayoutParams glp = ch.getLayoutParams();
        if (glp instanceof LinearLayout.LayoutParams && ch != quick && ch != winterCardView && isInsideMusicCardArea(ch)) {
          LinearLayout.LayoutParams llp = (LinearLayout.LayoutParams) glp;
          if ((llp.height == 0 || llp.weight > 0f) && llp.weight != 1f) {
            llp.weight = 1f;
            ch.setLayoutParams(llp);
          }
        }
      }
      if (ch instanceof TextView && ch != musicAppBadgeTv && ch != musicModeHeaderTv && ch != musicAppPickerBtnTv && isInsideMusicCardArea(ch)) {
        TextView tv = (TextView) ch;
        CharSequence cs = tv.getText();
        String s = cs == null ? "" : cs.toString().trim();
        String up = s.toUpperCase(java.util.Locale.ROOT);
        if (isTransportControlText(s)) {
          tv.setTextColor(0xFFFFFFFF);
          tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 16f);
          tv.setMinWidth(dp(36));
          tv.setMinHeight(dp(34));
          tv.setPadding(dp(4), dp(2), dp(4), dp(2));
          tv.setGravity(Gravity.CENTER);
          tv.setVisibility(View.VISIBLE);
          tv.setAlpha(1f);
          tv.setOnLongClickListener(view -> { if (!isSwipeClickBlocked()) openMusicAppPicker(); return true; });
        } else if (up.startsWith("MÜZİK") || up.startsWith("RADYO")) {
          ensureMediaCardTopControls(tv);
          if (tv.getParent() instanceof ViewGroup) {
            ViewGroup p = (ViewGroup) tv.getParent();
            attachSwipeAndPickerToCardContainer(p);
            if (musicModeHeaderTv == null) {
              musicModeHeaderTv = tv;
              musicModeHeaderTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 12f);
              musicModeHeaderTv.setTypeface(musicModeHeaderTv.getTypeface(), android.graphics.Typeface.BOLD);
              musicModeHeaderTv.setTextColor(0xFFE2E8F0);
            }
            if (musicAppBadgeTv == null) {
              int idx = p.indexOfChild(tv);
              musicAppBadgeTv = new TextView(this);
              musicAppBadgeTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 11.5f);
              musicAppBadgeTv.setTypeface(musicAppBadgeTv.getTypeface(), android.graphics.Typeface.BOLD);
              musicAppBadgeTv.setGravity(Gravity.CENTER);
              musicAppBadgeTv.setSingleLine(true);
              musicAppBadgeTv.setVisibility(View.VISIBLE);
              p.addView(musicAppBadgeTv, Math.min(p.getChildCount(), idx + 1), new LinearLayout.LayoutParams(-2, -2));
            }
          }
          bindMusicPickerIfCandidate(musicModeHeaderTv);
          bindMusicPickerIfCandidate(musicAppPickerBtnTv);
          bindMusicPickerIfCandidate(musicAppBadgeTv);
        } else if (s.contains("Çalan parça") || s.contains("Bildirim erişimi") || s.contains("Oynatıcıyı açmak")) {
          ensureMediaCardTopControls(tv);
          bindMusicPickerIfCandidate(tv);
        }
      } else if (ch instanceof ImageView && isInsideMusicCardArea(ch)) {
        ImageView iv = (ImageView) ch;
        android.view.ViewGroup.LayoutParams lp = iv.getLayoutParams();
        if (lp != null && lp.width >= dp(64) && lp.height >= dp(64)) {
          musicCoverArtIv = iv;
          ensureMediaCardTopControls(iv);
          if (!radioModeActive && hasActiveTrackInfo && iv.getDrawable() != null) {
            iv.clearColorFilter();
            iv.setPadding(0, 0, 0, 0);
            iv.setScaleType(ImageView.ScaleType.CENTER_CROP);
          }
        }
        bindMusicPickerIfCandidate(iv);
      }
      if (ch instanceof android.view.ViewGroup) {
        tuneTabletMediaControls((android.view.ViewGroup) ch);
      }
    }
    refreshMusicAppBadge();
    applyPageVisualState(0f);
  }

  void tuneTabletTripTypography(android.view.ViewGroup rootGroup) {
    if (rootGroup == null) return;
    for (int i = 0; i < rootGroup.getChildCount(); i++) {
      View ch = rootGroup.getChildAt(i);
      if (ch instanceof TextView) {
        TextView tv = (TextView) ch;
        CharSequence cs = tv.getText();
        String s = cs == null ? "" : cs.toString();
        float curPx = tv.getTextSize();
        float density = getResources().getDisplayMetrics().density;
        float spApprox = density > 0 ? (curPx / density) : curPx;
        if (s.contains("km/h") || s.contains("km") || s.contains("min") || s.contains("mph")) {
          if (spApprox > 17f) {
            tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 16f);
          }
        } else if ("YOLCULUK".equals(s) || "SÜRÜŞ".equals(s) || "EN YÜKSEK HIZ".equals(s) || "TOPLAM".equals(s)) {
          tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 10f);
        }
      }
      if (ch instanceof android.view.ViewGroup) {
        tuneTabletTripTypography((android.view.ViewGroup) ch);
      }
    }
  }

  void ensureGlobalLayoutGuard() {
    if (layoutListenerAttached) return;
    View content = findViewById(android.R.id.content);
    if (content != null && content.getViewTreeObserver() != null) {
      layoutListenerAttached = true;
      content.getViewTreeObserver().addOnGlobalLayoutListener(() -> {
        if (quick != null && quick.getHeight() > dp(70)) {
          enforceCompactQuickAndExpandedMedia();
        }
      });
    }
  }

  void applyTabletLayoutPolish() {
    ensureGlobalLayoutGuard();
    restoreTripStateFromPrefs();
    restoreWeatherSnapshotIfNeeded();
    refreshIcingAlertStatus();
    saveTripStateToPrefs(false);

    String curSig = computePanelModeSignature();
    boolean panelChanged = !curSig.equals(lastPanelModeSignature);

    if (!tabletLayoutInitialized || panelChanged) {
      tabletLayoutInitialized = true;
      lastPanelModeSignature = curSig;
      enforceCompactQuickAndExpandedMedia();
      View content = findViewById(android.R.id.content);
      if (content instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) content;
        attachResetNextToEdit(vg);
        tuneTabletTripTypography(vg);
        tuneTabletMediaControls(vg);
      }
      lastMediaTuneMs = SystemClock.uptimeMillis();
      return;
    }

    if (quick != null && (quick.getHeight() > dp(70) || quick.getHeight() < dp(60))) {
      enforceCompactQuickAndExpandedMedia();
    }

    long now = SystemClock.uptimeMillis();
    if (now - lastMediaTuneMs >= 1500L) {
      lastMediaTuneMs = now;
      refreshMusicAppBadge();
    }
  }
"""
    m = re.search(r"void\s+showSpeed\s*\(\s*\)\s*\{", src)
    if m:
        src = src[:m.start()] + reset_helper + "\n  " + src[m.start():]

    if "applyTabletLayoutPolish();" not in src:
        lines = src.splitlines(keepends=True)
        out = []
        for line in lines:
            out.append(line)
            if "updateCarMotion(lastMps);" in line:
                indent = re.match(r"^[ \t]*", line).group(0)
                out.append(f"{indent}applyTabletLayoutPolish();\n")
        src = "".join(out)

    if "protected void onResume()" in src and "enforceCompactQuickAndExpandedMedia();" not in src.split("protected void onResume()")[1].split("}")[0]:
        src = src.replace(
            "protected void onResume() {",
            "protected void onResume() {\n    tabletLayoutInitialized = false;\n    lastBadgeKey = \"\";\n    applyTabletLayoutPolish();",
            1,
        )

    return src


def inject_hybrid_nav(src: str) -> str:
    if "void openWhereToDialog()" not in src:
        nav_block = """
  static class NavStep {
    final GeoPoint loc;
    final String instruction;
    final double distM;
    boolean announcedNear = false;
    NavStep(GeoPoint loc, String instruction, double distM) {
      this.loc = loc;
      this.instruction = instruction;
      this.distM = distM;
    }
  }

  static class PlaceCandidate {
    final String title;
    final String subtitle;
    final GeoPoint pt;
    final double score;
    PlaceCandidate(String title, String subtitle, GeoPoint pt, double score) {
      this.title = title;
      this.subtitle = subtitle;
      this.pt = pt;
      this.score = score;
    }
  }

  org.osmdroid.views.overlay.Polyline navRouteLine;
  GeoPoint navTargetPt;
  String navTargetLabel = "";
  final java.util.List<NavStep> navSteps = new java.util.ArrayList<>();
  int navStepIdx = 0;
  long lastNavVoiceMs = 0L;
  String lastNavSpoken = "";
  android.speech.tts.TextToSpeech navTts;
  boolean navTtsReady = false;
  TextView navBannerTv;
  EditText activeNavInput;

  GeoPoint getSavedHomePoint() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    if (!sp.getBoolean("home_saved", false)) return null;
    try {
      double lat = Double.parseDouble(sp.getString("home_lat", "0"));
      double lon = Double.parseDouble(sp.getString("home_lon", "0"));
      if (Math.abs(lat) < 0.0001 && Math.abs(lon) < 0.0001) return null;
      return new GeoPoint(lat, lon);
    } catch (Exception ignored) {
      return null;
    }
  }

  String getSavedHomeLabel() {
    String lbl = getSharedPreferences("home", MODE_PRIVATE).getString("home_label", "Evim");
    return (lbl == null || lbl.trim().isEmpty()) ? "Evim" : lbl.trim();
  }

  String resolveCurrentStreetOrDefault() {
    for (String fname : new String[]{"curStreet", "currentStreet", "lastStreet", "streetName"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        Object val = f.get(this);
        if (val != null && !val.toString().trim().isEmpty()) {
          return val.toString().trim();
        }
      } catch (Exception ignored) {}
    }
    return "Evim";
  }

  void saveHomeLocation(GeoPoint pt, String label) {
    if (pt == null) return;
    String clean = (label == null || label.trim().isEmpty()) ? "Evim" : label.trim();
    getSharedPreferences("home", MODE_PRIVATE).edit()
        .putBoolean("home_saved", true)
        .putString("home_lat", String.valueOf(pt.getLatitude()))
        .putString("home_lon", String.valueOf(pt.getLongitude()))
        .putString("home_label", clean)
        .apply();
    Toast.makeText(this, "Evim kaydedildi: " + clean, Toast.LENGTH_SHORT).show();
  }

  void saveCurrentLocationAsHome() {
    GeoPoint pt = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (pt == null) {
      Toast.makeText(this, "Konum henüz alınamadı", Toast.LENGTH_SHORT).show();
      return;
    }
    String street = resolveCurrentStreetOrDefault();
    saveHomeLocation(pt, street);
  }

  void ensureNavTts() {
    if (navTts != null) return;
    try {
      navTts = new android.speech.tts.TextToSpeech(this, status -> {
        if (status == android.speech.tts.TextToSpeech.SUCCESS && navTts != null) {
          int r = navTts.setLanguage(new java.util.Locale("tr", "TR"));
          if (r == android.speech.tts.TextToSpeech.LANG_MISSING_DATA || r == android.speech.tts.TextToSpeech.LANG_NOT_SUPPORTED) {
            navTts.setLanguage(java.util.Locale.getDefault());
          }
          navTts.setSpeechRate(1.02f);
          navTtsReady = true;
        }
      });
    } catch (Exception ignored) {}
  }

  void speakNav(String msg, boolean force) {
    if (msg == null || msg.trim().isEmpty()) return;
    long now = SystemClock.uptimeMillis();
    if (!force && msg.equals(lastNavSpoken) && (now - lastNavVoiceMs) < 12000L) return;
    if (!force && (now - lastNavVoiceMs) < 3200L) return;
    lastNavSpoken = msg;
    lastNavVoiceMs = now;
    ensureNavTts();
    if (navTts != null && navTtsReady) {
      try {
        navTts.speak(msg, android.speech.tts.TextToSpeech.QUEUE_FLUSH, null, "nav_step");
      } catch (Exception ignored) {}
    }
  }

  String translateManeuverTr(String type, String modifier, String road) {
    String r = (road != null && !road.trim().isEmpty() && !road.equals("-")) ? (" " + road.trim() + " yönünde") : "";
    String m = modifier != null ? modifier.toLowerCase(java.util.Locale.ROOT) : "";
    String t = type != null ? type.toLowerCase(java.util.Locale.ROOT) : "";
    if ("arrive".equals(t)) return "Hedefe ulaştınız";
    if ("depart".equals(t)) return "Yola çıkın" + r;
    if ("roundabout".equals(t) || "rotary".equals(t)) return "Kavşağa girin" + r;
    if (m.contains("sharp left")) return "Keskin sola dönün" + r;
    if (m.contains("slight left")) return "Hafif sola dönün" + r;
    if (m.contains("left")) return "Sola dönün" + r;
    if (m.contains("sharp right")) return "Keskin sağa dönün" + r;
    if (m.contains("slight right")) return "Hafif sağa dönün" + r;
    if (m.contains("right")) return "Sağa dönün" + r;
    if (m.contains("uturn")) return "U dönüşü yapın" + r;
    return "Düz devam edin" + r;
  }

  void ensureNavBanner() {
    if (navBannerTv != null || map == null || !(map.getParent() instanceof FrameLayout)) return;
    FrameLayout parent = (FrameLayout) map.getParent();
    navBannerTv = new TextView(this);
    navBannerTv.setTextColor(0xFFFFFFFF);
    navBannerTv.setTextSize(15);
    navBannerTv.setTypeface(navBannerTv.getTypeface(), android.graphics.Typeface.BOLD);
    navBannerTv.setPadding(dp(18), dp(12), dp(18), dp(12));
    navBannerTv.setVisibility(View.GONE);
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xE60F172A);
    bg.setCornerRadius(dp(16));
    bg.setStroke(dp(1), 0xFF38BDF8);
    navBannerTv.setBackground(bg);
    navBannerTv.setElevation(dp(8));
    FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-2, -2);
    lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL;
    lp.topMargin = dp(12);
    parent.addView(navBannerTv, lp);
    navBannerTv.setOnClickListener(v -> {
      if (!navSteps.isEmpty() && navStepIdx < navSteps.size()) {
        speakNav(navSteps.get(navStepIdx).instruction, true);
      }
    });
    navBannerTv.setOnLongClickListener(v -> {
      clearNavRoute();
      Toast.makeText(this, "Rota kapatıldı", Toast.LENGTH_SHORT).show();
      return true;
    });
  }

  void updateLiveNavGuidance() {
    if (navSteps.isEmpty() || navTargetPt == null) return;
    ensureNavBanner();
    GeoPoint cur = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (cur == null) return;
    while (navStepIdx < navSteps.size() - 1) {
      double d = cur.distanceToAsDouble(navSteps.get(navStepIdx).loc);
      if (d < 28.0) {
        navStepIdx++;
      } else {
        break;
      }
    }
    NavStep step = navSteps.get(Math.min(navStepIdx, navSteps.size() - 1));
    double distM = cur.distanceToAsDouble(step.loc);
    double remKm = cur.distanceToAsDouble(navTargetPt) / 1000.0;
    String distStr = distM >= 1000 ? String.format(java.util.Locale.getDefault(), "%.1f km", distM / 1000.0)
        : String.format(java.util.Locale.getDefault(), "%.0f m", Math.max(10.0, distM));
    if (navBannerTv != null) {
      navBannerTv.setVisibility(View.VISIBLE);
      navBannerTv.setText(String.format(java.util.Locale.getDefault(),
          "%s • %s sonra  |  Hedef: %.1f km", step.instruction, distStr, remKm));
    }
    if (distM < 130.0 && !step.announcedNear) {
      step.announcedNear = true;
      String spoken = (distM > 25.0 ? (Math.round(distM / 10.0) * 10) + " metre sonra " : "") + step.instruction;
      speakNav(spoken, false);
    }
    if (cur.distanceToAsDouble(navTargetPt) < 35.0) {
      speakNav("Hedefe ulaştınız", true);
      clearNavRoute();
    }
  }

  void clearNavRoute() {
    navTargetPt = null;
    navTargetLabel = "";
    navSteps.clear();
    navStepIdx = 0;
    if (map != null && navRouteLine != null) {
      map.getOverlays().remove(navRouteLine);
      navRouteLine = null;
      map.invalidate();
    }
    if (navBannerTv != null) {
      navBannerTv.setVisibility(View.GONE);
    }
  }

  void openExternalNav(String queryText, GeoPoint pt) {
    String uriStr;
    if (pt != null) {
      uriStr = "google.navigation:q=" + pt.getLatitude() + "," + pt.getLongitude();
    } else {
      uriStr = "geo:0,0?q=" + android.net.Uri.encode(queryText);
    }
    Intent base = new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(uriStr));
    start(Intent.createChooser(base, "Navigasyon Seç"));
  }

  void startVoicePlaceInput(final EditText targetEdit) {
    activeNavInput = targetEdit;
    try {
      Intent intent = new Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL,
          android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE, "tr-TR");
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_PROMPT, "Nereye gitmek istiyorsun?");
      startActivityForResult(intent, 9401);
    } catch (Exception e) {
      Toast.makeText(this, "Sesli arama bu cihazda bulunamadı", Toast.LENGTH_SHORT).show();
    }
  }

  java.util.List<PlaceCandidate> searchPlacesNominatim(String query, GeoPoint refPt) {
    java.util.List<PlaceCandidate> out = new java.util.ArrayList<>();
    try {
      String bias = "";
      if (refPt != null) {
        double dLat = 0.75, dLon = 0.95;
        bias = String.format(java.util.Locale.US, "&viewbox=%.4f,%.4f,%.4f,%.4f",
            refPt.getLongitude() - dLon, refPt.getLatitude() + dLat,
            refPt.getLongitude() + dLon, refPt.getLatitude() - dLat);
      }
      String u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&addressdetails=1&accept-language=tr"
          + bias + "&q=" + java.net.URLEncoder.encode(query, "UTF-8");
      java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
      c.setRequestProperty("User-Agent", USER_AGENT);
      c.setConnectTimeout(7000);
      c.setReadTimeout(7000);
      String body;
      try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) {
        body = sc.hasNext() ? sc.next() : "[]";
      }
      org.json.JSONArray arr = new org.json.JSONArray(body);
      for (int i = 0; i < arr.length(); i++) {
        JSONObject o = arr.getJSONObject(i);
        double lat = o.getDouble("lat");
        double lon = o.getDouble("lon");
        GeoPoint gp = new GeoPoint(lat, lon);
        String disp = o.optString("display_name", query);
        String[] parts = disp.split(",");
        String title = parts.length > 0 ? parts[0].trim() : query;
        StringBuilder sub = new StringBuilder();
        for (int p = 1; p < Math.min(parts.length, 4); p++) {
          if (sub.length() > 0) sub.append(", ");
          sub.append(parts[p].trim());
        }
        String lowerAll = disp.toLowerCase(java.util.Locale.ROOT);
        double distKm = refPt != null ? (refPt.distanceToAsDouble(gp) / 1000.0) : 999.0;
        double score = -distKm;
        if (lowerAll.contains("bozüyük") || lowerAll.contains("bilecik")) score += 260.0;
        else if (lowerAll.contains("eskişehir") || lowerAll.contains("kütahya") || lowerAll.contains("bursa")) score += 110.0;
        out.add(new PlaceCandidate(title, sub.toString(), gp, score));
      }
      Collections.sort(out, (a, b) -> Double.compare(b.score, a.score));
    } catch (Exception ignored) {}
    return out;
  }

  void fetchAndDrawOsrmRoute(final GeoPoint fromPt, final GeoPoint toPt, final String label) {
    new Thread(() -> {
      final java.util.List<GeoPoint> pts = new java.util.ArrayList<>();
      final java.util.List<NavStep> steps = new java.util.ArrayList<>();
      double distKm = 0;
      double durMin = 0;
      try {
        String urlStr = String.format(java.util.Locale.US,
            "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true",
            fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
        java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
        conn.setRequestProperty("User-Agent", USER_AGENT);
        conn.setConnectTimeout(7500);
        conn.setReadTimeout(7500);
        String body;
        try (InputStream in = conn.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) {
          body = sc.hasNext() ? sc.next() : "";
        }
        JSONObject rootJson = new JSONObject(body);
        org.json.JSONArray routes = rootJson.optJSONArray("routes");
        if (routes != null && routes.length() > 0) {
          JSONObject r0 = routes.getJSONObject(0);
          distKm = r0.optDouble("distance", 0.0) / 1000.0;
          durMin = r0.optDouble("duration", 0.0) / 60.0;
          JSONObject geom = r0.optJSONObject("geometry");
          org.json.JSONArray coords = geom != null ? geom.optJSONArray("coordinates") : null;
          if (coords != null) {
            for (int i = 0; i < coords.length(); i++) {
              org.json.JSONArray c = coords.getJSONArray(i);
              pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
            }
          }
          org.json.JSONArray legs = r0.optJSONArray("legs");
          if (legs != null && legs.length() > 0) {
            org.json.JSONArray stArr = legs.getJSONObject(0).optJSONArray("steps");
            if (stArr != null) {
              for (int s = 0; s < stArr.length(); s++) {
                JSONObject st = stArr.getJSONObject(s);
                JSONObject man = st.optJSONObject("maneuver");
                String mType = man != null ? man.optString("type", "") : "";
                String mMod = man != null ? man.optString("modifier", "") : "";
                String road = st.optString("name", "");
                double sDist = st.optDouble("distance", 0.0);
                GeoPoint sPt = toPt;
                org.json.JSONArray locArr = man != null ? man.optJSONArray("location") : null;
                if (locArr != null && locArr.length() >= 2) {
                  sPt = new GeoPoint(locArr.getDouble(1), locArr.getDouble(0));
                }
                steps.add(new NavStep(sPt, translateManeuverTr(mType, mMod, road), sDist));
              }
            }
          }
        }
      } catch (Exception ignored) {}
      final double fDist = distKm;
      final double fDur = durMin;
      ui.post(() -> {
        if (map == null) return;
        if (pts.isEmpty()) {
          Toast.makeText(this, "Rota alınamadı, harici navigasyona aktarılıyor...", Toast.LENGTH_SHORT).show();
          openExternalNav(label, toPt);
          return;
        }
        navSteps.clear();
        navSteps.addAll(steps);
        navStepIdx = 0;
        lastNavSpoken = "";
        if (navRouteLine != null) map.getOverlays().remove(navRouteLine);
        navRouteLine = new org.osmdroid.views.overlay.Polyline();
        navRouteLine.setPoints(pts);
        navRouteLine.getOutlinePaint().setColor(0xFF38BDF8);
        navRouteLine.getOutlinePaint().setStrokeWidth(dp(7f));
        map.getOverlays().add(navRouteLine);
        following = false;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(60));
        map.invalidate();
        updateLiveNavGuidance();
        String firstInst = !navSteps.isEmpty() ? navSteps.get(0).instruction : "";
        speakNav(label + " rotası hazır. " + firstInst, true);
        Toast.makeText(this,
            String.format(java.util.Locale.getDefault(), "%s • %.1f km • %.0f dk", label, fDist, fDur),
            Toast.LENGTH_LONG).show();
      });
    }).start();
  }

  void showCandidatePicker(final String rawQuery, final GeoPoint startPt, final java.util.List<PlaceCandidate> items) {
    String[] labels = new String[items.size()];
    for (int i = 0; i < items.size(); i++) {
      PlaceCandidate c = items.get(i);
      double km = c.pt.distanceToAsDouble(startPt) / 1000.0;
      String extra = c.subtitle.isEmpty() ? "" : (" (" + c.subtitle + ")");
      labels[i] = String.format(java.util.Locale.getDefault(), "%s%s • %.0f km", c.title, extra, km);
    }
    AlertDialog pickDlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Önerilen Yerler: " + rawQuery)
        .setItems(labels, (dlg, which) -> {
          PlaceCandidate chosen = items.get(which);
          navTargetPt = chosen.pt;
          navTargetLabel = chosen.title;
          fetchAndDrawOsrmRoute(startPt, chosen.pt, chosen.title);
        })
        .setPositiveButton("İlkini Evim Yap", (dlg, which) -> {
          PlaceCandidate first = items.get(0);
          saveHomeLocation(first.pt, first.title);
        })
        .setNeutralButton("Dış Navigasyon", (dlg, which) -> openExternalNav(rawQuery, null))
        .setNegativeButton(R.string.cancel, null)
        .create();
    pickDlg.setOnDismissListener(x -> immersive());
    pickDlg.show();
    if (pickDlg.getListView() != null) {
      pickDlg.getListView().setDividerHeight(dp(8));
      pickDlg.getListView().setPadding(dp(12), dp(8), dp(12), dp(8));
    }
  }

  TextView makeNavChipBtn(String label, int bgColor, View.OnClickListener onClick) {
    TextView tv = new TextView(this);
    tv.setText(label);
    tv.setTextColor(0xFFFFFFFF);
    tv.setTextSize(15);
    tv.setTypeface(tv.getTypeface(), android.graphics.Typeface.BOLD);
    tv.setGravity(Gravity.CENTER);
    tv.setMinHeight(dp(54));
    tv.setPadding(dp(14), dp(12), dp(14), dp(12));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(bgColor);
    bg.setCornerRadius(dp(16));
    tv.setBackground(bg);
    press(tv);
    tv.setOnClickListener(onClick);
    return tv;
  }

  void openWhereToDialog() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(true);

    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(22), dp(16), dp(22), dp(14));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));

    LinearLayout row = new LinearLayout(this);
    row.setOrientation(LinearLayout.HORIZONTAL);
    row.setGravity(Gravity.CENTER_VERTICAL);
    final EditText input = new EditText(this);
    input.setSingleLine(true);
    input.setTextSize(17);
    input.setMinHeight(dp(56));
    input.setPadding(dp(14), dp(10), dp(14), dp(10));
    input.setHint("Yer ara veya adres gir...");
    input.setText(sp.getString("last_nav_query", ""));
    row.addView(input, new LinearLayout.LayoutParams(0, -2, 1));

    TextView micBtn = makeNavChipBtn("🎤 Sesle", 0xFF1E293B, v -> startVoicePlaceInput(input));
    LinearLayout.LayoutParams micLp = new LinearLayout.LayoutParams(-2, dp(56));
    micLp.leftMargin = dp(10);
    row.addView(micBtn, micLp);
    box.addView(row, new LinearLayout.LayoutParams(-1, -2));

    final AlertDialog[] dlgRef = new AlertDialog[1];

    GeoPoint savedHome = getSavedHomePoint();
    String homeBtnTitle = savedHome != null ? ("🏠 Evim (" + getSavedHomeLabel() + ")") : "🏠 Evim (Kayıtlı Değil)";
    TextView goHomeBtn = makeNavChipBtn(homeBtnTitle, savedHome != null ? 0xFF0369A1 : 0xFF334155, v -> {
      GeoPoint hp = getSavedHomePoint();
      if (hp == null) {
        Toast.makeText(this, "Önce 'Burayı Evim Yap' veya 'Yazılanı Evim Yap' ile konum kaydet", Toast.LENGTH_LONG).show();
        return;
      }
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
          : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      navTargetPt = hp;
      navTargetLabel = getSavedHomeLabel();
      fetchAndDrawOsrmRoute(startPt, hp, navTargetLabel);
    });
    LinearLayout.LayoutParams ghLp = new LinearLayout.LayoutParams(-1, dp(56));
    ghLp.topMargin = dp(12);
    box.addView(goHomeBtn, ghLp);

    LinearLayout homeSetRow = new LinearLayout(this);
    homeSetRow.setOrientation(LinearLayout.HORIZONTAL);
    homeSetRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams hsLp = new LinearLayout.LayoutParams(-1, -2);
    hsLp.topMargin = dp(10);

    TextView setHereHomeBtn = makeNavChipBtn("📍 Burayı Evim Yap", 0xFF065F46, v -> {
      saveCurrentLocationAsHome();
      goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")");
    });
    homeSetRow.addView(setHereHomeBtn, new LinearLayout.LayoutParams(0, dp(54), 1));

    TextView setQueryHomeBtn = makeNavChipBtn("⭐ Yazılanı Evim Yap", 0xFF7C2D12, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) {
        Toast.makeText(this, "Önce kutuya ev adresini yaz veya sesle söyle", Toast.LENGTH_SHORT).show();
        return;
      }
      sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
          : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) {
            Toast.makeText(this, "Adres bulunamadı", Toast.LENGTH_SHORT).show();
            return;
          }
          PlaceCandidate first = cands.get(0);
          saveHomeLocation(first.pt, first.title);
          goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")");
        });
      }).start();
    });
    LinearLayout.LayoutParams sqLp = new LinearLayout.LayoutParams(0, dp(54), 1);
    sqLp.leftMargin = dp(10);
    homeSetRow.addView(setQueryHomeBtn, sqLp);
    box.addView(homeSetRow, hsLp);

    LinearLayout actionRow = new LinearLayout(this);
    actionRow.setOrientation(LinearLayout.HORIZONTAL);
    actionRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams arLp = new LinearLayout.LayoutParams(-1, -2);
    arLp.topMargin = dp(12);

    TextView searchBtn = makeNavChipBtn("🔍 Ara / Öneriler", 0xFF2563EB, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) return;
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
          : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) {
            Toast.makeText(this, "İnternet yok veya yer bulunamadı; dış navigasyon açılıyor.", Toast.LENGTH_SHORT).show();
            openExternalNav(q, null);
            return;
          }
          if (cands.size() == 1) {
            PlaceCandidate only = cands.get(0);
            navTargetPt = only.pt;
            navTargetLabel = only.title;
            fetchAndDrawOsrmRoute(startPt, only.pt, only.title);
          } else {
            showCandidatePicker(q, startPt, cands);
          }
        });
      }).start();
    });
    actionRow.addView(searchBtn, new LinearLayout.LayoutParams(0, dp(56), 1.25f));

    TextView extBtn = makeNavChipBtn("🧭 Dış Nav", 0xFF334155, v -> {
      String q = input.getText().toString().trim();
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      sp.edit().putString("last_nav_query", q).apply();
      openExternalNav(q, navTargetPt);
    });
    LinearLayout.LayoutParams extLp = new LinearLayout.LayoutParams(0, dp(56), 0.95f);
    extLp.leftMargin = dp(8);
    actionRow.addView(extBtn, extLp);

    TextView closeOrClearBtn = makeNavChipBtn(
        navRouteLine != null ? "🗑 Temizle" : "✕ Kapat",
        navRouteLine != null ? 0xFF991B1B : 0xFF475569,
        v -> {
          if (navRouteLine != null) clearNavRoute();
          if (dlgRef[0] != null) dlgRef[0].dismiss();
        });
    LinearLayout.LayoutParams clLp = new LinearLayout.LayoutParams(0, dp(56), 0.9f);
    clLp.leftMargin = dp(8);
    actionRow.addView(closeOrClearBtn, clLp);

    box.addView(actionRow, arLp);

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Nereye Gitmek İstiyorsun?")
        .setView(scroller)
        .create();
    dlgRef[0] = dlg;
    dlg.setOnDismissListener(x -> immersive());
    dlg.show();
    if (dlg.getWindow() != null) {
      dlg.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
    }
  }
"""
        last_brace = src.rfind("}")
        if last_brace != -1:
            src = src[:last_brace] + nav_block + "\n" + src[last_brace:]

    if "9401" not in src and "protected void onDestroy()" in src:
        act_hooks = """
  @Override
  protected void onActivityResult(int requestCode, int resultCode, Intent data) {
    super.onActivityResult(requestCode, resultCode, data);
    if (requestCode == 9401 && resultCode == RESULT_OK && data != null) {
      java.util.ArrayList<String> res = data.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);
      if (res != null && !res.isEmpty()) {
        String spoken = res.get(0);
        if (activeNavInput != null) {
          activeNavInput.setText(spoken);
          activeNavInput.setSelection(spoken.length());
        }
        getSharedPreferences("home", MODE_PRIVATE).edit().putString("last_nav_query", spoken).apply();
        GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
            : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : new GeoPoint(39.908, 30.004));
        new Thread(() -> {
          final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(spoken, startPt);
          ui.post(() -> {
            if (cands.isEmpty()) {
              openExternalNav(spoken, null);
            } else if (cands.size() == 1) {
              PlaceCandidate only = cands.get(0);
              navTargetPt = only.pt;
              navTargetLabel = only.title;
              fetchAndDrawOsrmRoute(startPt, only.pt, only.title);
            } else {
              showCandidatePicker(spoken, startPt, cands);
            }
          });
        }).start();
      }
    }
  }
"""
        src = src.replace("protected void onDestroy()", act_hooks + "\n  @Override\n  protected void onDestroy()", 1)

    if "updateLiveNavGuidance();" not in src:
        lines = src.splitlines(keepends=True)
        out = []
        for line in lines:
            out.append(line)
            if "updateCarMotion(lastMps);" in line:
                indent = re.match(r"^[ \t]*", line).group(0)
                out.append(f"{indent}updateLiveNavGuidance();\n")
        src = "".join(out)

    new_lines = []
    for line in src.splitlines(keepends=True):
        if "go.setOnClickListener(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            new_lines.append(f"{indent}go.setOnClickListener(v -> openWhereToDialog());\n")
        else:
            new_lines.append(line)
    return "".join(new_lines)


def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts]
    for hf in home_files:
        src = hf.read_text(encoding="utf-8", errors="ignore")

        road_motion = """
  RoadMotionView roadView;
  boolean carMoving;

  void updateCarMotion(float mps) {
    boolean moving = mps > 0.6f;
    if (roadView != null) {
      roadView.setSpeedMps(moving ? mps : 0f);
      roadView.setHeadlightGlow(moving);
    }
    if (carImg != null) {
      carImg.setLayerType(View.LAYER_TYPE_NONE, null);
      if (moving != carMoving) {
        carMoving = moving;
        if (!new File(getFilesDir(), CAR_PHOTO).isFile()) {
          int resId = getResources().getIdentifier(moving ? "car_on" : "car_off", "drawable", getPackageName());
          carImg.setImageResource(resId != 0 ? resId : R.drawable.car_generic);
        }
      }
      carImg.invalidate();
    }
  }

  class RoadMotionView extends View {
    static final int FX_NONE = 0;
    static final int FX_RAIN = 1;
    static final int FX_SNOW = 2;
    static final int FX_FOG = 3;

    final Paint roadFill = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint beamPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint curbWhite = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint curbSlate = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint curbBevel = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint centerDash = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint horizonSpeedPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint rainPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint snowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint fogPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Path roadPath = new Path();
    final Path curbBlockPath = new Path();
    final java.util.Random rng = new java.util.Random(42L);
    final float[] px = new float[44];
    final float[] py = new float[44];
    final float[] pSpeed = new float[44];
    final float[] pSize = new float[44];
    final float[] pPhase = new float[44];
    float phase = 0f, speedMps = 0f;
    int weatherMode = FX_NONE;
    boolean headlightGlow = false;
    long lastFrame = 0L;

    RoadMotionView(Context c) {
      super(c);
      setLayerType(View.LAYER_TYPE_NONE, null);
      roadFill.setColor(0x58050914);
      curbWhite.setColor(0xFFF8FAFC);
      curbWhite.setStyle(Paint.Style.FILL);
      curbSlate.setColor(0xF2334155);
      curbSlate.setStyle(Paint.Style.FILL);
      curbBevel.setColor(0xCC0F172A);
      curbBevel.setStyle(Paint.Style.STROKE);
      curbBevel.setStrokeCap(Paint.Cap.ROUND);
      centerDash.setColor(0xFCFFFFFF);
      centerDash.setStyle(Paint.Style.STROKE);
      centerDash.setStrokeCap(Paint.Cap.ROUND);

      horizonSpeedPaint.setColor(0xFFF8FAFC);
      horizonSpeedPaint.setTextAlign(Paint.Align.CENTER);
      horizonSpeedPaint.setTypeface(android.graphics.Typeface.create("sans-serif-black", android.graphics.Typeface.BOLD));

      rainPaint.setColor(0x88BAE6FD);
      rainPaint.setStyle(Paint.Style.STROKE);
      rainPaint.setStrokeCap(Paint.Cap.ROUND);

      snowPaint.setColor(0xD8FFFFFF);
      snowPaint.setStyle(Paint.Style.FILL);

      fogPaint.setStyle(Paint.Style.FILL);

      for (int i = 0; i < px.length; i++) {
        px[i] = rng.nextFloat();
        py[i] = rng.nextFloat();
        pSpeed[i] = 0.65f + rng.nextFloat() * 0.75f;
        pSize[i] = 0.65f + rng.nextFloat() * 0.7f;
        pPhase[i] = rng.nextFloat() * 6.2831853f;
      }
    }

    float roadPerspective(float t) {
      float c = Math.max(0f, Math.min(1f, t));
      return c * c * 0.58f + c * 0.42f;
    }

    String getHorizonSpeedText() {
      float mps = Math.max(0f, lastMps);
      boolean useMph = false;
      try {
        android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
        String u = sp.getString("units", "");
        if ("imperial".equalsIgnoreCase(u) || (u != null && u.toLowerCase(java.util.Locale.ROOT).contains("mph"))) {
          useMph = true;
        }
      } catch (Exception ignored) {}
      if (useMph) {
        return Math.round(mps * 2.23694f) + " mph";
      }
      return Math.round(mps * 3.6f) + " km";
    }

    void drawCurbSide(Canvas cv, float cx, float topY, float botY, float topHalf, float botHalf, int side, int segs, float scrollPhase) {
      float span = botY - topY;
      for (int i = -1; i <= segs + 1; i++) {
        float t0 = (i + scrollPhase) / (float) segs;
        float t1 = (i + 1.0f + scrollPhase) / (float) segs;
        float ct0 = Math.max(0f, Math.min(1f, t0));
        float ct1 = Math.max(0f, Math.min(1f, t1));
        if (ct1 <= ct0) continue;

        float p0 = roadPerspective(ct0);
        float p1 = roadPerspective(ct1);

        float y0 = topY + span * p0;
        float y1 = topY + span * p1;
        float edge0 = cx + side * (topHalf + (botHalf - topHalf) * p0);
        float edge1 = cx + side * (topHalf + (botHalf - topHalf) * p1);

        float thick0 = dp(11f) + dp(20f) * p0;
        float thick1 = dp(11f) + dp(20f) * p1;
        float rise0 = dp(4f) + dp(7f) * p0;
        float rise1 = dp(4f) + dp(7f) * p1;

        float outer0 = edge0 + side * thick0;
        float outer1 = edge1 + side * thick1;

        curbBlockPath.reset();
        curbBlockPath.moveTo(edge0, y0 - rise0);
        curbBlockPath.lineTo(outer0, y0 - rise0);
        curbBlockPath.lineTo(outer1, y1 - rise1);
        curbBlockPath.lineTo(edge1, y1 - rise1);
        curbBlockPath.close();

        Paint p = (((i % 2) + 2) % 2 == 0) ? curbWhite : curbSlate;
        cv.drawPath(curbBlockPath, p);

        curbBevel.setStrokeWidth(Math.max(dp(1.8f), dp(3.0f) * p1));
        cv.drawLine(edge0, y0 - rise0, edge1, y1 - rise1, curbBevel);
        cv.drawLine(edge0, y0 - rise0, edge0, y0, curbBevel);
        cv.drawLine(edge1, y1 - rise1, edge1, y1, curbBevel);
        cv.drawLine(edge1, y1 - rise1, outer1, y1 - rise1, curbBevel);
      }
    }

    void setSpeedMps(float mps) {
      speedMps = mps;
      if (mps > 0.6f || weatherMode != FX_NONE) {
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

    void setWeatherMode(int mode) {
      if (weatherMode != mode) {
        weatherMode = mode;
        lastFrame = SystemClock.uptimeMillis();
        invalidate();
      }
    }

    @Override protected void onDraw(Canvas cv) {
      float w = getWidth(), h = getHeight();
      if (w <= 0 || h <= 0) return;
      float cx = w * 0.5f;
      float topY = dp(24f);
      float botY = h * 0.90f;
      float topHalf = w * 0.12f;
      float botHalf = w * 0.48f;

      long now = SystemClock.uptimeMillis();
      float dt = lastFrame > 0L ? Math.min(0.05f, (now - lastFrame) / 1000f) : 0.016f;
      lastFrame = now;

      roadPath.reset();
      roadPath.moveTo(cx - topHalf, topY);
      roadPath.lineTo(cx + topHalf, topY);
      roadPath.lineTo(cx + botHalf, botY);
      roadPath.lineTo(cx - botHalf, botY);
      roadPath.close();
      cv.drawPath(roadPath, roadFill);

      if (headlightGlow || speedMps > 0.6f) {
        float beamTop = topY + dp(2f);
        float beamBot = h * 0.72f;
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

      int segs = 6;
      drawCurbSide(cv, cx, topY, botY, topHalf, botHalf, -1, segs, phase);
      drawCurbSide(cv, cx, topY, botY, topHalf, botHalf, 1, segs, phase);

      float span = botY - topY;
      for (int i = -1; i <= segs + 1; i++) {
        float t0 = (i + phase) / (float) segs;
        float t1 = (i + 0.56f + phase) / (float) segs;
        float ct0 = Math.max(0f, Math.min(1f, t0));
        float ct1 = Math.max(0f, Math.min(1f, t1));
        if (ct1 > ct0) {
          float p0 = roadPerspective(ct0);
          float p1 = roadPerspective(ct1);
          float y0 = topY + span * p0;
          float y1 = topY + span * p1;
          centerDash.setStrokeWidth(dp(2.5f) + dp(3.5f) * p1);
          cv.drawLine(cx, y0, cx, y1, centerDash);
        }
      }

      String speedStr = getHorizonSpeedText();
      horizonSpeedPaint.setTextSize(dp(16f));
      cv.drawText(speedStr, cx, dp(16f), horizonSpeedPaint);

      if (weatherMode == FX_FOG) {
        android.graphics.LinearGradient lg = new android.graphics.LinearGradient(
            0f, 0f, 0f, h,
            new int[]{0x38CBD5E1, 0x2294A3B8, 0x42CBD5E1},
            new float[]{0f, 0.55f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        fogPaint.setShader(lg);
        cv.drawRect(0f, 0f, w, h, fogPaint);
      } else if (weatherMode == FX_RAIN) {
        rainPaint.setStrokeWidth(dp(1.4f));
        float tilt = dp(3.5f) + Math.min(dp(6f), speedMps * 0.35f);
        int count = 28;
        for (int i = 0; i < count; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          float len = dp(11f) * pSize[i];
          cv.drawLine(x, y, x - tilt, y + len, rainPaint);
          py[i] += dt * (0.95f + pSpeed[i] * 0.85f);
          px[i] -= dt * (0.04f + speedMps * 0.004f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
          if (px[i] < -0.05f) px[i] = 1.05f;
        }
      } else if (weatherMode == FX_SNOW) {
        int count = 24;
        for (int i = 0; i < count; i++) {
          pPhase[i] += dt * (1.8f + pSpeed[i]);
          float sway = (float) Math.sin(pPhase[i]) * dp(9f);
          float x = px[i] * w + sway;
          float y = py[i] * h;
          cv.drawCircle(x, y, dp(2.4f) * pSize[i], snowPaint);
          py[i] += dt * (0.24f + pSpeed[i] * 0.22f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
        }
      }

      boolean animating = false;
      if (speedMps > 0.6f) {
        float stepDelta = speedMps * 0.24f * dt;
        phase = (phase + stepDelta) % 1.0f;
        animating = true;
      }
      if (weatherMode == FX_RAIN || weatherMode == FX_SNOW) {
        animating = true;
      }
      if (animating) {
        postInvalidateOnAnimation();
      }
    }
  }
"""
        m = re.search(r"void\s+showSpeed\s*\(\s*\)\s*\{", src)
        if "RoadMotionView roadView;" not in src and m:
            src = src[:m.start()] + road_motion + "\n  " + src[m.start():]

        if "stage.addView(roadView" not in src:
            src = re.sub(
                r"([ \t]*)stage\.addView\(\s*carImg\b([^\n]*\);)",
                r"\1roadView = new RoadMotionView(this);\n\1stage.addView(roadView, new FrameLayout.LayoutParams(-1, -1));\n\1stage.addView(carImg\2\n\1carImg.setLayerType(View.LAYER_TYPE_NONE, null);\n\1carImg.setScaleX(1.06f);\n\1carImg.setScaleY(1.06f);\n\1carImg.setTranslationY(dp(10));",
                src,
                count=1,
            )
        else:
            src = src.replace("carImg.setScaleX(1.35f);", "carImg.setScaleX(1.06f);")
            src = src.replace("carImg.setScaleX(1.18f);", "carImg.setScaleX(1.06f);")
            src = src.replace("carImg.setScaleY(1.35f);", "carImg.setScaleY(1.06f);")
            src = src.replace("carImg.setScaleY(1.18f);", "carImg.setScaleY(1.06f);")
            src = src.replace("carImg.setTranslationY(dp(55));", "carImg.setTranslationY(dp(10));")
            src = src.replace("carImg.setTranslationY(dp(24));", "carImg.setTranslationY(dp(10));")

        if "updateCarMotion(lastMps);" not in src:
            src = re.sub(
                r"(void\s+showSpeed\s*\(\s*\)\s*\{[\s\S]*?)(setIfChanged\(\s*speedNum\s*,[^;]+;\s*\n)(\s*\})",
                r"\1\2    updateCarMotion(lastMps);\n\3",
                src,
                count=1,
            )

        winter_widget_method = """
  TextView winterIconView;
  TextView weatherAlertView;
  View winterCardView;

  View buildWinterWidget() {
    LinearLayout card = new LinearLayout(this);
    winterCardView = card;
    card.setOrientation(LinearLayout.HORIZONTAL);
    card.setGravity(Gravity.CENTER_VERTICAL);
    card.setPadding(dp(14), dp(8), dp(16), dp(8));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xFF831843);
    bg.setCornerRadius(dp(20));
    card.setBackground(bg);

    winterIconView = new TextView(this);
    winterIconView.setTextSize(20);
    winterIconView.setGravity(Gravity.CENTER);
    winterIconView.setText("☀️");
    winterIconView.setBackground(circleBg(0xFFF59E0B));
    card.addView(winterIconView, new LinearLayout.LayoutParams(dp(40), dp(40)));

    LinearLayout texts = new LinearLayout(this);
    texts.setOrientation(LinearLayout.VERTICAL);
    texts.setPadding(dp(10), 0, dp(8), 0);
    wSub = text(14, TXT, "sans-serif-bold");
    wSub.setText(R.string.weather_searching);
    texts.addView(wSub);
    weatherAlertView = text(10.5f, 0xFFFDE047, "sans-serif-medium");
    weatherAlertView.setText("");
    weatherAlertView.setVisibility(View.GONE);
    texts.addView(weatherAlertView);
    card.addView(texts, new LinearLayout.LayoutParams(0, -2, 1));

    wVal = text(21, TXT, "sans-serif-black");
    wVal.setText("--°");
    card.addView(wVal, new LinearLayout.LayoutParams(-2, -2));

    card.setOnClickListener(v -> {
      lastWeatherAt = 0;
      maybeWeather();
    });
    return card;
  }
"""
        m_bs = re.search(r"void\s+buildStatus\s*\(\s*\)\s*\{", src)
        if "buildWinterWidget()" not in src and m_bs:
            src = src[:m_bs.start()] + winter_widget_method + "\n  " + src[m_bs.start():]
            src = src.replace(
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));",
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(66)));\n    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(76));\n    wlp.topMargin = dp(8);\n    right.addView(buildWinterWidget(), wlp);",
                1,
            )
            src = re.sub(
                r"right\.addView\(quick,\s*new LinearLayout\.LayoutParams\(-1,\s*dp\(\d+\)\)\);",
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(66)));",
                src,
                count=1,
            )

        plus_tile_helper = """
  ImageView quickPlusIv;

  void refreshQuickPlus() {
    if (quickPlusIv == null) return;
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String pkg = sp.getString("quick_app_pkg", null);
    String act = sp.getString("quick_app_act", null);
    Intent i = pkg != null ? launchIntent(pkg, act) : null;
    if (i != null) {
      try {
        quickPlusIv.setPadding(dp(7), dp(7), dp(7), dp(7));
        Drawable appIc = getPackageManager().getApplicationIcon(pkg);
        quickPlusIv.setImageDrawable(appIc);
        return;
      } catch (Exception ignored) {}
    }
    quickPlusIv.setPadding(dp(11), dp(11), dp(11), dp(11));
    quickPlusIv.setImageDrawable(new Plus());
  }

  void pickQuickApp() {
    PackageManager pm = getPackageManager();
    List<ResolveInfo> all = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
    final List<ResolveInfo> apps = new ArrayList<>();
    for (ResolveInfo r : all) if (!r.activityInfo.packageName.equals(getPackageName())) apps.add(r);
    final List<String> names = new ArrayList<>();
    for (ResolveInfo r : apps) names.add(String.valueOf(r.loadLabel(pm)));
    final List<Integer> idx = new ArrayList<>();
    for (int i = 0; i < apps.size(); i++) idx.add(i);
    Collections.sort(idx, (a, b) -> names.get(a).compareToIgnoreCase(names.get(b)));
    String[] labels = new String[idx.size()];
    for (int i = 0; i < idx.size(); i++) labels[i] = names.get(idx.get(i));
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(R.string.choose_shortcut_app)
        .setItems(labels, (dlg, which) -> {
          ResolveInfo r = apps.get(idx.get(which));
          getSharedPreferences("home", MODE_PRIVATE).edit()
              .putString("quick_app_pkg", r.activityInfo.packageName)
              .putString("quick_app_act", r.activityInfo.name).apply();
          refreshQuickPlus();
          open(r.activityInfo.packageName, r.activityInfo.name);
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();
  }

  View buildQuickPlusTile() {
    LinearLayout q = new LinearLayout(this);
    q.setOrientation(LinearLayout.VERTICAL);
    q.setGravity(Gravity.CENTER);
    q.setPadding(dp(4), dp(0), dp(4), dp(0));
    quickPlusIv = new ImageView(this);
    quickPlusIv.setBackground(circleBg(0x33FFFFFF));
    quickPlusIv.setElevation(dp(4));
    refreshQuickPlus();
    q.addView(quickPlusIv, new LinearLayout.LayoutParams(dp(38), dp(38)));
    press(q);
    q.setOnClickListener(v -> {
      android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
      String pkg = sp.getString("quick_app_pkg", null);
      String act = sp.getString("quick_app_act", null);
      if (pkg == null || !open(pkg, act)) pickQuickApp();
    });
    q.setOnLongClickListener(v -> { pickQuickApp(); return true; });
    quick.addView(q, new LinearLayout.LayoutParams(0, -1, 1));
    return q;
  }
"""
        m_bs2 = re.search(r"void\s+buildStatus\s*\(\s*\)\s*\{", src)
        if "buildQuickPlusTile()" not in src and m_bs2:
            src = src[:m_bs2.start()] + plus_tile_helper + "\n  " + src[m_bs2.start():]
            src = replace_status_tile_block(src)

        src = inject_weather_fx_hooks(src)
        src = inject_trip_reset_hooks(src)
        src = inject_hybrid_nav(src)

        hf.write_text(src, encoding="utf-8")


def patch_map_limits():
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".java", ".kt"}:
            continue
        if "build" in path.parts or ".git" in path.parts:
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        new_txt = txt
        new_txt = re.sub(r"\b(MAX_TILES|maxTiles)\s*=\s*\d+", r"\1 = 250000", new_txt)
        new_txt = re.sub(r"\btiles\s*>\s*5000\b", "tiles > 120000", new_txt)
        new_txt = re.sub(r"\btiles\s*>\s*15000\b", "tiles > 250000", new_txt)
        new_txt = re.sub(r"\btiles\s*>\s*25000\b", "tiles > 250000", new_txt)
        if new_txt != txt:
            path.write_text(new_txt, encoding="utf-8")


def patch_remaining_strings(present_keys: set):
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".java", ".kt"}:
            continue
        if "build" in path.parts or ".git" in path.parts:
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        new_txt = txt
        for k, tr in TR_STRINGS.items():
            if k not in present_keys:
                escaped = tr.replace("\\", "\\\\").replace('"', '\\"')
                new_txt = re.sub(rf"\bgetString\(\s*R\.string\.{re.escape(k)}\s*\)", f'"{escaped}"', new_txt)
                new_txt = re.sub(rf"\bR\.string\.{re.escape(k)}\b", f'"{escaped}"', new_txt)
        for eng, tr in PHRASE_REPLACEMENTS.items():
            eng_esc = re.escape(eng).replace(r"\ ", r"\s+")
            tr_esc = tr.replace("\\", "\\\\").replace('"', '\\"')
            new_txt = re.sub(rf'"{eng_esc}"', f'"{tr_esc}"', new_txt)
        if new_txt != txt:
            path.write_text(new_txt, encoding="utf-8")


def main():
    patch_app_branding()
    sync_car_assets()
    present_keys = patch_strings_xml()
    patch_home_java()
    patch_map_limits()
    patch_remaining_strings(present_keys)


if __name__ == "__main__":
    main()
