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
  boolean normalizingWeatherText = false;
  boolean testWeatherOverride = false;
  long testWeatherSetMs = 0L;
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

  String normalizeWeatherConditionLabel(String raw) {
    if (raw == null) return "";
    String trimmed = raw.trim();
    if (trimmed.isEmpty()) return "";
    String low = trimmed.toLowerCase(java.util.Locale.ROOT);
    if (low.contains("kar") || low.contains("snow") || low.contains("sleet") || low.contains("blizzard")) {
      return low.contains("sulu") || low.contains("sleet") ? "Sulu Kar" : "Karlı";
    }
    if (low.contains("sağanak") || low.contains("shower")) {
      return "Sağanak";
    }
    if (low.contains("yağmur") || low.contains("rain")) {
      return "Yağmurlu";
    }
    if (low.contains("çise") || low.contains("drizzle")) {
      return "Çiseleyen";
    }
    if (low.contains("fırtına") || low.contains("thunder")) {
      return "Fırtına";
    }
    if (low.contains("sis") || low.contains("fog") || low.contains("mist")) {
      return "Sisli";
    }
    if (low.contains("parçalı") || low.contains("partly")) {
      return "Parçalı Bulutlu";
    }
    if (low.contains("kapalı") || low.contains("bulut") || low.contains("cloud") || low.contains("overcast")) {
      return "Kapalı";
    }
    if (low.contains("açık") || low.contains("clear")) {
      return "Açık";
    }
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
    if (restoringWeatherCache || normalizingWeatherText || testWeatherOverride) return;
    long now = SystemClock.uptimeMillis();
    if (now - lastWeatherPersistMs < 2000L) return;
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
    if (testWeatherOverride) return;
    if (!cachedWeatherSub.isEmpty() || !cachedWeatherVal.isEmpty()) return;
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
      if (s.contains("kar") || s.contains("snow") || s.contains("sleet")) badgeBg = 0xFF38BDF8;
      else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına") || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) badgeBg = 0xFF0284C7;
      else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) badgeBg = 0xFF64748B;
      else if (s.contains("bulut") || s.contains("kapalı") || s.contains("cloud") || s.contains("overcast")) badgeBg = 0xFF475569;

      String emoji = "☀️";
      if (s.contains("kar") || s.contains("snow") || s.contains("sleet")) emoji = "❄️";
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
    String raw = label == null ? "" : label.toString().trim();
    String norm = normalizeWeatherConditionLabel(raw);
    if (!normalizingWeatherText && wSub != null && !norm.isEmpty() && !norm.equals(raw)) {
      normalizingWeatherText = true;
      try {
        wSub.setText(norm);
      } finally {
        normalizingWeatherText = false;
      }
      raw = norm;
    }
    String s = raw.toLowerCase(java.util.Locale.ROOT);
    syncWeatherIconKind(s);
    refreshIcingAlertStatus();
    if (roadView == null) return;
    int mode = RoadMotionView.FX_NONE;
    if (s.contains("kar") || s.contains("snow") || s.contains("sleet")) {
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
            out.append(f"{indent}if (testWeatherOverride && !normalizingWeatherText && (SystemClock.uptimeMillis() - testWeatherSetMs) > 6000L) {{ testWeatherOverride = false; }}\n")
            out.append(f"{indent}if (!testWeatherOverride || normalizingWeatherText) {{\n")
            out.append(f"{indent}  persistWeatherSnapshot();\n")
            out.append(f"{indent}  syncWeatherFxFromLabel(wSub != null ? wSub.getText() : null);\n")
            out.append(f"{indent}}}\n")
        elif "wVal.setText(" in line or "wVal.append(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            out.append(f"{indent}if (!testWeatherOverride || normalizingWeatherText) {{\n")
            out.append(f"{indent}  persistWeatherSnapshot();\n")
            out.append(f"{indent}  refreshIcingAlertStatus();\n")
            out.append(f"{indent}}}\n")
    return "".join(out)


def inject_trip_reset_hooks(src: str) -> str:
    if "confirmResetTripStats(" in src:
        return src

    reset_helper = r"""
  boolean restoringTripState = false;
  boolean tripRestoredOnce = false;
  boolean tabletLayoutInitialized = false;
  boolean layoutListenerAttached = false;
  boolean notifPromptShownThisSession = false;
  boolean simMotionActive = false;
  float simSpeedMps = 0f;
  android.os.Handler simMotionHandler = new android.os.Handler(android.os.Looper.getMainLooper());
  final Runnable simMotionTickRunnable = new Runnable() {
    @Override
    public void run() {
      if (!simMotionActive) return;
      float spd = Math.max(0.5f, simSpeedMps);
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
        int disp = Math.round(spd * 3.6f);
        if (!String.valueOf(disp).contentEquals(speedNum.getText())) {
          speedNum.setText(String.valueOf(disp));
        }
      }
      simMotionHandler.postDelayed(this, 500L);
    }
  };
  String lastPanelModeSignature = "";
  long lastTripSaveMs = 0L;
  long lastMediaTuneMs = 0L;

  void applyTestCarSpeed(float mps, boolean enableMotion) {
    simMotionActive = enableMotion && mps > 0.2f;
    simSpeedMps = simMotionActive ? mps : 0f;
    simMotionHandler.removeCallbacks(simMotionTickRunnable);
    lastMps = simMotionActive ? mps : 0f;
    updateCarMotion(lastMps);
    if (speedNum != null) {
      speedNum.setText(String.valueOf(Math.round(lastMps * 3.6f)));
    }
    if (simMotionActive) {
      simMotionHandler.postDelayed(simMotionTickRunnable, 500L);
    }
  }

  void releaseTestWeatherToLive() {
    testWeatherOverride = false;
    testWeatherSetMs = 0L;
    cachedWeatherSub = "";
    cachedWeatherVal = "";
    try {
      getSharedPreferences("weather_cache", MODE_PRIVATE).edit().clear().apply();
    } catch (Exception ignored) {}
    normalizingWeatherText = true;
    try {
      if (wSub != null) wSub.setText(R.string.weather_searching);
      if (wVal != null) wVal.setText("--°");
      if (weatherAlertView != null) {
        weatherAlertView.setText("");
        weatherAlertView.setVisibility(View.GONE);
      }
    } finally {
      normalizingWeatherText = false;
    }
    if (roadView != null) {
      roadView.setFrostyRoad(false);
      roadView.setWeatherMode(RoadMotionView.FX_NONE);
      roadView.invalidate();
    }
    try {
      java.lang.reflect.Field fLast = Home.class.getDeclaredField("lastWeatherAt");
      fLast.setAccessible(true);
      if (fLast.getType() == long.class) fLast.setLong(this, 0L);
      else if (fLast.getType() == double.class) fLast.setDouble(this, 0.0);
    } catch (Exception ignored) {}
    for (String mname : new String[]{"maybeWeather", "fetchWeather", "updateWeather", "refreshWeather"}) {
      try {
        java.lang.reflect.Method m = Home.class.getDeclaredMethod(mname);
        m.setAccessible(true);
        m.invoke(this);
        break;
      } catch (Exception ignored) {}
    }
  }

  void applyTestWeather(String condLabel, String tempText, int fxMode, boolean icy) {
    testWeatherOverride = true;
    testWeatherSetMs = SystemClock.uptimeMillis();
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
    if (weatherAlertView != null) {
      if (icy) {
        weatherAlertView.setText("DİKKAT BUZLANMA OLABİLİR");
        weatherAlertView.setTextColor(0xFFFDE047);
        weatherAlertView.setVisibility(View.VISIBLE);
      } else {
        weatherAlertView.setText("");
        weatherAlertView.setVisibility(View.GONE);
      }
    }
    if (winterCardView != null) {
      winterCardView.invalidate();
    }
  }

  void openSimulationTestMenu() {
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(true);
    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(20), dp(14), dp(20), dp(14));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));

    final AlertDialog[] dlgRef = new AlertDialog[1];

    TextView hSpeed = new TextView(this);
    hSpeed.setText("🚗 ARAÇ HAREKET TESTİ");
    hSpeed.setTextColor(0xFF38BDF8);
    hSpeed.setTextSize(13);
    hSpeed.setTypeface(hSpeed.getTypeface(), android.graphics.Typeface.BOLD);
    box.addView(hSpeed);

    LinearLayout rowSpeed = new LinearLayout(this);
    rowSpeed.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rsLp = new LinearLayout.LayoutParams(-1, -2);
    rsLp.topMargin = dp(8);
    rowSpeed.addView(makeNavChipBtn("🛑 Dur (0)", 0xFF334155, v -> {
      applyTestCarSpeed(0f, false);
      Toast.makeText(this, "Araç durduruldu (0 km/h)", Toast.LENGTH_SHORT).show();
    }), new LinearLayout.LayoutParams(0, dp(48), 1));

    TextView b45 = makeNavChipBtn("▶ 45 km/h", 0xFF0369A1, v -> {
      applyTestCarSpeed(12.5f, true);
      Toast.makeText(this, "45 km/h hareket başlatıldı", Toast.LENGTH_SHORT).show();
    });
    LinearLayout.LayoutParams b45Lp = new LinearLayout.LayoutParams(0, dp(48), 1);
    b45Lp.leftMargin = dp(8);
    rowSpeed.addView(b45, b45Lp);

    TextView b110 = makeNavChipBtn("⚡ 110 km/h", 0xFF1D4ED8, v -> {
      applyTestCarSpeed(30.5f, true);
      Toast.makeText(this, "110 km/h hız simülasyonu aktif", Toast.LENGTH_SHORT).show();
    });
    LinearLayout.LayoutParams b110Lp = new LinearLayout.LayoutParams(0, dp(48), 1);
    b110Lp.leftMargin = dp(8);
    rowSpeed.addView(b110, b110Lp);
    box.addView(rowSpeed, rsLp);

    TextView hWeather = new TextView(this);
    hWeather.setText("⛅ HAVA DURUMU SEÇİMİ");
    hWeather.setTextColor(0xFFFDE047);
    hWeather.setTextSize(13);
    hWeather.setTypeface(hWeather.getTypeface(), android.graphics.Typeface.BOLD);
    LinearLayout.LayoutParams hwLp = new LinearLayout.LayoutParams(-2, -2);
    hwLp.topMargin = dp(16);
    box.addView(hWeather, hwLp);

    LinearLayout rowW1 = new LinearLayout(this);
    rowW1.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rw1Lp = new LinearLayout.LayoutParams(-1, -2);
    rw1Lp.topMargin = dp(8);
    rowW1.addView(makeNavChipBtn("❄️ Karlı (-1°)", 0xFF0284C7, v ->
        applyTestWeather("Karlı", "-1°", RoadMotionView.FX_SNOW, true)), new LinearLayout.LayoutParams(0, dp(48), 1));

    TextView bRain = makeNavChipBtn("🌧️ Yağmurlu (2°)", 0xFF1E3A8A, v ->
        applyTestWeather("Yağmurlu", "2°", RoadMotionView.FX_RAIN, false));
    LinearLayout.LayoutParams brLp = new LinearLayout.LayoutParams(0, dp(48), 1);
    brLp.leftMargin = dp(8);
    rowW1.addView(bRain, brLp);

    TextView bFog = makeNavChipBtn("🌫️ Sisli (0°)", 0xFF475569, v ->
        applyTestWeather("Sisli", "0°", RoadMotionView.FX_FOG, true));
    LinearLayout.LayoutParams bfLp = new LinearLayout.LayoutParams(0, dp(48), 1);
    bfLp.leftMargin = dp(8);
    rowW1.addView(bFog, bfLp);
    box.addView(rowW1, rw1Lp);

    LinearLayout rowW2 = new LinearLayout(this);
    rowW2.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rw2Lp = new LinearLayout.LayoutParams(-1, -2);
    rw2Lp.topMargin = dp(8);
    rowW2.addView(makeNavChipBtn("⛅ Parçalı (6°)", 0xFF334155, v ->
        applyTestWeather("Parçalı Bulutlu", "6°", RoadMotionView.FX_NONE, false)), new LinearLayout.LayoutParams(0, dp(48), 1));

    TextView bSun = makeNavChipBtn("☀️ Açık (12°)", 0xFFB45309, v ->
        applyTestWeather("Açık", "12°", RoadMotionView.FX_NONE, false));
    LinearLayout.LayoutParams bsLp = new LinearLayout.LayoutParams(0, dp(48), 1);
    bsLp.leftMargin = dp(8);
    rowW2.addView(bSun, bsLp);

    TextView bLive = makeNavChipBtn("🌐 Gerçek Hava", 0xFF065F46, v -> {
      releaseTestWeatherToLive();
      Toast.makeText(this, "Gerçek hava durumu yenileniyor", Toast.LENGTH_SHORT).show();
    });
    LinearLayout.LayoutParams blLp = new LinearLayout.LayoutParams(0, dp(48), 1);
    blLp.leftMargin = dp(8);
    rowW2.addView(bLive, blLp);
    box.addView(rowW2, rw2Lp);

    TextView bClose = makeNavChipBtn("✕ Kapat", 0xFF991B1B, v -> {
      if (dlgRef[0] != null) dlgRef[0].dismiss();
    });
    LinearLayout.LayoutParams bcLp = new LinearLayout.LayoutParams(-1, dp(44));
    bcLp.topMargin = dp(10);
    box.addView(bClose, bcLp);

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Sürüş & Hava Test Menüsü")
        .setView(scroller)
        .create();
    dlgRef[0] = dlg;
    dlg.setOnDismissListener(x -> immersive());
    dlg.show();
  }

  boolean isNotificationListenerEnabledNow() {
    try {
      String flat = android.provider.Settings.Secure.getString(
          getContentResolver(), "enabled_notification_listeners");
      if (flat == null || flat.isEmpty()) return false;
      String pkg = getPackageName();
      for (String name : flat.split(":")) {
        android.content.ComponentName cn = android.content.ComponentName.unflattenFromString(name);
        if (cn != null && cn.getPackageName().equals(pkg)) {
          return true;
        }
        if (name != null && name.contains(pkg)) {
          return true;
        }
      }
    } catch (Exception ignored) {}
    return false;
  }

  void openNotificationListenerSettingsSafe() {
    try {
      Intent i = new Intent(android.provider.Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS);
      i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
      startActivity(i);
    } catch (Exception e) {
      try {
        Intent fallback = new Intent(android.provider.Settings.ACTION_SETTINGS);
        fallback.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        startActivity(fallback);
      } catch (Exception ignored) {}
    }
  }

  void promptNotificationAccessOnFirstLaunchIfNeeded() {
    if (notifPromptShownThisSession) return;
    if (isNotificationListenerEnabledNow()) return;
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    if (sp.getBoolean("notif_access_prompted_v1", false)) return;
    notifPromptShownThisSession = true;
    sp.edit().putBoolean("notif_access_prompted_v1", true).apply();

    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Bildirim Erişimi İzni")
        .setMessage("Çalan şarkı bilgisini ve medya kontrollerini ekranda gösterebilmek için Bildirim Erişimi izni gereklidir. Şimdi açmak ister misin?")
        .setPositiveButton("İzni Aç", (dlg, which) -> openNotificationListenerSettingsSafe())
        .setNegativeButton("Sonra", null)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();
  }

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
    for (String fname : new String[]{"tripDist", "tripMeters", "tripKm", "distanceM", "distMeters"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        double d = (f.getType() == double.class) ? f.getDouble(this)
            : (f.getType() == float.class) ? f.getFloat(this) : 0.0;
        if (d > 0.0) ed.putString("f_" + fname, String.valueOf(d));
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"maxSpeedMps", "topSpeedMps", "topSpeedKmh", "maxSpeedKmh"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        float fl = (f.getType() == float.class) ? f.getFloat(this)
            : (f.getType() == double.class) ? (float) f.getDouble(this) : 0f;
        if (fl > 0f) ed.putString("f_" + fname, String.valueOf(fl));
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"driveMs", "movingMs", "tripMs", "elapsedMs"}) {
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
      for (String fname : new String[]{"tripDist", "tripMeters", "tripKm", "distanceM", "distMeters"}) {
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
      for (String fname : new String[]{"maxSpeedMps", "topSpeedMps", "topSpeedKmh", "maxSpeedKmh"}) {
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
      for (String fname : new String[]{"driveMs", "movingMs", "tripMs", "elapsedMs"}) {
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

  void zeroTripFieldsAndViews(ViewGroup rootGroup) {
    applyTestCarSpeed(0f, false);
    saveTripStateToPrefs(true);
    try {
      getSharedPreferences("home", MODE_PRIVATE).edit()
          .remove("trip_dist").remove("trip_meters").remove("trip_km")
          .remove("top_speed").remove("max_speed").remove("drive_ms")
          .remove("trip_start_ms").apply();
    } catch (Exception ignored) {}

    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()) {
      try {
        f.setAccessible(true);
        String n = f.getName().toLowerCase(java.util.Locale.ROOT);
        if (n.contains("trip") || n.contains("topspeed") || n.contains("maxspeed")
            || n.contains("drivems") || n.contains("movingms") || n.contains("elapsed")) {
          if (n.contains("start")) {
            if (f.getType() == long.class) f.setLong(this, System.currentTimeMillis());
          } else if (f.getType() == double.class) {
            f.setDouble(this, 0.0);
          } else if (f.getType() == float.class) {
            f.setFloat(this, 0f);
          } else if (f.getType() == long.class) {
            f.setLong(this, 0L);
          } else if (f.getType() == int.class) {
            f.setInt(this, 0);
          }
        }
      } catch (Exception ignored) {}
    }

    for (String mname : new String[]{"resetTrip", "resetStats", "clearTrip", "showTrip", "showSpeed", "updateTrip"}) {
      try {
        java.lang.reflect.Method m = Home.class.getDeclaredMethod(mname);
        m.setAccessible(true);
        m.invoke(this);
      } catch (Exception ignored) {}
    }

    if (rootGroup != null) {
      zeroTripTextsRecursive(rootGroup);
    }
  }

  void zeroTripTextsRecursive(ViewGroup vg) {
    for (int i = 0; i < vg.getChildCount(); i++) {
      View ch = vg.getChildAt(i);
      if (ch instanceof TextView) {
        TextView tv = (TextView) ch;
        CharSequence cs = tv.getText();
        String s = cs == null ? "" : cs.toString().trim();
        if (s.startsWith("Başlangıç:")) {
          String hhmm = new java.text.SimpleDateFormat("HH:mm", java.util.Locale.getDefault())
              .format(new java.util.Date());
          tv.setText("Başlangıç: " + hhmm);
        } else if (s.matches("(?i)^\\d+(?:[.,]\\d+)?\\s*km(?:/h)?$")) {
          tv.setText(s.toLowerCase(java.util.Locale.ROOT).endsWith("/h") ? "0 km/h" : "0 km");
        } else if (s.matches("(?i)^\\d+(?:[.,]\\d+)?\\s*min$")) {
          tv.setText("0 min");
        } else if (s.matches("(?i)^\\d+(?:[.,]\\d+)?\\s*mph$")) {
          tv.setText("0 mph");
        }
      } else if (ch instanceof ViewGroup) {
        zeroTripTextsRecursive((ViewGroup) ch);
      }
    }
  }

  void confirmResetTripStats() {
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(R.string.vehicle_data)
        .setMessage("Yolculuk, sürüş ve en yüksek hız verileri sıfırlansın mı?")
        .setPositiveButton("Sıfırla", (dlg, which) -> {
          View content = findViewById(android.R.id.content);
          ViewGroup vg = (content instanceof ViewGroup) ? (ViewGroup) content : null;
          zeroTripFieldsAndViews(vg);
          Toast.makeText(this, "Yolculuk verileri sıfırlandı", Toast.LENGTH_SHORT).show();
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

  View buildTestMenuBtn() {
    TextView btn = new TextView(this);
    btn.setText("🧪 Test");
    btn.setTextColor(0xFFFFFFFF);
    btn.setTextSize(12);
    btn.setTypeface(btn.getTypeface(), android.graphics.Typeface.BOLD);
    btn.setGravity(Gravity.CENTER);
    btn.setMinHeight(dp(36));
    btn.setPadding(dp(12), dp(6), dp(12), dp(6));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xAA0369A1);
    bg.setCornerRadius(dp(12));
    btn.setBackground(bg);
    press(btn);
    btn.setOnClickListener(v -> openSimulationTestMenu());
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
            View tb = buildTestMenuBtn();
            tb.setTag("test_menu_next_reset");
            if (parent instanceof LinearLayout) {
              int idx = parent.indexOfChild(ch);
              LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
              lp.rightMargin = dp(8);
              parent.addView(b, Math.max(0, idx), lp);
              LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-2, -2);
              tlp.rightMargin = dp(8);
              parent.addView(tb, Math.max(0, idx + 1), tlp);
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

  TextView musicModeHeaderTv;
  TextView musicAppPickerBtnTv;
  TextView musicAppBadgeTv;
  ImageView musicCoverArtIv;
  ViewGroup activeMediaCardRoot;
  boolean hasActiveTrackInfo = false;
  String lastBadgeKey = "";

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
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String pkg = sp.getString("music_app_pkg", null);
    String act = sp.getString("music_app_act", null);
    if (!forcePicker && pkg != null && !pkg.isEmpty() && open(pkg, act)) {
      return;
    }
    openMusicAppPicker();
  }

  void refreshMusicAppBadge() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    if (musicModeHeaderTv != null) {
      musicModeHeaderTv.setText("MÜZİK");
    }
    String mPkg = sp.getString("music_app_pkg", null);
    String mAct = sp.getString("music_app_act", null);
    String mLabel = sp.getString("music_app_label", null);
    String curKey = (mPkg == null ? "" : mPkg) + "|" + (mLabel == null ? "" : mLabel);

    PackageManager pm = getPackageManager();
    String appName = mLabel;
    Drawable ic = null;
    if (mPkg != null && !mPkg.isEmpty()) {
      try {
        android.content.pm.ApplicationInfo ai = pm.getApplicationInfo(mPkg, 0);
        if (appName == null || appName.isEmpty()) appName = String.valueOf(pm.getApplicationLabel(ai));
        ic = pm.getApplicationIcon(ai);
      } catch (Exception ignored) {}
    }

    if (curKey.equals(lastBadgeKey)) {
      return;
    }
    lastBadgeKey = curKey;

    if (mPkg != null && !mPkg.isEmpty()) {
      syncMusicAppIntoNativeSlot(mPkg, mAct, mLabel);
    }

    if (musicAppBadgeTv != null) {
      musicAppBadgeTv.setText(appName != null && !appName.isEmpty() ? appName : "Uygulama seçilmedi");
      musicAppBadgeTv.setTextColor(appName != null && !appName.isEmpty() ? 0xFF38BDF8 : 0xFF94A3B8);
      musicAppBadgeTv.setVisibility(View.VISIBLE);
    }

    if (musicAppPickerBtnTv != null) {
      if (appName != null && !appName.isEmpty()) {
        String shortName = appName.length() > 11 ? appName.substring(0, 10) + "…" : appName;
        musicAppPickerBtnTv.setText(shortName + " ▾");
      } else {
        musicAppPickerBtnTv.setText("Uygulama Seç ▾");
      }
      musicAppPickerBtnTv.setVisibility(View.VISIBLE);
      musicAppPickerBtnTv.bringToFront();
    }

    if (musicCoverArtIv != null && ic != null && !hasActiveTrackInfo && musicCoverArtIv.getDrawable() == null) {
      musicCoverArtIv.clearColorFilter();
      musicCoverArtIv.setPadding(dp(14), dp(14), dp(14), dp(14));
      musicCoverArtIv.setScaleType(ImageView.ScaleType.FIT_CENTER);
      musicCoverArtIv.setImageDrawable(ic);
      musicCoverArtIv.setVisibility(View.VISIBLE);
      musicCoverArtIv.setAlpha(1f);
    }
  }

  void openMusicAppPicker() {
    PackageManager pm = getPackageManager();
    Intent mainLauncher = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
    List<ResolveInfo> all = pm.queryIntentActivities(mainLauncher, 0);
    final List<ResolveInfo> apps = new ArrayList<>();
    final java.util.Set<String> seenPkgs = new java.util.HashSet<>();
    for (ResolveInfo r : all) {
      String pkg = r.activityInfo.packageName;
      if (!pkg.equals(getPackageName()) && seenPkgs.add(pkg)) {
        apps.add(r);
      }
    }
    Collections.sort(apps, (a, b) ->
        String.valueOf(a.loadLabel(pm)).compareToIgnoreCase(String.valueOf(b.loadLabel(pm))));

    String[] labels = new String[apps.size()];
    for (int i = 0; i < apps.size(); i++) {
      labels[i] = String.valueOf(apps.get(i).loadLabel(pm));
    }

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Müzik / Medya Uygulaması Seç")
        .setItems(labels, (d, which) -> {
          ResolveInfo chosen = apps.get(which);
          String chosenLabel = String.valueOf(chosen.loadLabel(pm));
          lastBadgeKey = "";
          getSharedPreferences("home", MODE_PRIVATE).edit()
              .putString("music_app_pkg", chosen.activityInfo.packageName)
              .putString("music_app_act", chosen.activityInfo.name)
              .putString("music_app_label", chosenLabel)
              .apply();
          if (musicCoverArtIv != null) {
            musicCoverArtIv.setImageDrawable(null);
          }
          refreshMusicAppBadge();
          open(chosen.activityInfo.packageName, chosen.activityInfo.name);
        })
        .setNeutralButton("Seçimi Temizle", (d, which) -> {
          lastBadgeKey = "";
          getSharedPreferences("home", MODE_PRIVATE).edit()
              .remove("music_app_pkg")
              .remove("music_app_act")
              .remove("music_app_label")
              .apply();
          if (musicCoverArtIv != null) {
            musicCoverArtIv.setImageDrawable(null);
          }
          refreshMusicAppBadge();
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
          || cur == musicAppPickerBtnTv) return true;
      if (cur instanceof android.view.ViewGroup) {
        android.view.ViewGroup vg = (android.view.ViewGroup) cur;
        for (int i = 0; i < vg.getChildCount(); i++) {
          View c = vg.getChildAt(i);
          if (c instanceof TextView) {
            CharSequence cs = ((TextView) c).getText();
            String s = cs == null ? "" : cs.toString().trim().toUpperCase(java.util.Locale.ROOT);
            if (s.startsWith("MÜZİK") || s.startsWith("RADYO") || s.startsWith("WIDGET")
                || s.contains("ÇALIYOR") || s.contains("DURAKLATILDI") || s.contains("SON ÇALAN")
                || isTransportControlText(((TextView) c).getText() == null ? "" : ((TextView) c).getText().toString().trim())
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

  boolean bindMusicPickerIfCandidate(View v) {
    if (v == null || isInsideSideDock(v) || !isInsideMusicCardArea(v)) return false;
    if (v == musicAppPickerBtnTv) {
      v.setOnClickListener(view -> openMusicAppPicker());
      v.setOnLongClickListener(view -> { openMusicAppPicker(); return true; });
      return true;
    }
    if (v instanceof android.widget.SeekBar) return false;
    v.setOnClickListener(view -> {
      if (!isNotificationListenerEnabledNow() && !hasActiveTrackInfo) {
        openNotificationListenerSettingsSafe();
        return;
      }
      openSelectedOrPickMusicApp(false);
    });
    v.setOnLongClickListener(view -> { openMusicAppPicker(); return true; });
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
    if (quick != null && quick.getParent() instanceof LinearLayout) {
      LinearLayout rightCol = (LinearLayout) quick.getParent();
      for (int i = 0; i < rightCol.getChildCount(); i++) {
        View child = rightCol.getChildAt(i);
        if (child != quick && child != winterCardView && child instanceof ViewGroup && child.getHeight() > dp(120)) {
          return (ViewGroup) child;
        }
      }
    }
    View cur = fromView;
    while (cur != null && cur != quick && cur != winterCardView) {
      if (cur instanceof ViewGroup && cur.getParent() instanceof LinearLayout && cur.getParent() != quick) {
        ViewGroup vg = (ViewGroup) cur;
        if (vg.getHeight() > dp(120) && vg.getHeight() < dp(460)) {
          return vg;
        }
      }
      android.view.ViewParent vp = cur.getParent();
      cur = (vp instanceof View) ? (View) vp : null;
    }
    return null;
  }

  void ensureMediaCardTopControls(View anyMediaChild) {
    if (musicAppPickerBtnTv == null) {
      musicAppPickerBtnTv = new TextView(this);
      musicAppPickerBtnTv.setText("Uygulama Seç ▾");
      musicAppPickerBtnTv.setTextColor(0xFFFFFFFF);
      musicAppPickerBtnTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 11f);
      musicAppPickerBtnTv.setTypeface(musicAppPickerBtnTv.getTypeface(), android.graphics.Typeface.BOLD);
      musicAppPickerBtnTv.setGravity(Gravity.CENTER);
      musicAppPickerBtnTv.setSingleLine(true);
      musicAppPickerBtnTv.setElevation(dp(12));
      musicAppPickerBtnTv.setPadding(dp(10), dp(4), dp(10), dp(4));
      GradientDrawable pbg = new GradientDrawable();
      pbg.setColor(0xDD0F172A);
      pbg.setCornerRadius(dp(10));
      pbg.setStroke(dp(1), 0xAA38BDF8);
      musicAppPickerBtnTv.setBackground(pbg);
      press(musicAppPickerBtnTv);
      musicAppPickerBtnTv.setOnClickListener(view -> openMusicAppPicker());
      musicAppPickerBtnTv.setOnLongClickListener(view -> { openMusicAppPicker(); return true; });
    }

    ViewGroup cardRoot = findMediaCardRoot(anyMediaChild);
    if (cardRoot != null) {
      activeMediaCardRoot = cardRoot;
      if (musicAppPickerBtnTv.getParent() != cardRoot) {
        if (musicAppPickerBtnTv.getParent() instanceof ViewGroup) {
          ((ViewGroup) musicAppPickerBtnTv.getParent()).removeView(musicAppPickerBtnTv);
        }
        if (cardRoot instanceof FrameLayout) {
          FrameLayout.LayoutParams btnLp = new FrameLayout.LayoutParams(-2, -2);
          btnLp.gravity = Gravity.TOP | Gravity.END;
          btnLp.topMargin = dp(8);
          btnLp.rightMargin = dp(10);
          cardRoot.addView(musicAppPickerBtnTv, btnLp);
        } else if (cardRoot instanceof LinearLayout) {
          LinearLayout llCard = (LinearLayout) cardRoot;
          LinearLayout.LayoutParams btnLp = new LinearLayout.LayoutParams(-2, -2);
          btnLp.gravity = Gravity.END;
          btnLp.topMargin = dp(6);
          btnLp.rightMargin = dp(10);
          llCard.addView(musicAppPickerBtnTv, 0, btnLp);
        } else {
          cardRoot.addView(musicAppPickerBtnTv, new ViewGroup.LayoutParams(-2, -2));
        }
      }
      musicAppPickerBtnTv.setVisibility(View.VISIBLE);
      musicAppPickerBtnTv.bringToFront();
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
      if (isInsideSideDock(ch)) continue;
      if (ch instanceof TextView && ch != musicAppBadgeTv && ch != musicModeHeaderTv && ch != musicAppPickerBtnTv) {
        CharSequence cs = ((TextView) ch).getText();
        String s = cs == null ? "" : cs.toString().trim();
        if (!s.isEmpty() && !s.equalsIgnoreCase("MÜZİK") && !s.equalsIgnoreCase("RADYO") && !s.equalsIgnoreCase("WIDGET")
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
      if (isInsideSideDock(ch)) continue;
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
          tv.setOnLongClickListener(view -> { openMusicAppPicker(); return true; });
        } else if (up.startsWith("MÜZİK") || up.startsWith("RADYO") || up.startsWith("WIDGET") || up.contains("ÇALIYOR") || up.contains("DURAKLATILDI")) {
          ensureMediaCardTopControls(tv);
          if (tv.getParent() instanceof ViewGroup) {
            ViewGroup p = (ViewGroup) tv.getParent();
            if (musicModeHeaderTv == null && (up.startsWith("MÜZİK") || up.startsWith("RADYO") || up.startsWith("WIDGET"))) {
              musicModeHeaderTv = tv;
              musicModeHeaderTv.setText("MÜZİK");
              musicModeHeaderTv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 12f);
              musicModeHeaderTv.setTypeface(musicModeHeaderTv.getTypeface(), android.graphics.Typeface.BOLD);
              musicModeHeaderTv.setTextColor(0xFFE2E8F0);
            }
            if (musicAppBadgeTv == null && (up.startsWith("MÜZİK") || up.startsWith("RADYO") || up.startsWith("WIDGET"))) {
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
          if (hasActiveTrackInfo && iv.getDrawable() != null) {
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
    ensureMediaCardTopControls(rootGroup);
    refreshMusicAppBadge();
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
        if (musicAppPickerBtnTv != null) {
          musicAppPickerBtnTv.setVisibility(View.VISIBLE);
          musicAppPickerBtnTv.bringToFront();
        }
      });
    }
  }

  void applyTabletLayoutPolish() {
    ensureGlobalLayoutGuard();
    restoreTripStateFromPrefs();
    restoreWeatherSnapshotIfNeeded();
    if (wSub != null) {
      syncWeatherFxFromLabel(wSub.getText());
    } else {
      refreshIcingAlertStatus();
    }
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
      ui.postDelayed(this::promptNotificationAccessOnFirstLaunchIfNeeded, 900L);
      return;
    }

    if (quick != null && (quick.getHeight() > dp(70) || quick.getHeight() < dp(60))) {
      enforceCompactQuickAndExpandedMedia();
    }

    long now = SystemClock.uptimeMillis();
    if (now - lastMediaTuneMs >= 1500L) {
      lastMediaTuneMs = now;
      View content = findViewById(android.R.id.content);
      if (content instanceof android.view.ViewGroup) {
        tuneTabletMediaControls((android.view.ViewGroup) content);
      }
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
        nav_block = r"""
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
    } catch (Exception ignored) { return null; }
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
        if (val != null && !val.toString().trim().isEmpty()) return val.toString().trim();
      } catch (Exception ignored) {}
    }
    return "Evim";
  }

  void saveHomeLocation(GeoPoint pt, String label) {
    if (pt == null) return;
    String clean = (label == null || label.trim().isEmpty()) ? "Evim" : label.trim();
    getSharedPreferences("home", MODE_PRIVATE).edit()
        .putBoolean("home_saved", true).putString("home_lat", String.valueOf(pt.getLatitude()))
        .putString("home_lon", String.valueOf(pt.getLongitude())).putString("home_label", clean).apply();
    Toast.makeText(this, "Evim kaydedildi: " + clean, Toast.LENGTH_SHORT).show();
  }

  void saveCurrentLocationAsHome() {
    GeoPoint pt = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (pt == null) { Toast.makeText(this, "Konum henüz alınamadı", Toast.LENGTH_SHORT).show(); return; }
    saveHomeLocation(pt, resolveCurrentStreetOrDefault());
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
    lastNavSpoken = msg; lastNavVoiceMs = now;
    ensureNavTts();
    if (navTts != null && navTtsReady) {
      try { navTts.speak(msg, android.speech.tts.TextToSpeech.QUEUE_FLUSH, null, "nav_step"); } catch (Exception ignored) {}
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
    navBannerTv.setTextColor(0xFFFFFFFF); navBannerTv.setTextSize(15);
    navBannerTv.setTypeface(navBannerTv.getTypeface(), android.graphics.Typeface.BOLD);
    navBannerTv.setPadding(dp(18), dp(12), dp(18), dp(12)); navBannerTv.setVisibility(View.GONE);
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xE60F172A); bg.setCornerRadius(dp(16)); bg.setStroke(dp(1), 0xFF38BDF8);
    navBannerTv.setBackground(bg); navBannerTv.setElevation(dp(8));
    FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-2, -2);
    lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL; lp.topMargin = dp(12);
    parent.addView(navBannerTv, lp);
    navBannerTv.setOnClickListener(v -> { if (!navSteps.isEmpty() && navStepIdx < navSteps.size()) speakNav(navSteps.get(navStepIdx).instruction, true); });
    navBannerTv.setOnLongClickListener(v -> { clearNavRoute(); Toast.makeText(this, "Rota kapatıldı", Toast.LENGTH_SHORT).show(); return true; });
  }

  void updateLiveNavGuidance() {
    if (navSteps.isEmpty() || navTargetPt == null) return;
    ensureNavBanner();
    GeoPoint cur = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (cur == null) return;
    while (navStepIdx < navSteps.size() - 1 && cur.distanceToAsDouble(navSteps.get(navStepIdx).loc) < 28.0) navStepIdx++;
    NavStep step = navSteps.get(Math.min(navStepIdx, navSteps.size() - 1));
    double distM = cur.distanceToAsDouble(step.loc);
    double remKm = cur.distanceToAsDouble(navTargetPt) / 1000.0;
    String distStr = distM >= 1000 ? String.format(java.util.Locale.getDefault(), "%.1f km", distM / 1000.0)
        : String.format(java.util.Locale.getDefault(), "%.0f m", Math.max(10.0, distM));
    if (navBannerTv != null) {
      navBannerTv.setVisibility(View.VISIBLE);
      navBannerTv.setText(String.format(java.util.Locale.getDefault(), "%s • %s sonra  |  Hedef: %.1f km", step.instruction, distStr, remKm));
    }
    if (distM < 130.0 && !step.announcedNear) {
      step.announcedNear = true;
      speakNav((distM > 25.0 ? (Math.round(distM / 10.0) * 10) + " metre sonra " : "") + step.instruction, false);
    }
    if (cur.distanceToAsDouble(navTargetPt) < 35.0) { speakNav("Hedefe ulaştınız", true); clearNavRoute(); }
  }

  void clearNavRoute() {
    navTargetPt = null; navTargetLabel = ""; navSteps.clear(); navStepIdx = 0;
    if (map != null && navRouteLine != null) { map.getOverlays().remove(navRouteLine); navRouteLine = null; map.invalidate(); }
    if (navBannerTv != null) navBannerTv.setVisibility(View.GONE);
  }

  void openExternalNav(String queryText, GeoPoint pt) {
    String uriStr = pt != null ? ("google.navigation:q=" + pt.getLatitude() + "," + pt.getLongitude())
        : ("geo:0,0?q=" + android.net.Uri.encode(queryText));
    start(Intent.createChooser(new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(uriStr)), "Navigasyon Seç"));
  }

  void startVoicePlaceInput(final EditText targetEdit) {
    activeNavInput = targetEdit;
    try {
      Intent intent = new Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL, android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE, "tr-TR");
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_PROMPT, "Nereye gitmek istiyorsun?");
      startActivityForResult(intent, 9401);
    } catch (Exception e) { Toast.makeText(this, "Sesli arama bu cihazda bulunamadı", Toast.LENGTH_SHORT).show(); }
  }

  java.util.List<PlaceCandidate> searchPlacesNominatim(String query, GeoPoint refPt) {
    java.util.List<PlaceCandidate> out = new java.util.ArrayList<>();
    try {
      String bias = "";
      if (refPt != null) {
        double dLat = 0.75, dLon = 0.95;
        bias = String.format(java.util.Locale.US, "&viewbox=%.4f,%.4f,%.4f,%.4f",
            refPt.getLongitude() - dLon, refPt.getLatitude() + dLat, refPt.getLongitude() + dLon, refPt.getLatitude() - dLat);
      }
      String u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&addressdetails=1&accept-language=tr"
          + bias + "&q=" + java.net.URLEncoder.encode(query, "UTF-8");
      java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
      c.setRequestProperty("User-Agent", USER_AGENT); c.setConnectTimeout(7000); c.setReadTimeout(7000);
      String body;
      try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")) { body = sc.hasNext() ? sc.next() : "[]"; }
      org.json.JSONArray arr = new org.json.JSONArray(body);
      for (int i = 0; i < arr.length(); i++) {
        JSONObject o = arr.getJSONObject(i);
        GeoPoint gp = new GeoPoint(o.getDouble("lat"), o.getDouble("lon"));
        String disp = o.optString("display_name", query);
        String[] parts = disp.split(",");
        String title = parts.length > 0 ? parts[0].trim() : query;
        StringBuilder sub = new StringBuilder();
        for (int p = 1; p < Math.min(parts.length, 4); p++) { if (sub.length() > 0) sub.append(", "); sub.append(parts[p].trim()); }
        String lowerAll = disp.toLowerCase(java.util.Locale.ROOT);
        double score = -(refPt != null ? (refPt.distanceToAsDouble(gp) / 1000.0) : 999.0);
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
      double distKm = 0, durMin = 0;
      try {
        String urlStr = String.format(java.util.Locale.US,
            "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true",
            fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
        java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
        conn.setRequestProperty("User-Agent", USER_AGENT); conn.setConnectTimeout(7500); conn.setReadTimeout(7500);
        String body;
        try (InputStream in = conn.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")) { body = sc.hasNext() ? sc.next() : ""; }
        org.json.JSONArray routes = new JSONObject(body).optJSONArray("routes");
        if (routes != null && routes.length() > 0) {
          JSONObject r0 = routes.getJSONObject(0);
          distKm = r0.optDouble("distance", 0.0) / 1000.0; durMin = r0.optDouble("duration", 0.0) / 60.0;
          JSONObject geom = r0.optJSONObject("geometry");
          org.json.JSONArray coords = geom != null ? geom.optJSONArray("coordinates") : null;
          if (coords != null) for (int i = 0; i < coords.length(); i++) {
            org.json.JSONArray c = coords.getJSONArray(i); pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
          }
          org.json.JSONArray legs = r0.optJSONArray("legs");
          if (legs != null && legs.length() > 0) {
            org.json.JSONArray stArr = legs.getJSONObject(0).optJSONArray("steps");
            if (stArr != null) for (int s = 0; s < stArr.length(); s++) {
              JSONObject st = stArr.getJSONObject(s); JSONObject man = st.optJSONObject("maneuver");
              GeoPoint sPt = toPt;
              org.json.JSONArray locArr = man != null ? man.optJSONArray("location") : null;
              if (locArr != null && locArr.length() >= 2) sPt = new GeoPoint(locArr.getDouble(1), locArr.getDouble(0));
              steps.add(new NavStep(sPt, translateManeuverTr(man != null ? man.optString("type", "") : "", man != null ? man.optString("modifier", "") : "", st.optString("name", "")), st.optDouble("distance", 0.0)));
            }
          }
        }
      } catch (Exception ignored) {}
      final double fDist = distKm, fDur = durMin;
      ui.post(() -> {
        if (map == null) return;
        if (pts.isEmpty()) { Toast.makeText(this, "Rota alınamadı, harici navigasyona aktarılıyor...", Toast.LENGTH_SHORT).show(); openExternalNav(label, toPt); return; }
        navSteps.clear(); navSteps.addAll(steps); navStepIdx = 0; lastNavSpoken = "";
        if (navRouteLine != null) map.getOverlays().remove(navRouteLine);
        navRouteLine = new org.osmdroid.views.overlay.Polyline(); navRouteLine.setPoints(pts);
        navRouteLine.getOutlinePaint().setColor(0xFF38BDF8); navRouteLine.getOutlinePaint().setStrokeWidth(dp(7f));
        map.getOverlays().add(navRouteLine); following = false;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(60)); map.invalidate();
        updateLiveNavGuidance();
        speakNav(label + " rotası hazır. " + (!navSteps.isEmpty() ? navSteps.get(0).instruction : ""), true);
        Toast.makeText(this, String.format(java.util.Locale.getDefault(), "%s • %.1f km • %.0f dk", label, fDist, fDur), Toast.LENGTH_LONG).show();
      });
    }).start();
  }

  void showCandidatePicker(final String rawQuery, final GeoPoint startPt, final java.util.List<PlaceCandidate> items) {
    String[] labels = new String[items.size()];
    for (int i = 0; i < items.size(); i++) {
      PlaceCandidate c = items.get(i);
      labels[i] = String.format(java.util.Locale.getDefault(), "%s%s • %.0f km", c.title, c.subtitle.isEmpty() ? "" : (" (" + c.subtitle + ")"), c.pt.distanceToAsDouble(startPt) / 1000.0);
    }
    AlertDialog pickDlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Önerilen Yerler: " + rawQuery)
        .setItems(labels, (dlg, which) -> { PlaceCandidate chosen = items.get(which); navTargetPt = chosen.pt; navTargetLabel = chosen.title; fetchAndDrawOsrmRoute(startPt, chosen.pt, chosen.title); })
        .setPositiveButton("İlkini Evim Yap", (dlg, which) -> saveHomeLocation(items.get(0).pt, items.get(0).title))
        .setNeutralButton("Dış Navigasyon", (dlg, which) -> openExternalNav(rawQuery, null))
        .setNegativeButton(R.string.cancel, null).create();
    pickDlg.setOnDismissListener(x -> immersive()); pickDlg.show();
  }

  TextView makeNavChipBtn(String label, int bgColor, View.OnClickListener onClick) {
    TextView tv = new TextView(this); tv.setText(label); tv.setTextColor(0xFFFFFFFF); tv.setTextSize(15);
    tv.setTypeface(tv.getTypeface(), android.graphics.Typeface.BOLD); tv.setGravity(Gravity.CENTER);
    tv.setMinHeight(dp(54)); tv.setPadding(dp(14), dp(12), dp(14), dp(12));
    GradientDrawable bg = new GradientDrawable(); bg.setColor(bgColor); bg.setCornerRadius(dp(16));
    tv.setBackground(bg); press(tv); tv.setOnClickListener(onClick); return tv;
  }

  void openWhereToDialog() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    android.widget.ScrollView scroller = new android.widget.ScrollView(this); scroller.setFillViewport(true);
    LinearLayout box = new LinearLayout(this); box.setOrientation(LinearLayout.VERTICAL); box.setPadding(dp(22), dp(16), dp(22), dp(14));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));
    LinearLayout row = new LinearLayout(this); row.setOrientation(LinearLayout.HORIZONTAL); row.setGravity(Gravity.CENTER_VERTICAL);
    final EditText input = new EditText(this); input.setSingleLine(true); input.setTextSize(17); input.setMinHeight(dp(56));
    input.setPadding(dp(14), dp(10), dp(14), dp(10)); input.setHint("Yer ara veya adres gir..."); input.setText(sp.getString("last_nav_query", ""));
    row.addView(input, new LinearLayout.LayoutParams(0, -2, 1));
    TextView micBtn = makeNavChipBtn("🎤 Sesle", 0xFF1E293B, v -> startVoicePlaceInput(input));
    LinearLayout.LayoutParams micLp = new LinearLayout.LayoutParams(-2, dp(56)); micLp.leftMargin = dp(10);
    row.addView(micBtn, micLp); box.addView(row, new LinearLayout.LayoutParams(-1, -2));
    final AlertDialog[] dlgRef = new AlertDialog[1];
    GeoPoint savedHome = getSavedHomePoint();
    TextView goHomeBtn = makeNavChipBtn(savedHome != null ? ("🏠 Evim (" + getSavedHomeLabel() + ")") : "🏠 Evim (Kayıtlı Değil)",
        savedHome != null ? 0xFF0369A1 : 0xFF334155, v -> {
      GeoPoint hp = getSavedHomePoint();
      if (hp == null) { Toast.makeText(this, "Önce 'Burayı Evim Yap' veya 'Yazılanı Evim Yap' ile konum kaydet", Toast.LENGTH_LONG).show(); return; }
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      navTargetPt = hp; navTargetLabel = getSavedHomeLabel(); fetchAndDrawOsrmRoute(startPt, hp, navTargetLabel);
    });
    LinearLayout.LayoutParams ghLp = new LinearLayout.LayoutParams(-1, dp(56)); ghLp.topMargin = dp(12); box.addView(goHomeBtn, ghLp);
    LinearLayout homeSetRow = new LinearLayout(this); homeSetRow.setOrientation(LinearLayout.HORIZONTAL); homeSetRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams hsLp = new LinearLayout.LayoutParams(-1, -2); hsLp.topMargin = dp(10);
    homeSetRow.addView(makeNavChipBtn("📍 Burayı Evim Yap", 0xFF065F46, v -> { saveCurrentLocationAsHome(); goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")"); }), new LinearLayout.LayoutParams(0, dp(54), 1));
    TextView setQueryHomeBtn = makeNavChipBtn("⭐ Yazılanı Evim Yap", 0xFF7C2D12, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) { Toast.makeText(this, "Önce kutuya ev adresini yaz veya sesle söyle", Toast.LENGTH_SHORT).show(); return; }
      sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) { Toast.makeText(this, "Adres bulunamadı", Toast.LENGTH_SHORT).show(); return; }
          saveHomeLocation(cands.get(0).pt, cands.get(0).title); goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")");
        });
      }).start();
    });
    LinearLayout.LayoutParams sqLp = new LinearLayout.LayoutParams(0, dp(54), 1); sqLp.leftMargin = dp(10);
    homeSetRow.addView(setQueryHomeBtn, sqLp); box.addView(homeSetRow, hsLp);
    LinearLayout actionRow = new LinearLayout(this); actionRow.setOrientation(LinearLayout.HORIZONTAL); actionRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams arLp = new LinearLayout.LayoutParams(-1, -2); arLp.topMargin = dp(12);
    actionRow.addView(makeNavChipBtn("🔍 Ara / Öneriler", 0xFF2563EB, v -> {
      final String q = input.getText().toString().trim(); if (q.isEmpty()) return;
      if (dlgRef[0] != null) dlgRef[0].dismiss(); sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) { Toast.makeText(this, "İnternet yok veya yer bulunamadı; dış navigasyon açılıyor.", Toast.LENGTH_SHORT).show(); openExternalNav(q, null); return; }
          if (cands.size() == 1) { navTargetPt = cands.get(0).pt; navTargetLabel = cands.get(0).title; fetchAndDrawOsrmRoute(startPt, cands.get(0).pt, cands.get(0).title); }
          else showCandidatePicker(q, startPt, cands);
        });
      }).start();
    }), new LinearLayout.LayoutParams(0, dp(56), 1.25f));
    TextView extBtn = makeNavChipBtn("🧭 Dış Nav", 0xFF334155, v -> { String q = input.getText().toString().trim(); if (dlgRef[0] != null) dlgRef[0].dismiss(); sp.edit().putString("last_nav_query", q).apply(); openExternalNav(q, navTargetPt); });
    LinearLayout.LayoutParams extLp = new LinearLayout.LayoutParams(0, dp(56), 0.95f); extLp.leftMargin = dp(8);
    actionRow.addView(extBtn, extLp);
    TextView closeOrClearBtn = makeNavChipBtn(navRouteLine != null ? "🗑 Temizle" : "✕ Kapat", navRouteLine != null ? 0xFF991B1B : 0xFF475569, v -> { if (navRouteLine != null) clearNavRoute(); if (dlgRef[0] != null) dlgRef[0].dismiss(); });
    LinearLayout.LayoutParams clLp = new LinearLayout.LayoutParams(0, dp(56), 0.9f); clLp.leftMargin = dp(8);
    actionRow.addView(closeOrClearBtn, clLp);
    box.addView(actionRow, arLp);
    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle("Nereye Gitmek İstiyorsun?").setView(scroller).create();
    dlgRef[0] = dlg; dlg.setOnDismissListener(x -> immersive()); dlg.show();
    if (dlg.getWindow() != null) dlg.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
  }
"""
        last_brace = src.rfind("}")
        if last_brace != -1:
            src = src[:last_brace] + nav_block + "\n" + src[last_brace:]

    if "protected void onActivityResult(int requestCode, int resultCode, Intent data)" not in src and "protected void onDestroy()" in src:
        act_hooks = r"""
  @Override
  protected void onActivityResult(int requestCode, int resultCode, Intent data) {
    super.onActivityResult(requestCode, resultCode, data);
    if (requestCode == 9401 && resultCode == RESULT_OK && data != null) {
      java.util.ArrayList<String> res = data.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);
      if (res != null && !res.isEmpty()) {
        String spoken = res.get(0);
        if (activeNavInput != null) { activeNavInput.setText(spoken); activeNavInput.setSelection(spoken.length()); }
        getSharedPreferences("home", MODE_PRIVATE).edit().putString("last_nav_query", spoken).apply();
        GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
            : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : new GeoPoint(39.908, 30.004));
        new Thread(() -> {
          final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(spoken, startPt);
          ui.post(() -> {
            if (cands.isEmpty()) openExternalNav(spoken, null);
            else if (cands.size() == 1) { navTargetPt = cands.get(0).pt; navTargetLabel = cands.get(0).title; fetchAndDrawOsrmRoute(startPt, cands.get(0).pt, cands.get(0).title); }
            else showCandidatePicker(spoken, startPt, cands);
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

        road_motion = r"""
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
    final Paint buildingSilhouettePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint buildingWindowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint tailWakePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint centerDashPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint frostEdgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint sideYellowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint horizonSpeedPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint rainPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint snowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint fogPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Path roadPath = new Path();
    final Path frostLeftPath = new Path();
    final Path frostRightPath = new Path();
    final java.util.Random rng = new java.util.Random(42L);
    final float[] px = new float[52];
    final float[] py = new float[52];
    final float[] pSpeed = new float[52];
    final float[] pSize = new float[52];
    final float[] pPhase = new float[52];
    float phase = 0f, speedMps = 0f;
    int weatherMode = FX_NONE;
    boolean headlightGlow = false;
    boolean frostyRoad = false;
    long lastFrame = 0L;

    RoadMotionView(Context c) {
      super(c);
      setLayerType(View.LAYER_TYPE_NONE, null);
      roadFill.setStyle(Paint.Style.FILL);
      buildingSilhouettePaint.setStyle(Paint.Style.FILL);
      buildingSilhouettePaint.setColor(0xD8121126);
      buildingWindowPaint.setStyle(Paint.Style.FILL);
      buildingWindowPaint.setColor(0x38282552);
      tailWakePaint.setStyle(Paint.Style.FILL);
      centerDashPaint.setStyle(Paint.Style.STROKE);
      centerDashPaint.setStrokeCap(Paint.Cap.ROUND);
      frostEdgePaint.setStyle(Paint.Style.FILL);
      sideYellowPaint.setStyle(Paint.Style.STROKE);
      sideYellowPaint.setStrokeCap(Paint.Cap.ROUND);
      sideYellowPaint.setColor(0xFFFACC15);

      horizonSpeedPaint.setColor(0xFFF8FAFC);
      horizonSpeedPaint.setTextAlign(Paint.Align.CENTER);
      horizonSpeedPaint.setTypeface(android.graphics.Typeface.create("sans-serif-black", android.graphics.Typeface.BOLD));

      rainPaint.setColor(0x9CBFE9FF);
      rainPaint.setStyle(Paint.Style.STROKE);
      rainPaint.setStrokeCap(Paint.Cap.ROUND);

      snowPaint.setColor(0xEBFFFFFF);
      snowPaint.setStyle(Paint.Style.FILL);

      fogPaint.setStyle(Paint.Style.FILL);

      for (int i = 0; i < px.length; i++) {
        px[i] = rng.nextFloat();
        py[i] = rng.nextFloat();
        pSpeed[i] = 0.68f + rng.nextFloat() * 0.72f;
        pSize[i] = 0.65f + rng.nextFloat() * 0.7f;
        pPhase[i] = rng.nextFloat() * 6.2831853f;
      }
    }

    float roadPerspective(float t) {
      float c = Math.max(0f, Math.min(1f, t));
      return c * c * 0.64f + c * 0.36f;
    }

    float effectiveMotionSpeed() {
      return speedMps > 0.6f ? speedMps : 0f;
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

    void drawSubtleSideBuildings(Canvas cv, float cx, float topY, float botY, float topHalf, float botHalf, float scrollPhase) {
      float span = botY - topY;
      int slots = 5;
      float[] hRatio = {0.72f, 1.00f, 0.56f, 0.88f, 0.64f};
      float[] wRatio = {0.75f, 1.18f, 0.65f, 1.05f, 0.80f};
      for (int side : new int[]{-1, 1}) {
        for (int i = 0; i < slots; i++) {
          int kindIdx = (i + (side > 0 ? 2 : 0)) % 5;
          float tBase = ((i + scrollPhase) / (float) slots) % 1.0f;
          float p = roadPerspective(tBase);
          float yBase = topY + span * p;
          float roadEdgeX = cx + side * (topHalf * 0.96f + (botHalf * 0.96f - topHalf * 0.96f) * p);
          float outerLimitX = (side < 0) ? dp(6f) : (cv.getWidth() - dp(6f));
          float availW = Math.abs(roadEdgeX - outerLimitX);
          if (availW < dp(12f)) continue;

          float depth = 0.38f + p * 0.62f;
          float rawW = dp(24f + (kindIdx % 3) * 11f) * wRatio[kindIdx] * depth;
          float bW = Math.min(availW, Math.max(dp(12f), rawW));
          float bH = dp(26f + (kindIdx % 2) * 12f) * hRatio[kindIdx] * depth;
          float yTop = Math.max(topY - dp(10f), yBase - bH);
          float yBot = Math.min(botY, yBase);
          if (yBot <= yTop + dp(4f)) continue;

          int alpha = (int) Math.min(235f, 145f + p * 85f);
          int tone = (kindIdx % 2 == 0) ? 0x121126 : 0x0E0D1F;
          buildingSilhouettePaint.setColor((alpha << 24) | tone);

          float xInner = roadEdgeX - side * dp(2f);
          float xOuter = roadEdgeX + side * bW;
          float xLeft = Math.min(xInner, xOuter);
          float xRight = Math.max(xInner, xOuter);

          Path housePath = new Path();
          boolean hasGableRoof = (kindIdx % 2 == 0);
          if (hasGableRoof) {
            float wallTop = yTop + (yBot - yTop) * 0.36f;
            float midX = (xLeft + xRight) * 0.5f;
            housePath.moveTo(xLeft, yBot);
            housePath.lineTo(xLeft, wallTop);
            housePath.lineTo(midX, yTop);
            housePath.lineTo(xRight, wallTop);
            housePath.lineTo(xRight, yBot);
          } else {
            float stepIn = (xRight - xLeft) * 0.16f;
            housePath.moveTo(xLeft, yBot);
            housePath.lineTo(xLeft, yTop + (yBot - yTop) * 0.22f);
            housePath.lineTo(xLeft + stepIn, yTop + (yBot - yTop) * 0.22f);
            housePath.lineTo(xLeft + stepIn, yTop);
            housePath.lineTo(xRight, yTop);
            housePath.lineTo(xRight, yBot);
          }
          housePath.close();
          cv.drawPath(housePath, buildingSilhouettePaint);

          if ((xRight - xLeft) > dp(16f) && (yBot - yTop) > dp(16f)) {
            float winW = Math.max(dp(3.5f), (xRight - xLeft) * 0.16f);
            float winH = Math.max(dp(3.5f), (yBot - yTop) * 0.15f);
            float wy1 = yTop + (yBot - yTop) * 0.46f;
            float wy2 = yTop + (yBot - yTop) * 0.70f;
            float wx1 = xLeft + (xRight - xLeft) * 0.22f;
            float wx2 = xLeft + (xRight - xLeft) * 0.58f;
            cv.drawRect(wx1, wy1, wx1 + winW, wy1 + winH, buildingWindowPaint);
            cv.drawRect(wx2, wy1, wx2 + winW, wy1 + winH, buildingWindowPaint);
            if (kindIdx == 1 || kindIdx == 3) {
              cv.drawRect(wx1, wy2, wx1 + winW, wy2 + winH, buildingWindowPaint);
              cv.drawRect(wx2, wy2, wx2 + winW, wy2 + winH, buildingWindowPaint);
            }
          }
        }
      }
    }

    void drawCenterDashedLane(Canvas cv, float cx, float topY, float botY, float scrollPhase, boolean icy) {
      float span = botY - topY;
      int segs = 7;
      for (int i = -1; i <= segs + 1; i++) {
        float t0 = (i + scrollPhase) / (float) segs;
        float t1 = (i + 0.56f + scrollPhase) / (float) segs;
        float ct0 = Math.max(0f, Math.min(1f, t0));
        float ct1 = Math.max(0f, Math.min(1f, t1));
        if (ct1 <= ct0) continue;

        float p0 = roadPerspective(ct0);
        float p1 = roadPerspective(ct1);
        float y0 = topY + span * p0;
        float y1 = topY + span * p1;

        int alpha = (int) (Math.min(220f, 38f + p1 * 182f));
        int dashColor = icy
            ? ((alpha << 24) | 0xE2F1FF)
            : ((alpha << 24) | 0xF8FAFC);
        centerDashPaint.setColor(dashColor);
        centerDashPaint.setStrokeWidth(Math.max(dp(1.8f), dp(2.2f) + dp(4.0f) * p1));
        cv.drawLine(cx, y0, cx, y1, centerDashPaint);
      }
    }

    void drawFrostAndSnowEdges(Canvas cv, float cx, float topY, float botY, float topHalf, float botHalf) {
      float bandTop = (weatherMode == FX_SNOW) ? dp(9f) : dp(7f);
      float bandBot = (weatherMode == FX_SNOW) ? dp(28f) : dp(19f);

      frostLeftPath.reset();
      frostLeftPath.moveTo(cx - topHalf, topY);
      frostLeftPath.lineTo(cx - topHalf - bandTop, topY);
      frostLeftPath.lineTo(cx - botHalf - bandBot, botY);
      frostLeftPath.lineTo(cx - botHalf, botY);
      frostLeftPath.close();

      frostRightPath.reset();
      frostRightPath.moveTo(cx + topHalf, topY);
      frostRightPath.lineTo(cx + topHalf + bandTop, topY);
      frostRightPath.lineTo(cx + botHalf + bandBot, botY);
      frostRightPath.lineTo(cx + botHalf, botY);
      frostRightPath.close();

      int edgeColor = (weatherMode == FX_SNOW) ? 0x6EE2E8F0 : 0x52C8E8FF;
      frostEdgePaint.setColor(edgeColor);
      cv.drawPath(frostLeftPath, frostEdgePaint);
      cv.drawPath(frostRightPath, frostEdgePaint);
    }

    void drawStraightYellowSideLines(Canvas cv, float cx, float topY, float botY, float topHalf, float botHalf) {
      sideYellowPaint.setShader(null);
      sideYellowPaint.setStrokeWidth(dp(3.4f));
      cv.drawLine(cx - topHalf * 0.96f, topY, cx - botHalf * 0.96f, botY, sideYellowPaint);
      cv.drawLine(cx + topHalf * 0.96f, topY, cx + botHalf * 0.96f, botY, sideYellowPaint);
    }

    void drawBackwardTaillightStreaks(Canvas cv, float cx, float topY, float botY, float tailStartY, float tailSpread, float effSpeed, float scrollPhase) {
      if (effSpeed <= 0.6f) return;
      float stretchLen = dp(78f) + Math.min(dp(110f), effSpeed * dp(4.2f));
      float endY = Math.min(botY, tailStartY + stretchLen);

      for (int side : new int[]{-1, 1}) {
        float laneX = cx + side * tailSpread * 0.42f;
        android.graphics.LinearGradient wakeGrad = new android.graphics.LinearGradient(
            laneX, tailStartY, laneX, endY,
            new int[]{0x88EF4444, 0x44DC2626, 0x00991B1B},
            new float[]{0f, 0.52f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        tailWakePaint.setShader(wakeGrad);
        cv.drawRect(laneX - dp(24f), tailStartY - dp(12f), laneX + dp(24f), endY, tailWakePaint);

        for (int k = 0; k < 3; k++) {
          float frac = ((k / 3f) + scrollPhase) % 1.0f;
          float sy0 = tailStartY + (endY - tailStartY) * Math.max(0f, frac - 0.22f);
          float sy1 = tailStartY + (endY - tailStartY) * frac;
          float sx = laneX + (k - 1) * dp(7f);
          int a = (int) (Math.max(25f, (1f - frac) * 165f));
          android.graphics.LinearGradient streakLg = new android.graphics.LinearGradient(
              sx, sy0, sx, sy1,
              new int[]{0x00EF4444, (a << 24) | 0xFF3B30},
              new float[]{0f, 1f},
              android.graphics.Shader.TileMode.CLAMP
          );
          sideYellowPaint.setShader(streakLg);
          sideYellowPaint.setStrokeWidth(dp(3.0f) - k * dp(0.5f));
          cv.drawLine(sx, sy0, sx, sy1, sideYellowPaint);
        }
      }
      sideYellowPaint.setShader(null);
      sideYellowPaint.setColor(0xFFFACC15);
    }

    void setSpeedMps(float mps) {
      speedMps = mps;
      lastFrame = SystemClock.uptimeMillis();
      invalidate();
    }

    void setHeadlightGlow(boolean active) {
      if (headlightGlow != active) {
        headlightGlow = active;
        invalidate();
      }
    }

    void setFrostyRoad(boolean icy) {
      if (frostyRoad != icy) {
        frostyRoad = icy;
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
      float botY = h * 0.92f;
      float topHalf = w * 0.14f;
      float botHalf = w * 0.49f;

      long now = SystemClock.uptimeMillis();
      float dt = lastFrame > 0L ? Math.min(0.05f, (now - lastFrame) / 1000f) : 0.016f;
      lastFrame = now;

      float effSpeed = effectiveMotionSpeed();
      boolean drivingFast = effSpeed > 0.6f;

      drawSubtleSideBuildings(cv, cx, topY, botY, topHalf, botHalf, phase);

      roadPath.reset();
      roadPath.moveTo(cx - topHalf, topY);
      roadPath.lineTo(cx + topHalf, topY);
      roadPath.lineTo(cx + botHalf, botY);
      roadPath.lineTo(cx - botHalf, botY);
      roadPath.close();

      android.graphics.LinearGradient asphaltGrad = new android.graphics.LinearGradient(
          cx, topY, cx, botY,
          new int[]{0x241E1B4B, 0x78090D16, 0xAD050816},
          new float[]{0f, 0.55f, 1f},
          android.graphics.Shader.TileMode.CLAMP
      );
      roadFill.setShader(asphaltGrad);
      cv.drawPath(roadPath, roadFill);

      cv.save();
      cv.clipPath(roadPath);

      drawBackwardTaillightStreaks(cv, cx, topY, botY, h * 0.65f, w * 0.22f, effSpeed, phase);
      drawCenterDashedLane(cv, cx, topY, botY, phase, frostyRoad || weatherMode == FX_SNOW);
      drawFrostAndSnowEdges(cv, cx, topY, botY, topHalf, botHalf);
      drawStraightYellowSideLines(cv, cx, topY, botY, topHalf, botHalf);

      cv.restore();

      String speedStr = getHorizonSpeedText();
      horizonSpeedPaint.setTextSize(dp(16f));
      cv.drawText(speedStr, cx, dp(16f), horizonSpeedPaint);

      int topMist = (weatherMode == FX_FOG) ? 0x48CBD5E1 : 0x28CBD5E1;
      int midMist = (weatherMode == FX_FOG) ? 0x2E94A3B8 : 0x1894A3B8;
      int botMist = (weatherMode == FX_FOG) ? 0x52CBD5E1 : 0x2CCBD5E1;
      android.graphics.LinearGradient lg = new android.graphics.LinearGradient(
          0f, 0f, 0f, h,
          new int[]{topMist, midMist, botMist},
          new float[]{0f, 0.55f, 1f},
          android.graphics.Shader.TileMode.CLAMP
      );
      fogPaint.setShader(lg);
      cv.drawRect(0f, 0f, w, h, fogPaint);

      if (weatherMode == FX_RAIN) {
        rainPaint.setStrokeWidth(dp(1.5f));
        float tilt = dp(5.0f) + Math.min(dp(6f), effSpeed * 0.35f);
        int count = 34;
        for (int i = 0; i < count; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          float len = dp(13f) * pSize[i];
          cv.drawLine(x, y, x - tilt, y + len, rainPaint);
          if (drivingFast) {
            py[i] += dt * (1.05f + pSpeed[i] * 0.85f);
            px[i] -= dt * (0.06f + effSpeed * 0.004f);
            if (py[i] > 1.05f) {
              py[i] = -0.05f;
              px[i] = rng.nextFloat();
            }
            if (px[i] < -0.05f) px[i] = 1.05f;
          }
        }
      } else if (weatherMode == FX_SNOW) {
        int count = 28;
        for (int i = 0; i < count; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          if (drivingFast) {
            pPhase[i] += dt * (1.8f + pSpeed[i]);
            x += (float) Math.sin(pPhase[i]) * dp(9f);
            py[i] += dt * (0.24f + pSpeed[i] * 0.22f);
            if (py[i] > 1.05f) {
              py[i] = -0.05f;
              px[i] = rng.nextFloat();
            }
          }
          cv.drawCircle(x, y, dp(2.5f) * pSize[i], snowPaint);
        }
      }

      if (drivingFast) {
        float activeRate = Math.max(effSpeed * 0.30f, 0.35f);
        phase = (phase + activeRate * dt) % 1.0f;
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

        winter_widget_method = r"""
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
      releaseTestWeatherToLive();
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

        plus_tile_helper = r"""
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
