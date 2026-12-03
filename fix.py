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
    "offline_streets": "ÇEVRİMDIŞI SOKAK İSİMLERİ",
    "offline_streets_desc": "İnternet olmadan sokak isimlerini göstermek için bölgeniz için oluşturulmuş streets.bin dosyasını yükleyin (README'ye bakın).",
    "settings_streets": "ÇEVRİMDIŞI SOKAK İSİMLERİ",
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
    "OFFLINE STREET NAMES": "ÇEVRİMDIŞİ SOKAK İSİMLERİ",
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

    return "".join(out)


def inject_home_features(src: str) -> str:
    if "openWhereToDialog()" in src:
        return src

    helper_block = r"""
  static final float MAX_SANE_SPEED_MPS = 61.1f; // ~220 km/h üst limit
  static final float MAX_SANE_SPEED_KMH = 220.0f;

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

  float sanitizeTopSpeedMps(double rawVal, boolean alreadyKmh) {
    if (Double.isNaN(rawVal) || Double.isInfinite(rawVal) || rawVal <= 0.0) return 0f;
    double kmh = alreadyKmh ? rawVal : (rawVal * 3.6);
    if (kmh > MAX_SANE_SPEED_KMH) return 0f;
    return (float) (kmh / 3.6);
  }

  final android.os.Handler lightUiHandler = new android.os.Handler(android.os.Looper.getMainLooper());
  final Runnable simMotionRunnable = new Runnable() {
    @Override
    public void run() {
      if (!simMotionActive) return;
      float spd = Math.max(1.0f, Math.min(MAX_SANE_SPEED_MPS, simSpeedMps));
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
          float cur = (f.getType() == float.class) ? f.getFloat(Home.this)
              : (f.getType() == double.class ? (float) f.getDouble(Home.this) : 0f);
          float saneCur = sanitizeTopSpeedMps(cur, false);
          float nextVal = Math.max(saneCur, spd);
          if (f.getType() == float.class) f.setFloat(Home.this, nextVal);
          else if (f.getType() == double.class) f.setDouble(Home.this, (double) nextVal);
        } catch (Exception ignored) {}
      }
      for (String fname : new String[]{"topSpeedKmh", "maxSpeedKmh"}) {
        try {
          java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
          f.setAccessible(true);
          float curKmh = (f.getType() == float.class) ? f.getFloat(Home.this)
              : (f.getType() == double.class ? (float) f.getDouble(Home.this) : 0f);
          float saneCur = sanitizeTopSpeedMps(curKmh, true);
          float nextKmh = Math.max(saneCur * 3.6f, spd * 3.6f);
          if (f.getType() == float.class) f.setFloat(Home.this, nextKmh);
          else if (f.getType() == double.class) f.setDouble(Home.this, (double) nextKmh);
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
      saveTripStateToPrefs(false);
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
          android.Manifest.permission.ACCESS_COARSE_LOCATION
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
    boolean validVal = !v.isEmpty() and !v.startswith("--");
    if (!validSub and !validVal) return;
    if (s.equals(cachedWeatherSub) and v.equals(cachedWeatherVal)) return;
    cachedWeatherSub = s;
    cachedWeatherVal = v;
    getSharedPreferences("weather_cache", MODE_PRIVATE).edit()
        .putString("sub", s).putString("val", v).commit();
  }

  void restoreWeatherSnapshotIfNeeded() {
    if (testWeatherOverride) return;
    android.content.SharedPreferences sp = getSharedPreferences("weather_cache", MODE_PRIVATE);
    String savedSub = sp.getString("sub", "");
    String savedVal = sp.getString("val", "");
    if ((savedSub == null or savedSub.isEmpty()) and (savedVal == null or savedVal.isEmpty())) return;
    cachedWeatherSub = normalizeWeatherConditionLabel(savedSub != null ? savedSub : "");
    cachedWeatherVal = savedVal != null ? savedVal : "";
    restoringWeatherCache = true;
    try {
      if (wSub != null and not cachedWeatherSub.isEmpty()) {
        String curSub = wSub.getText() == null ? "" : wSub.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
        if (curSub.isEmpty() or curSub.contains("aranıyor") or curSub.contains("searching") or curSub.contains("hata")) {
          wSub.setText(cachedWeatherSub);
        }
      }
      if (wVal != null and not cachedWeatherVal.isEmpty()) {
        String curVal = wVal.getText() == null ? "" : wVal.getText().toString().trim();
        if (curVal.isEmpty() or curVal.startswith("--")) {
          wVal.setText(cachedWeatherVal);
        }
      }
    } finally {
      restoringWeatherCache = False;
    }
  }

  void syncWeatherIconKind(String s) {
    if (winterIconView == null) return;
    int badgeBg = 0xFFF59E0B;
    String emoji = "☀️";
    if (s.contains("kar") or s.contains("snow") or s.contains("sleet")) {
      badgeBg = 0xFF38BDF8; emoji = "❄️";
    } elif (s.contains("yağmur") or s.contains("sağanak") or s.contains("çise") or s.contains("fırtına")
        or s.contains("rain") or s.contains("drizzle") or s.contains("shower") or s.contains("thunder")) {
      badgeBg = 0xFF0284C7; emoji = "🌧️";
    } elif (s.contains("sis") or s.contains("fog") or s.contains("mist")) {
      badgeBg = 0xFF64748B; emoji = "🌫️";
    } elif (s.contains("bulut") or s.contains("kapalı") or s.contains("cloud") or s.contains("overcast")) {
      badgeBg = 0xFF475569; emoji = "☁️";
    }
    if (not emoji.contentEquals(winterIconView.getText())) {
      winterIconView.setBackground(circleBg(badgeBg));
      winterIconView.setText(emoji);
    }
  }

  void syncWeatherFxFromLabel(CharSequence label) {
    String raw = label == null ? "" : label.toString().trim();
    String norm = normalizeWeatherConditionLabel(raw);
    if (not normalizingWeatherText and wSub != null and not norm.isEmpty() and not norm.equals(raw)) {
      normalizingWeatherText = True;
      try { wSub.setText(norm); } finally { normalizingWeatherText = False; }
      raw = norm;
    }
    String s = raw.toLowerCase(java.util.Locale.ROOT);
    syncWeatherIconKind(s);
    refreshIcingAlertStatus();
    if (roadView == None) return;
    int mode = RoadMotionView.FX_NONE;
    if (s.contains("kar") or s.contains("snow") or s.contains("sleet")) mode = RoadMotionView.FX_SNOW;
    elif (s.contains("yağmur") or s.contains("sağanak") or s.contains("çise") or s.contains("fırtına")
        or s.contains("rain") or s.contains("drizzle") or s.contains("shower") or s.contains("thunder")) mode = RoadMotionView.FX_RAIN;
    elif (s.contains("sis") or s.contains("fog") or s.contains("mist")) mode = RoadMotionView.FX_FOG;
    roadView.setWeatherMode(mode);
  }

  GeoPoint getBestGpsOrMapPoint() {
    if (lastLoc != None) return new GeoPoint(lastLoc);
    try:
      android.location.LocationManager lm = (android.location.LocationManager) getSystemService(Context.LOCATION_SERVICE);
      if (lm != None and (checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED
          or checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED)):
        android.location.Location g = lm.getLastKnownLocation(android.location.LocationManager.GPS_PROVIDER);
        if (g == None) g = lm.getLastKnownLocation(android.location.LocationManager.NETWORK_PROVIDER);
        if (g != None) return new GeoPoint(g.getLatitude(), g.getLongitude());
    except Exception ignored:
      pass
    if (map != None) return new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
    return new GeoPoint(39.908, 30.004);

  String mapOpenMeteoCodeTr(int code):
    if (code == 0): return "Açık";
    if (code == 1 or code == 2): return "Parçalı Bulutlu";
    if (code == 3): return "Kapalı";
    if (code == 45 or code == 48): return "Sisli";
    if (code >= 51 and code <= 57): return "Çiseleyen";
    if (code >= 61 and code <= 67): return "Yağmurlu";
    if (code >= 71 and code <= 77): return "Karlı";
    if (code >= 80 and code <= 82): return "Sağanak";
    if (code >= 85 and code <= 86): return "Karlı";
    if (code >= 95): return "Fırtına";
    return "Kapalı";

  void triggerWeatherRefreshFromGps(boolean manual):
    long now = SystemClock.uptimeMillis();
    if (not manual and (now - lastWeatherFetchMs) < 3500000L):
      restoreWeatherSnapshotIfNeeded();
      return;
    lastWeatherFetchMs = now;
    testWeatherOverride = False;
    restoreWeatherSnapshotIfNeeded();
    if (manual):
      Toast.makeText(this, "GPS konumundan hava durumu güncelleniyor...", Toast.LENGTH_SHORT).show();
    final GeoPoint gp = getBestGpsOrMapPoint();
    new Thread(() ->:
      try:
        String u = String.format(java.util.Locale.US,
            "https://api.open-meteo.com/v1/forecast?latitude=%.4f&longitude=%.4f&current=temperature_2m,weather_code&timezone=auto",
            gp.getLatitude(), gp.getLongitude());
        java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
        c.setRequestProperty("User-Agent", USER_AGENT);
        c.setConnectTimeout(6000);
        c.setReadTimeout(6000);
        String body;
        try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")):
          body = sc.hasNext() ? sc.next() : "";
        JSONObject root = new JSONObject(body);
        JSONObject cur = root.optJSONObject("current");
        if (cur != None):
          final int tempC = (int) Math.round(cur.optDouble("temperature_2m", 0.0));
          final String cond = mapOpenMeteoCodeTr(cur.optInt("weather_code", 3));
          ui.post(() ->:
            normalizingWeatherText = True;
            try:
              if (wSub != None) wSub.setText(cond);
              if (wVal != None) wVal.setText(tempC + "°");
            finally:
              normalizingWeatherText = False;
            persistWeatherSnapshot();
            syncWeatherFxFromLabel(cond);
            if (manual): Toast.makeText(this, cond + " • " + tempC + "°", Toast.LENGTH_SHORT).show();
          return;
      except Exception ignored:
        pass
      ui.post(() ->:
        restoreWeatherSnapshotIfNeeded();
        if (manual): Toast.makeText(this, "İnternet yok; son kayıtlı hava durumu gösteriliyor", Toast.LENGTH_SHORT).show();
    ).start();

  void applyTestCarSpeed(float mps, boolean enableMotion):
    simMotionActive = enableMotion and mps > 0.05f;
    simSpeedMps = simMotionActive ? Math.min(MAX_SANE_SPEED_MPS, mps) : 0f;
    lightUiHandler.removeCallbacks(simMotionRunnable);
    lastMps = simMotionActive ? simSpeedMps : 0f;
    updateCarMotion(lastMps);
    if (speedNum != None):
      speedNum.setText(String.valueOf(Math.round(lastMps * 3.6f)));
    if (simMotionActive):
      lightUiHandler.postDelayed(simMotionRunnable, 500L);

  void exitTestModeCompletely():
    simMotionActive = False;
    simSpeedMps = 0f;
    testWeatherOverride = False;
    lightUiHandler.removeCallbacks(simMotionRunnable);
    lastMps = 0f;
    smoothedSpeedMps = 0f;
    updateCarMotion(0f);
    if (speedNum != None): speedNum.setText("0");
    restoreWeatherSnapshotIfNeeded();
    if (wSub != None): syncWeatherFxFromLabel(wSub.getText());
    Toast.makeText(this, "Test modu kapatıldı, gerçek sensör aktif", Toast.LENGTH_SHORT).show();

  void applyTestWeather(String condLabel, String tempText, int fxMode, boolean icy):
    testWeatherOverride = True;
    normalizingWeatherText = True;
    try:
      if (wSub != None): wSub.setText(condLabel);
      if (wVal != None): wVal.setText(tempText);
    finally:
      normalizingWeatherText = False;
    syncWeatherIconKind(condLabel.toLowerCase(java.util.Locale.ROOT));
    if (roadView != None):
      roadView.setFrostyRoad(icy);
      roadView.setWeatherMode(fxMode);
      roadView.invalidate();
    refreshIcingAlertStatus();

  void openSimulationTestMenu():
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(True);
    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(22), dp(16), dp(22), dp(16));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));
    final AlertDialog[] dlgRef = new AlertDialog[1];

    TextView hSpeed = new TextView(this);
    hSpeed.setText("🚗 ARAÇ HAREKET TESTİ");
    hSpeed.setTextColor(0xFF38BDF8);
    hSpeed.setTextSize(16);
    hSpeed.setTypeface(hSpeed.getTypeface(), android.graphics.Typeface.BOLD);
    box.addView(hSpeed);

    LinearLayout rowSpeed = new LinearLayout(this);
    rowSpeed.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rsLp = new LinearLayout.LayoutParams(-1, -2);
    rsLp.topMargin = dp(10);
    rowSpeed.addView(makeNavChipBtn("🛑 Dur (0)", 0xFF334155, v -> applyTestCarSpeed(0f, False)), new LinearLayout.LayoutParams(0, dp(60), 1));
    TextView b45 = makeNavChipBtn("▶ 45 km/h", 0xFF0369A1, v -> applyTestCarSpeed(12.5f, True));
    LinearLayout.LayoutParams b45Lp = new LinearLayout.LayoutParams(0, dp(60), 1);
    b45Lp.leftMargin = dp(10);
    rowSpeed.addView(b45, b45Lp);
    TextView b110 = makeNavChipBtn("⚡ 110 km/h", 0xFF1D4ED8, v -> applyTestCarSpeed(30.5f, True));
    LinearLayout.LayoutParams b110Lp = new LinearLayout.LayoutParams(0, dp(60), 1);
    b110Lp.leftMargin = dp(10);
    rowSpeed.addView(b110, b110Lp);
    box.addView(rowSpeed, rsLp);

    TextView hWeather = new TextView(this);
    hWeather.setText("⛅ HAVA DURUMU SEÇİMİ");
    hWeather.setTextColor(0xFFFDE047);
    hWeather.setTextSize(16);
    hWeather.setTypeface(hWeather.getTypeface(), android.graphics.Typeface.BOLD);
    LinearLayout.LayoutParams hwLp = new LinearLayout.LayoutParams(-2, -2);
    hwLp.topMargin = dp(18);
    box.addView(hWeather, hwLp);

    LinearLayout rowW1 = new LinearLayout(this);
    rowW1.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rw1Lp = new LinearLayout.LayoutParams(-1, -2);
    rw1Lp.topMargin = dp(10);
    rowW1.addView(makeNavChipBtn("❄️ Karlı (-1°)", 0xFF0284C7, v ->
        applyTestWeather("Karlı", "-1°", RoadMotionView.FX_SNOW, True)), new LinearLayout.LayoutParams(0, dp(60), 1));
    TextView bRain = makeNavChipBtn("🌧️ Yağmurlu (2°)", 0xFF1E3A8A, v ->
        applyTestWeather("Yağmurlu", "2°", RoadMotionView.FX_RAIN, False));
    LinearLayout.LayoutParams brLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    brLp.leftMargin = dp(10);
    rowW1.addView(bRain, brLp);
    TextView bFog = makeNavChipBtn("🌫️ Sisli (0°)", 0xFF475569, v ->
        applyTestWeather("Sisli", "0°", RoadMotionView.FX_FOG, True));
    LinearLayout.LayoutParams bfLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    bfLp.leftMargin = dp(10);
    rowW1.addView(bFog, bfLp);
    box.addView(rowW1, rw1Lp);

    LinearLayout rowW2 = new LinearLayout(this);
    rowW2.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rw2Lp = new LinearLayout.LayoutParams(-1, -2);
    rw2Lp.topMargin = dp(10);
    rowW2.addView(makeNavChipBtn("⛅ Parçalı (6°)", 0xFF334155, v ->
        applyTestWeather("Parçalı Bulutlu", "6°", RoadMotionView.FX_NONE, False)), new LinearLayout.LayoutParams(0, dp(60), 1));
    TextView bSun = makeNavChipBtn("☀️ Açık (12°)", 0xFFB45309, v ->
        applyTestWeather("Açık", "12°", RoadMotionView.FX_NONE, False));
    LinearLayout.LayoutParams bsLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    bsLp.leftMargin = dp(10);
    rowW2.addView(bSun, bsLp);
    TextView bExitTest = makeNavChipBtn("⏹ Testten Çık", 0xFF065F46, v -> {
      exitTestModeCompletely();
      if (dlgRef[0] != None): dlgRef[0].dismiss();
    });
    LinearLayout.LayoutParams beLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    beLp.leftMargin = dp(10);
    rowW2.addView(bExitTest, beLp);
    box.addView(rowW2, rw2Lp);

    TextView bClose = makeNavChipBtn("✕ Kapat", 0xFF991B1B, v -> {
      if (dlgRef[0] != None): dlgRef[0].dismiss();
    });
    LinearLayout.LayoutParams bcLp = new LinearLayout.LayoutParams(-1, dp(56));
    bcLp.topMargin = dp(14);
    box.addView(bClose, bcLp);

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Sürüş & Hava Test Menüsü")
        .setView(scroller)
        .create();
    dlgRef[0] = dlg;
    dlg.setOnDismissListener(x -> immersive());
    dlg.show();

  void persistVehicleSectionSnapshot():
    android.content.SharedPreferences.Editor ed = getSharedPreferences("vehicle_persist", MODE_PRIVATE).edit();
    try:
      android.content.SharedPreferences hsp = getSharedPreferences("home", MODE_PRIVATE);
      for (java.util.Map.Entry<String, ?> entry : hsp.getAll().entrySet()):
        String k = entry.getKey();
        Object val = entry.getValue();
        if (k == None or val == None): continue;
        String kl = k.toLowerCase(java.util.Locale.ROOT);
        if (kl.contains("car") or kl.contains("vehicle") or kl.contains("plate") or kl.contains("plaka") or kl.contains("color") or kl.contains("renk") or kl.contains("photo")):
          if (isinstance(val, String)): ed.putString("h_" + k, (String) val);
          elif (isinstance(val, Integer)): ed.putInt("h_" + k, (Integer) val);
          elif (isinstance(val, Long)): ed.putLong("h_" + k, (Long) val);
          elif (isinstance(val, Float)): ed.putFloat("h_" + k, (Float) val);
          elif (isinstance(val, Boolean)): ed.putBoolean("h_" + k, (Boolean) val);
    except Exception ignored:
      pass
    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()):
      try:
        f.setAccessible(True);
        String n = f.getName();
        String nl = n.toLowerCase(java.util.Locale.ROOT);
        if (nl.contains("car") or nl.contains("vehicle") or nl.contains("plate") or nl.contains("plaka")):
          Object v = f.get(this);
          if (isinstance(v, String)): ed.putString("f_" + n, (String) v);
          elif (isinstance(v, Integer)): ed.putInt("f_" + n, (Integer) v);
          elif (isinstance(v, Long)): ed.putLong("f_" + n, (Long) v);
          elif (isinstance(v, Float)): ed.putFloat("f_" + n, (Float) v);
      except Exception ignored:
        pass
    ed.commit();

  void restoreVehicleSectionSnapshot():
    android.content.SharedPreferences vsp = getSharedPreferences("vehicle_persist", MODE_PRIVATE);
    if (vsp.getAll().isEmpty()): return;
    try:
      android.content.SharedPreferences.Editor hed = getSharedPreferences("home", MODE_PRIVATE).edit();
      for (java.util.Map.Entry<String, ?> entry : vsp.getAll().entrySet()):
        String k = entry.getKey();
        Object val = entry.getValue();
        if (k != None and k.startswith("h_") and val != None):
          String origKey = k.substring(2);
          if (isinstance(val, String)): hed.putString(origKey, (String) val);
          elif (isinstance(val, Integer)): hed.putInt(origKey, (Integer) val);
          elif (isinstance(val, Long)): hed.putLong(origKey, (Long) val);
          elif (isinstance(val, Float)): hed.putFloat(origKey, (Float) val);
          elif (isinstance(val, Boolean)): hed.putBoolean(origKey, (Boolean) val);
      hed.commit();
    except Exception ignored:
      pass
    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()):
      try:
        f.setAccessible(True);
        String key = "f_" + f.getName();
        if (not vsp.contains(key)): continue;
        if (f.getType() == String.class):
          String sv = vsp.getString(key, None);
          if (sv != None and not sv.isEmpty()): f.set(this, sv);
        elif (f.getType() == int.class):
          f.setInt(this, vsp.getInt(key, f.getInt(this)));
        elif (f.getType() == long.class):
          f.setLong(this, vsp.getLong(key, f.getLong(this)));
        elif (f.getType() == float.class):
          f.setFloat(this, vsp.getFloat(key, f.getFloat(this)));
      except Exception ignored:
        pass

  void saveTripStateToPrefs(boolean clearAll):
    if (restoringTripState): return;
    long now = SystemClock.uptimeMillis();
    if (not clearAll and (now - lastTripSaveMs) < 1500L): return;
    lastTripSaveMs = now;
    android.content.SharedPreferences.Editor ed = getSharedPreferences("trip_persist", MODE_PRIVATE).edit();
    if (clearAll):
      ed.clear().commit();
      return;
    for (String fname : new String[]{"tripDist", "tripMeters", "tripKm", "distanceM", "distMeters"}):
      try:
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(True);
        double d = (f.getType() == double.class) ? f.getDouble(this)
            : (f.getType() == float.class) ? f.getFloat(this) : 0.0;
        if (d > 0.0 and d < 5000000.0): ed.putString("f_" + fname, String.valueOf(d));
      except Exception ignored:
        pass
    for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}):
      try:
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(True);
        float fl = (f.getType() == float.class) ? f.getFloat(this)
            : (f.getType() == double.class) ? (float) f.getDouble(this) : 0f;
        float sane = sanitizeTopSpeedMps(fl, False);
        if (sane > 0f): ed.putString("f_" + fname, String.valueOf(sane));
      except Exception ignored:
        pass
    for (String fname : new String[]{"topSpeedKmh", "maxSpeedKmh"}):
      try:
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(True);
        float fl = (f.getType() == float.class) ? f.getFloat(this)
            : (f.getType() == double.class) ? (float) f.getDouble(this) : 0f;
        float saneMps = sanitizeTopSpeedMps(fl, True);
        if (saneMps > 0f): ed.putString("f_" + fname, String.valueOf(saneMps * 3.6f));
      except Exception ignored:
        pass
    for (String fname : new String[]{"driveMs", "movingMs", "tripMs", "elapsedMs"}):
      try:
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(True);
        long lv = (f.getType() == long.class) ? f.getLong(this) : 0L;
        if (lv > 0L): ed.putLong("f_" + fname, lv);
      except Exception ignored:
        pass
    try:
      java.lang.reflect.Field fStart = Home.class.getDeclaredField("tripStartMs");
      fStart.setAccessible(True);
      if (fStart.getType() == long.class):
        long st = fStart.getLong(this);
        if (st > 0L): ed.putLong("f_tripStartMs", st);
    except Exception ignored:
      pass
    ed.commit();
    persistVehicleSectionSnapshot();

  void restoreTripStateFromPrefs():
    restoreVehicleSectionSnapshot();
    if (tripRestoredOnce): return;
    tripRestoredOnce = True;
    android.content.SharedPreferences sp = getSharedPreferences("trip_persist", MODE_PRIVATE);
    if (sp.getAll().isEmpty()): return;
    restoringTripState = True;
    try:
      for (String fname : new String[]{"tripDist", "tripMeters", "tripKm", "distanceM", "distMeters"}):
        String raw = sp.getString("f_" + fname, None);
        if (raw != None):
          try:
            double saved = Double.parseDouble(raw);
            if (saved <= 0.0 or saved >= 5000000.0): continue;
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(True);
            if (f.getType() == double.class and f.getDouble(this) < saved): f.setDouble(this, saved);
            elif (f.getType() == float.class and f.getFloat(this) < (float) saved): f.setFloat(this, (float) saved);
          except Exception ignored:
            pass
      for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}):
        String raw = sp.getString("f_" + fname, None);
        if (raw != None):
          try:
            float saved = sanitizeTopSpeedMps(Double.parseDouble(raw), False);
            if (saved <= 0f): continue;
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(True);
            if (f.getType() == float.class and f.getFloat(this) < saved): f.setFloat(this, saved);
            elif (f.getType() == double.class and f.getDouble(this) < (double) saved): f.setDouble(this, (double) saved);
          except Exception ignored:
            pass
      for (String fname : new String[]{"topSpeedKmh", "maxSpeedKmh"}):
        String raw = sp.getString("f_" + fname, None);
        if (raw != None):
          try:
            float savedMps = sanitizeTopSpeedMps(Double.parseDouble(raw), True);
            float savedKmh = savedMps * 3.6f;
            if (savedKmh <= 0f): continue;
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(True);
            if (f.getType() == float.class and f.getFloat(this) < savedKmh): f.setFloat(this, savedKmh);
            elif (f.getType() == double.class and f.getDouble(this) < (double) savedKmh): f.setDouble(this, (double) savedKmh);
          except Exception ignored:
            pass
      for (String fname : new String[]{"driveMs", "movingMs", "tripMs", "elapsedMs"}):
        long saved = sp.getLong("f_" + fname, 0L);
        if (saved > 0L):
          try:
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(True);
            if (f.getType() == long.class and f.getLong(this) < saved): f.setLong(this, saved);
          except Exception ignored:
            pass
      long savedStart = sp.getLong("f_tripStartMs", 0L);
      if (savedStart > 0L):
        try:
          java.lang.reflect.Field fStart = Home.class.getDeclaredField("tripStartMs");
          fStart.setAccessible(True);
          if (fStart.getType() == long.class): fStart.setLong(this, savedStart);
        except Exception ignored:
            pass
    finally:
      restoringTripState = False;

  void zeroTripFieldsAndViews(ViewGroup rootGroup):
    exitTestModeCompletely();
    saveTripStateToPrefs(True);
    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()):
      try:
        f.setAccessible(True);
        String n = f.getName().toLowerCase(java.util.Locale.ROOT);
        if (n.contains("trip") or n.contains("dist") or n.contains("topspeed") or n.contains("maxspeed")
            or n.contains("drivems") or n.contains("movingms") or n.contains("elapsed")):
          if (n.contains("start")):
            if (f.getType() == long.class): f.setLong(this, System.currentTimeMillis());
          elif (f.getType() == double.class): f.setDouble(this, 0.0);
          elif (f.getType() == float.class): f.setFloat(this, 0f);
          elif (f.getType() == long.class): f.setLong(this, 0L);
          elif (f.getType() == int.class): f.setInt(this, 0);
      except Exception ignored:
        pass
    for (String mname : new String[]{"resetTrip", "resetStats", "clearTrip", "showTrip", "showSpeed", "updateTrip"}):
      try:
        java.lang.reflect.Method m = Home.class.getDeclaredMethod(mname);
        m.setAccessible(True);
        m.invoke(this);
      except Exception ignored:
        pass

  void confirmResetTripStats():
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(R.string.vehicle_data)
        .setMessage("Yolculuk, sürüş ve en yüksek hız verileri sıfırlansın mı?")
        .setPositiveButton("Sıfırla", (dlg, which) ->:
          View content = findViewById(android.R.id.content);
          ViewGroup vg = (content instanceof ViewGroup) ? (ViewGroup) content : None;
          zeroTripFieldsAndViews(vg);
          Toast.makeText(this, "Yolculuk verileri sıfırlandı", Toast.LENGTH_SHORT).show();
        )
        .setNegativeButton(R.string.cancel, None)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();

  View buildResetTripBtn():
    TextView btn = new TextView(this);
    btn.setText("↺ Sıfırla");
    btn.setTextColor(0xFFFFFFFF);
    btn.setTextSize(14);
    btn.setTypeface(btn.getTypeface(), android.graphics.Typeface.BOLD);
    btn.setGravity(Gravity.CENTER);
    btn.setMinHeight(dp(48));
    btn.setPadding(dp(16), dp(10), dp(16), dp(10));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0x99334155);
    bg.setCornerRadius(dp(14));
    btn.setBackground(bg);
    press(btn);
    btn.setOnClickListener(v -> confirmResetTripStats());
    return btn;

  View buildTestMenuBtn():
    TextView btn = new TextView(this);
    btn.setText("🧪 Test");
    btn.setTextColor(0xFFFFFFFF);
    btn.setTextSize(14);
    btn.setTypeface(btn.getTypeface(), android.graphics.Typeface.BOLD);
    btn.setGravity(Gravity.CENTER);
    btn.setMinHeight(dp(48));
    btn.setPadding(dp(16), dp(10), dp(16), dp(10));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xAA0369A1);
    bg.setCornerRadius(dp(14));
    btn.setBackground(bg);
    press(btn);
    btn.setOnClickListener(v -> openSimulationTestMenu());
    return btn;

  void attachResetNextToEdit(ViewGroup rootGroup):
    if (rootGroup == None): return;
    for (int i = 0; i < rootGroup.getChildCount(); i++):
      View ch = rootGroup.getChildAt(i);
      if ("reset_trip_next_edit".equals(ch.getTag())): return;
      if (ch instanceof TextView and "Düzenle".contentEquals(((TextView) ch).getText())):
        if (ch.getParent() instanceof LinearLayout):
          LinearLayout parent = (LinearLayout) ch.getParent();
          int idx = parent.indexOfChild(ch);
          View b = buildResetTripBtn();
          b.setTag("reset_trip_next_edit");
          LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
          lp.rightMargin = dp(10);
          parent.addView(b, Math.max(0, idx), lp);
          View tb = buildTestMenuBtn();
          tb.setTag("test_menu_next_reset");
          LinearLayout.LayoutParams tlp = new LinearLayout.LayoutParams(-2, -2);
          tlp.rightMargin = dp(10);
          parent.addView(tb, Math.max(0, idx + 1), tlp);
          return;
      if (ch instanceof ViewGroup): attachResetNextToEdit((ViewGroup) ch);

  void tuneMediaPlayIconScale(View root):
    if (not (root instanceof ViewGroup)): return;
    ViewGroup g = (ViewGroup) root;
    g.setClipChildren(False);
    g.setClipToPadding(False);
    for (int i = 0; i < g.getChildCount(); i++):
      View c = g.getChildAt(i);
      if (c instanceof ViewGroup): tuneMediaPlayIconScale(c);
      elif (c instanceof ImageView):
        ImageView iv = (ImageView) c;
        ViewGroup.LayoutParams lp = iv.getLayoutParams();
        if (lp != None and lp.width >= dp(36) and lp.width <= dp(76) and lp.height >= dp(36) and lp.height <= dp(76)):
          iv.setClipToOutline(False);
          iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
          iv.setPadding(dp(6), dp(6), dp(6), dp(6));
          iv.setScaleX(0.90f);
          iv.setScaleY(0.90f);

  // SAHIN_WIFI_BT_ICON_SIZE_V2
  boolean subtreeHasWifiBluetoothLabel(View v):
    if (v == None): return False;
    if (v instanceof TextView):
      CharSequence cs = ((TextView) v).getText();
      String t = cs == None ? "" : cs.toString().toLowerCase(java.util.Locale.ROOT);
      if (t.contains("wi-fi") or t.contains("wifi") or t.contains("bluetooth") or t.equals("bt")): return True;
    CharSequence desc = v.getContentDescription();
    if (desc != None):
      String d = desc.toString().toLowerCase(java.util.Locale.ROOT);
      if (d.contains("wi-fi") or d.contains("wifi") or d.contains("bluetooth")): return True;
    if (v instanceof ViewGroup):
      ViewGroup g = (ViewGroup) v;
      for (int i = 0; i < g.getChildCount(); i++):
        if (subtreeHasWifiBluetoothLabel(g.getChildAt(i))): return True;
    return False;

  void enlargeIconsInsideStatusTile(View v, boolean[] foundImage):
    if (v == None): return;
    if (v instanceof ImageView):
      ImageView iv = (ImageView) v;
      if (iv.getDrawable() != None):
        ViewGroup.LayoutParams lp = iv.getLayoutParams();
        if (lp != None):
          lp.width = Math.max(lp.width > 0 ? lp.width : 0, dp(34));
          lp.height = Math.max(lp.height > 0 ? lp.height : 0, dp(34));
          iv.setLayoutParams(lp);
        iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
        iv.setPadding(dp(2), dp(2), dp(2), dp(2));
        foundImage[0] = True;
      return;
    if (v instanceof ViewGroup):
      ViewGroup g = (ViewGroup) v;
      for (int i = 0; i < g.getChildCount(); i++): enlargeIconsInsideStatusTile(g.getChildAt(i), foundImage);

  void enlargeTextGlyphsInsideStatusTile(View v):
    if (v == None): return;
    if (v instanceof TextView and not (v instanceof EditText)):
      TextView tv = (TextView) v;
      String t = tv.getText() == None ? "" : tv.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
      boolean label = t.equals("wi-fi") or t.equals("wifi") or t.equals("bluetooth") or t.equals("bt");
      if (not label and not t.isEmpty() and t.length() <= 4):
        tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 27f);
        tv.setIncludeFontPadding(False);
        tv.setGravity(Gravity.CENTER);
      return;
    if (v instanceof ViewGroup):
      ViewGroup g = (ViewGroup) v;
      for (int i = 0; i < g.getChildCount(); i++): enlargeTextGlyphsInsideStatusTile(g.getChildAt(i));

  void findAndEnlargeWifiBluetoothTiles(View v):
    if (not (v instanceof ViewGroup)): return;
    ViewGroup g = (ViewGroup) v;
    if (not subtreeHasWifiBluetoothLabel(g)): return;
    boolean nestedLabelContainer = False;
    for (int i = 0; i < g.getChildCount(); i++):
      View child = g.getChildAt(i);
      if (child instanceof ViewGroup and subtreeHasWifiBluetoothLabel(child)):
        nestedLabelContainer = True;
        findAndEnlargeWifiBluetoothTiles(child);
    if (not nestedLabelContainer):
      boolean[] imageFound = new boolean[]{False};
      enlargeIconsInsideStatusTile(g, imageFound);
      if (not imageFound[0]): enlargeTextGlyphsInsideStatusTile(g);
      g.setClipChildren(False);
      g.setClipToPadding(False);

  void enlargeWifiBluetoothIcons(View root):
    if (root != None): findAndEnlargeWifiBluetoothTiles(root);

  void styleQuickTextsOnce(View v):
    if (v instanceof ViewGroup):
      ViewGroup vg = (ViewGroup) v;
      vg.setClipChildren(False);
      vg.setClipToPadding(False);
      for (int i = 0; i < vg.getChildCount(); i++):
        View child = vg.getChildAt(i);
        ViewGroup.LayoutParams lp = child.getLayoutParams();
        if (lp != None and lp.width > dp(42) and lp.height > dp(42) and lp.width == lp.height):
          lp.width = dp(42);
          lp.height = dp(42);
          child.setLayoutParams(lp);
        styleQuickTextsOnce(child);
    elif (v instanceof TextView and not (v instanceof EditText)):
      TextView tv = (TextView) v;
      tv.setSingleLine(True);
      tv.setMaxLines(1);
      tv.setIncludeFontPadding(False);
      tv.setEllipsize(android.text.TextUtils.TruncateAt.END);
      float spSize = tv.getTextSize() / getResources().getDisplayMetrics().scaledDensity;
      if (spSize > 11.5f): tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 10.5f);

  void applyLightweightLayoutOnce(boolean force):
    View content = findViewById(android.R.id.content);
    if (content instanceof ViewGroup):
      attachResetNextToEdit((ViewGroup) content);
      tuneMediaPlayIconScale(content);
    enlargeWifiBluetoothIcons(content);
    if (rightColumnLockedOnce and not force):
      return;
    if (quick != None):
      rightColumnLockedOnce = True;
      int fixedQuickH = dp(105);
      quick.setClipChildren(False);
      quick.setClipToPadding(False);
      quick.setMinimumHeight(fixedQuickH);
      quick.setPadding(dp(6), dp(5), dp(6), dp(5));
      styleQuickTextsOnce(quick);
      ViewGroup.LayoutParams qlp = quick.getLayoutParams();
      if (qlp instanceof LinearLayout.LayoutParams):
        LinearLayout.LayoutParams lq = (LinearLayout.LayoutParams) qlp;
        lq.height = fixedQuickH;
        lq.weight = 0f;
        quick.setLayoutParams(lq);
    if (winterCardView != None):
      int fixedWeatherH = dp(74);
      winterCardView.setMinimumHeight(fixedWeatherH);
      ViewGroup.LayoutParams wlp = winterCardView.getLayoutParams();
      if (wlp instanceof LinearLayout.LayoutParams):
        LinearLayout.LayoutParams lw = (LinearLayout.LayoutParams) wlp;
        lw.height = fixedWeatherH;
        lw.weight = 0f;
        winterCardView.setLayoutParams(lw);

  static class NavStep:
    final GeoPoint loc;
    final String instruction;
    final double distM;
    boolean announcedNear = False;
    NavStep(GeoPoint loc, String instruction, double distM):
      this.loc = loc; this.instruction = instruction; this.distM = distM;

  static class PlaceCandidate:
    final String title;
    final String subtitle;
    final GeoPoint pt;
    final double score;
    PlaceCandidate(String title, String subtitle, GeoPoint pt, double score):
      this.title = title; this.subtitle = subtitle; this.pt = pt; this.score = score;

  org.osmdroid.views.overlay.Polyline navRouteLine;
  org.osmdroid.views.overlay.Marker homeMapMarker;
  GeoPoint navTargetPt;
  String navTargetLabel = "";
  String lastSpokenNavQuery = "";
  final java.util.List<NavStep> navSteps = new java.util.ArrayList<>();
  int navStepIdx = 0;
  long lastNavVoiceMs = 0L;
  String lastNavSpoken = "";
  android.speech.tts.TextToSpeech navTts;
  boolean navTtsReady = False;
  boolean navVoiceEnabled = True;
  LinearLayout navBannerBox;
  TextView navBannerTv;
  TextView navVoiceToggleTv;
  EditText activeNavInput;

  boolean isNavVoiceEnabled():
    return getSharedPreferences("home", MODE_PRIVATE).getBoolean("nav_voice_enabled", True);

  void syncNavVoiceToggleUi():
    navVoiceEnabled = isNavVoiceEnabled();
    if (navVoiceToggleTv != None):
      navVoiceToggleTv.setText(navVoiceEnabled ? "🔊 Ses Açık" : "🔇 Ses Kapalı");
      GradientDrawable bg = new GradientDrawable();
      bg.setColor(navVoiceEnabled ? 0xFF0369A1 : 0xFF334155);
      bg.setCornerRadius(dp(14));
      navVoiceToggleTv.setBackground(bg);

  void toggleNavVoiceEnabled():
    boolean next = not isNavVoiceEnabled();
    getSharedPreferences("home", MODE_PRIVATE).edit().putBoolean("nav_voice_enabled", next).commit();
    navVoiceEnabled = next;
    syncNavVoiceToggleUi();
    if (not next and navTts != None):
      try: navTts.stop(); except Exception ignored: pass
    Toast.makeText(this, next ? "Sesli navigasyon açıldı" : "Sesli navigasyon kapatıldı", Toast.LENGTH_SHORT).show();

  String formatNavInstructionWithArrow(String rawInstruction):
    String txt = rawInstruction == None ? "" : rawInstruction.trim();
    if (txt.isEmpty()): return "↑ Düz devam edin";
    String low = txt.toLowerCase(java.util.Locale.ROOT);
    if (low.startsWith("↰") or low.startsWith("↱") or low.startsWith("↩") or low.startsWith("⟳") or low.startsWith("↑")):
      return txt;
    if (low.contains("sola")): return "↰ " + txt;
    if (low.contains("sağa")): return "↱ " + txt;
    if (low.contains("u dönüş")): return "↩ " + txt;
    if (low.contains("kavşak")): return "⟳ " + txt;
    return "↑ " + txt;

  GeoPoint getSavedHomePoint():
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    if (not sp.getBoolean("home_saved", False)): return None;
    try:
      double lat = Double.parseDouble(sp.getString("home_lat", "0"));
      double lon = Double.parseDouble(sp.getString("home_lon", "0"));
      if (Math.abs(lat) < 0.0001 and Math.abs(lon) < 0.0001): return None;
      return new GeoPoint(lat, lon);
    except Exception ignored: return None;

  String getSavedHomeLabel():
    String lbl = getSharedPreferences("home", MODE_PRIVATE).getString("home_label", "Evim");
    return (lbl == None or lbl.trim().isEmpty()) ? "Evim" : lbl.trim();

  void refreshHomeMarkerOnMap():
    if (map == None): return;
    GeoPoint hp = getSavedHomePoint();
    if (hp == None):
      if (homeMapMarker != None):
        map.getOverlays().remove(homeMapMarker);
        homeMapMarker = None;
        map.invalidate();
      return;
    if (homeMapMarker == None):
      homeMapMarker = new org.osmdroid.views.overlay.Marker(map);
      homeMapMarker.setAnchor(org.osmdroid.views.overlay.Marker.ANCHOR_CENTER, org.osmdroid.views.overlay.Marker.ANCHOR_BOTTOM);
      android.graphics.Bitmap bm = android.graphics.Bitmap.createBitmap(dp(48), dp(48), android.graphics.Bitmap.Config.ARGB_8888);
      Canvas c = new Canvas(bm);
      Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
      p.setColor(0xFF0284C7);
      c.drawCircle(dp(24), dp(24), dp(22), p);
      p.setColor(0xFFFFFFFF);
      p.setTextSize(dp(22));
      p.setTextAlign(Paint.Align.CENTER);
      c.drawText("🏠", dp(24), dp(32), p);
      homeMapMarker.setIcon(new android.graphics.drawable.BitmapDrawable(getResources(), bm));
      map.getOverlays().add(homeMapMarker);
    homeMapMarker.setPosition(hp);
    homeMapMarker.setTitle("Evim: " + getSavedHomeLabel());
    map.invalidate();

  void saveHomeLocation(GeoPoint pt, String label):
    if (pt == None): return;
    String clean = (label == None or label.trim().isEmpty()) ? "Evim" : label.trim();
    getSharedPreferences("home", MODE_PRIVATE).edit()
        .putBoolean("home_saved", True)
        .putString("home_lat", String.valueOf(pt.getLatitude()))
        .putString("home_lon", String.valueOf(pt.getLongitude()))
        .putString("home_label", clean).commit();
    refreshHomeMarkerOnMap();
    if (map != None):
      map.getController().animateTo(pt);
    Toast.makeText(this, "Evim haritada işaretlendi: " + clean, Toast.LENGTH_SHORT).show();

  void saveCurrentLocationAsHome():
    GeoPoint pt = getBestGpsOrMapPoint();
    saveHomeLocation(pt, "Evim");

  void ensureNavTts():
    if (navTts != None): return;
    try:
      navTts = new android.speech.tts.TextToSpeech(this, status ->:
        if (status == android.speech.tts.TextToSpeech.SUCCESS and navTts != None):
          int r = navTts.setLanguage(new java.util.Locale("tr", "TR"));
          if (r == android.speech.tts.TextToSpeech.LANG_MISSING_DATA or r == android.speech.tts.TextToSpeech.LANG_NOT_SUPPORTED):
            navTts.setLanguage(java.util.Locale.getDefault());
          navTts.setSpeechRate(1.02f);
          navTtsReady = True;
      );
    except Exception ignored: pass

  void speakNav(String msg, boolean force):
    if (not isNavVoiceEnabled()): return;
    if (msg == None or msg.trim().isEmpty()): return;
    long now = SystemClock.uptimeMillis();
    if (not force and msg.equals(lastNavSpoken) and (now - lastNavVoiceMs) < 12000L): return;
    if (not force and (now - lastNavVoiceMs) < 3200L): return;
    lastNavSpoken = msg;
    lastNavVoiceMs = now;
    ensureNavTts();
    if (navTts != None and navTtsReady):
      try: navTts.speak(msg, android.speech.tts.TextToSpeech.QUEUE_FLUSH, None, "nav_step"); except Exception ignored: pass

  String translateManeuverTr(String type, String modifier, String road):
    String r = (road != None and not road.trim().isEmpty() and not road.equals("-")) ? (" " + road.trim() + " yönünde") : "";
    String m = modifier != None ? modifier.toLowerCase(java.util.Locale.ROOT) : "";
    String t = type != None ? type.toLowerCase(java.util.Locale.ROOT) : "";
    if ("arrive".equals(t)): return "Hedefe ulaştınız";
    if ("depart".equals(t)): return "↑ Yola çıkın" + r;
    if ("roundabout".equals(t) or "rotary".equals(t)): return "⟳ Kavşağa girin" + r;
    if (m.contains("sharp left")): return "↰ Keskin sola dönün" + r;
    if (m.contains("slight left")): return "↰ Hafif sola dönün" + r;
    if (m.contains("left")): return "↰ Sola dönün" + r;
    if (m.contains("sharp right")): return "↱ Keskin sağa dönün" + r;
    if (m.contains("slight right")): return "↱ Hafif sağa dönün" + r;
    if (m.contains("right")): return "↱ Sağa dönün" + r;
    if (m.contains("uturn")): return "↩ U dönüşü yapın" + r;
    return "↑ Düz devam edin" + r;

  void ensureNavBanner():
    if (navBannerBox != None or map == None or not (map.getParent() instanceof FrameLayout)): return;
    FrameLayout parent = (FrameLayout) map.getParent();
    navBannerBox = new LinearLayout(this);
    navBannerBox.setOrientation(LinearLayout.HORIZONTAL);
    navBannerBox.setGravity(Gravity.CENTER_VERTICAL);
    navBannerBox.setPadding(dp(18), dp(12), dp(14), dp(12));
    navBannerBox.setVisibility(View.GONE);
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xF00F172A);
    bg.setCornerRadius(dp(18));
    bg.setStroke(dp(2), 0xFF38BDF8);
    navBannerBox.setBackground(bg);
    navBannerBox.setElevation(dp(8));

    navBannerTv = new TextView(this);
    navBannerTv.setTextColor(0xFFFFFFFF);
    navBannerTv.setTextSize(21);
    navBannerTv.setTypeface(navBannerTv.getTypeface(), android.graphics.Typeface.BOLD);
    navBannerTv.setMaxLines(2);
    navBannerBox.addView(navBannerTv, new LinearLayout.LayoutParams(0, -2, 1f));

    navVoiceToggleTv = new TextView(this);
    navVoiceToggleTv.setTextColor(0xFFFFFFFF);
    navVoiceToggleTv.setTextSize(15);
    navVoiceToggleTv.setTypeface(navVoiceToggleTv.getTypeface(), android.graphics.Typeface.BOLD);
    navVoiceToggleTv.setGravity(Gravity.CENTER);
    navVoiceToggleTv.setMinHeight(dp(56));
    navVoiceToggleTv.setPadding(dp(16), dp(10), dp(16), dp(10));
    LinearLayout.LayoutParams vtLp = new LinearLayout.LayoutParams(-2, -2);
    vtLp.leftMargin = dp(12);
    navBannerBox.addView(navVoiceToggleTv, vtLp);
    press(navVoiceToggleTv);
    navVoiceToggleTv.setOnClickListener(v -> toggleNavVoiceEnabled());
    syncNavVoiceToggleUi();

    FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-1, -2);
    lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL;
    lp.topMargin = dp(10);
    lp.leftMargin = dp(14);
    lp.rightMargin = dp(14);
    parent.addView(navBannerBox, lp);

    navBannerTv.setOnClickListener(v ->:
      if (not navSteps.isEmpty() and navStepIdx < navSteps.size()): speakNav(navSteps.get(navStepIdx).instruction, True);
    );
    navBannerBox.setOnLongClickListener(v ->:
      clearNavRoute();
      Toast.makeText(this, "Rota kapatıldı", Toast.LENGTH_SHORT).show();
      return True;
    );

  void updateLiveNavGuidance():
    refreshHomeMarkerOnMap();
    if (navSteps.isEmpty() or navTargetPt == None): return;
    ensureNavBanner();
    syncNavVoiceToggleUi();
    GeoPoint cur = getBestGpsOrMapPoint();
    while (navStepIdx < navSteps.size() - 1 and cur.distanceToAsDouble(navSteps.get(navStepIdx).loc) < 28.0): navStepIdx++;
    NavStep step = navSteps.get(Math.min(navStepIdx, navSteps.size() - 1));
    double distM = cur.distanceToAsDouble(step.loc);
    double remKm = cur.distanceToAsDouble(navTargetPt) / 1000.0;
    String distStr = distM >= 1000 ? String.format(java.util.Locale.getDefault(), "%.1f km", distM / 1000.0)
        : String.format(java.util.Locale.getDefault(), "%.0f m", Math.max(10.0, distM));
    String prettyStep = formatNavInstructionWithArrow(step.instruction);
    if (navBannerBox != None and navBannerTv != None):
      navBannerBox.setVisibility(View.VISIBLE);
      navBannerTv.setText(String.format(java.util.Locale.getDefault(), "%s • %s sonra  |  Hedef: %.1f km", prettyStep, distStr, remKm));
    if (distM < 130.0 and not step.announcedNear):
      step.announcedNear = True;
      speakNav((distM > 25.0 ? (Math.round(distM / 10.0) * 10) + " metre sonra " : "") + step.instruction, False);
    if (cur.distanceToAsDouble(navTargetPt) < 35.0):
      speakNav("Hedefe ulaştınız", True);
      clearNavRoute();

  void clearNavRoute():
    navTargetPt = None;
    navTargetLabel = "";
    navSteps.clear();
    navStepIdx = 0;
    if (map != None and navRouteLine != None):
      map.getOverlays().remove(navRouteLine);
      navRouteLine = None;
      map.invalidate();
    if (navBannerBox != None): navBannerBox.setVisibility(View.GONE);

  void applyDirectLocalRoute(final GeoPoint fromPt, final GeoPoint toPt, final String label, final boolean offlineFallback):
    if (map == None or fromPt == None or toPt == None): return;
    java.util.List<GeoPoint> pts = new java.util.ArrayList<>();
    pts.add(fromPt);
    pts.add(toPt);
    double distKm = fromPt.distanceToAsDouble(toPt) / 1000.0;
    double durMin = Math.max(1.0, (distKm / 55.0) * 60.0);
    navSteps.clear();
    navSteps.add(new NavStep(toPt, "↑ " + label + " yönüne ilerleyin", distKm * 1000.0));
    navStepIdx = 0;
    lastNavSpoken = "";
    if (navRouteLine != None): map.getOverlays().remove(navRouteLine);
    navRouteLine = new org.osmdroid.views.overlay.Polyline();
    navRouteLine.setPoints(pts);
    navRouteLine.getOutlinePaint().setColor(0xFF38BDF8);
    navRouteLine.getOutlinePaint().setStrokeWidth(dp(8f));
    map.getOverlays().add(navRouteLine);
    refreshHomeMarkerOnMap();
    following = False;
    map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), True, dp(64));
    map.invalidate();
    updateLiveNavGuidance();
    String infoMsg = String.format(java.util.Locale.getDefault(), "%s • %.1f km • ~%.0f dk", label, distKm, durMin);
    if (offlineFallback): infoMsg = "Çevrimdışı/yerel rota: " + infoMsg;
    speakNav(label + " rotası başlatıldı. Hedefe " + String.format(java.util.Locale.getDefault(), "%.1f kilometre", distKm), True);
    Toast.makeText(this, infoMsg, Toast.LENGTH_LONG).show();

  void searchAndNavigateQuery(final String q):
    if (q == None or q.trim().isEmpty()): return;
    final String cleanQ = q.trim();
    lastSpokenNavQuery = cleanQ;
    getSharedPreferences("home", MODE_PRIVATE).edit().putString("last_nav_query", cleanQ).commit();
    if (activeNavInput != None):
      try:
        activeNavInput.setText(cleanQ);
        activeNavInput.setSelection(cleanQ.length());
      except Exception ignored: pass
    final GeoPoint startPt = getBestGpsOrMapPoint();
    Toast.makeText(this, cleanQ + " aranıyor...", Toast.LENGTH_SHORT).show();
    new Thread(() ->:
      final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(cleanQ, startPt);
      ui.post(() ->:
        if (cands.isEmpty()):
          GeoPoint fallbackPt = (map != None) ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : startPt;
          navTargetPt = fallbackPt;
          navTargetLabel = cleanQ;
          applyDirectLocalRoute(startPt, fallbackPt, cleanQ, True);
        elif (cands.size() == 1):
          navTargetPt = cands.get(0).pt;
          navTargetLabel = cands.get(0).title;
          fetchAndDrawOsrmRoute(startPt, cands.get(0).pt, cands.get(0).title);
        else:
          showCandidatePicker(cleanQ, startPt, cands);
      );
    ).start();

  java.util.List<PlaceCandidate> searchPlacesNominatim(String query, GeoPoint refPt):
    java.util.List<PlaceCandidate> out = new java.util.ArrayList<>();
    try:
      double dLat = 0.75, dLon = 0.95;
      String bias = String.format(java.util.Locale.US, "&viewbox=%.4f,%.4f,%.4f,%.4f",
          refPt.getLongitude() - dLon, refPt.getLatitude() + dLat, refPt.getLongitude() + dLon, refPt.getLatitude() - dLat);
      String u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&addressdetails=1&accept-language=tr"
          + bias + "&q=" + java.net.URLEncoder.encode(query, "UTF-8");
      java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
      c.setRequestProperty("User-Agent", USER_AGENT);
      c.setConnectTimeout(7000);
      c.setReadTimeout(7000);
      String body;
      try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")):
        body = sc.hasNext() ? sc.next() : "[]";
      org.json.JSONArray arr = new org.json.JSONArray(body);
      for (int i = 0; i < arr.length(); i++):
        JSONObject o = arr.getJSONObject(i);
        GeoPoint gp = new GeoPoint(o.getDouble("lat"), o.getDouble("lon"));
        String disp = o.optString("display_name", query);
        String[] parts = disp.split(",");
        String title = parts.length > 0 ? parts[0].trim() : query;
        StringBuilder sub = new StringBuilder();
        for (int p = 1; p < Math.min(parts.length, 4); p++):
          if (sub.length() > 0): sub.append(", ");
          sub.append(parts[p].trim());
        String lowerAll = disp.toLowerCase(java.util.Locale.ROOT);
        double score = -(refPt.distanceToAsDouble(gp) / 1000.0);
        if (lowerAll.contains("bozüyük") or lowerAll.contains("bilecik")): score += 260.0;
        elif (lowerAll.contains("eskişehir") or lowerAll.contains("kütahya") or lowerAll.contains("bursa")): score += 110.0;
        out.add(new PlaceCandidate(title, sub.toString(), gp, score));
      Collections.sort(out, (a, b) -> Double.compare(b.score, a.score));
    except Exception ignored: pass
    return out;

  void fetchAndDrawOsrmRoute(final GeoPoint fromPt, final GeoPoint toPt, final String label):
    new Thread(() ->:
      final java.util.List<GeoPoint> pts = new java.util.ArrayList<>();
      final java.util.List<NavStep> steps = new java.util.ArrayList<>();
      final double[] stats = new double[]{0.0, 0.0};
      String[] endpoints = new String[]{
          "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true",
          "https://routing.openstreetmap.de/routed-car/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true"
      };
      for (String tpl : endpoints):
        if (not pts.isEmpty()): break;
        try:
          String urlStr = String.format(java.util.Locale.US, tpl,
              fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
          java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
          conn.setRequestProperty("User-Agent", "Mozilla/5.0 (Android) SahinLauncher/1.0");
          conn.setConnectTimeout(9000);
          conn.setReadTimeout(9000);
          int code = conn.getResponseCode();
          if (code < 200 or code >= 300):
            conn.disconnect();
            continue;
          String body;
          try (InputStream in = conn.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")):
            body = sc.hasNext() ? sc.next() : "";
          conn.disconnect();
          org.json.JSONArray routes = new JSONObject(body).optJSONArray("routes");
          if (routes != None and routes.length() > 0):
            JSONObject r0 = routes.getJSONObject(0);
            stats[0] = r0.optDouble("distance", 0.0) / 1000.0;
            stats[1] = r0.optDouble("duration", 0.0) / 60.0;
            JSONObject geom = r0.optJSONObject("geometry");
            org.json.JSONArray coords = geom != None ? geom.optJSONArray("coordinates") : None;
            if (coords != None):
              for (int i = 0; i < coords.length(); i++):
                org.json.JSONArray c = coords.getJSONArray(i);
                pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
            steps.clear();
            org.json.JSONArray legs = r0.optJSONArray("legs");
            if (legs != None and legs.length() > 0):
              org.json.JSONArray stArr = legs.getJSONObject(0).optJSONArray("steps");
              if (stArr != None):
                for (int s = 0; s < stArr.length(); s++):
                  JSONObject st = stArr.getJSONObject(s);
                  JSONObject man = st.optJSONObject("maneuver");
                  GeoPoint sPt = toPt;
                  org.json.JSONArray locArr = man != None ? man.optJSONArray("location") : None;
                  if (locArr != None and locArr.length() >= 2): sPt = new GeoPoint(locArr.getDouble(1), locArr.getDouble(0));
                  steps.add(new NavStep(sPt,
                      translateManeuverTr(man != None ? man.optString("type", "") : "",
                          man != None ? man.optString("modifier", "") : "", st.optString("name", "")),
                      st.optDouble("distance", 0.0)));
        except Exception ignored: pass
      if (pts.isEmpty() and tryValhallaRoadRoute(fromPt, toPt, pts, steps, stats)):
        pass
      final double fDist = stats[0], fDur = stats[1];
      ui.post(() ->:
        if (map == None): return;
        if (pts.isEmpty()):
          applyDirectLocalRoute(fromPt, toPt, label, True);
          return;
        navSteps.clear();
        navSteps.addAll(steps);
        navStepIdx = 0;
        lastNavSpoken = "";
        if (navRouteLine != None): map.getOverlays().remove(navRouteLine);
        navRouteLine = new org.osmdroid.views.overlay.Polyline();
        navRouteLine.setPoints(pts);
        navRouteLine.getOutlinePaint().setColor(0xFF38BDF8);
        navRouteLine.getOutlinePaint().setStrokeWidth(dp(8f));
        map.getOverlays().add(navRouteLine);
        refreshHomeMarkerOnMap();
        following = False;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), True, dp(64));
        map.invalidate();
        updateLiveNavGuidance();
        speakNav(label + " rotası hazır. " + (not navSteps.isEmpty() ? navSteps.get(0).instruction : ""), True);
        Toast.makeText(this, String.format(java.util.Locale.getDefault(), "%s • %.1f km • %.0f dk", label, fDist, fDur), Toast.LENGTH_LONG).show();
      );
    ).start();

  void showCandidatePicker(final String rawQuery, final GeoPoint startPt, final java.util.List<PlaceCandidate> items):
    String[] labels = new String[items.size()];
    for (int i = 0; i < items.size(); i++):
      PlaceCandidate c = items.get(i);
      labels[i] = String.format(java.util.Locale.getDefault(), "%s%s • %.0f km",
          c.title, c.subtitle.isEmpty() ? "" : (" (" + c.subtitle + ")"), c.pt.distanceToAsDouble(startPt) / 1000.0);
    AlertDialog pickDlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Önerilen Yerler: " + rawQuery)
        .setItems(labels, (dlg, which) ->:
          PlaceCandidate chosen = items.get(which);
          navTargetPt = chosen.pt;
          navTargetLabel = chosen.title;
          fetchAndDrawOsrmRoute(startPt, chosen.pt, chosen.title);
        )
        .setNegativeButton(R.string.cancel, None)
        .create();
    pickDlg.setOnDismissListener(x -> immersive());
    pickDlg.show();

  TextView makeNavChipBtn(String label, int bgColor, View.OnClickListener onClick):
    TextView tv = new TextView(this);
    tv.setText(label);
    tv.setTextColor(0xFFFFFFFF);
    tv.setTextSize(17);
    tv.setTypeface(tv.getTypeface(), android.graphics.Typeface.BOLD);
    tv.setGravity(Gravity.CENTER);
    tv.setMinHeight(dp(64));
    tv.setPadding(dp(18), dp(14), dp(18), dp(14));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(bgColor);
    bg.setCornerRadius(dp(16));
    tv.setBackground(bg);
    press(tv);
    tv.setOnClickListener(onClick);
    return tv;

  void openWhereToDialog():
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(True);
    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(26), dp(22), dp(26), dp(22));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));
    final AlertDialog[] dlgRef = new AlertDialog[1];

    LinearLayout searchRow = new LinearLayout(this);
    searchRow.setOrientation(LinearLayout.HORIZONTAL);
    searchRow.setGravity(Gravity.CENTER_VERTICAL);
    final EditText input = new EditText(this);
    activeNavInput = input;
    input.setSingleLine(True);
    input.setTextSize(20);
    input.setMinHeight(dp(66));
    input.setPadding(dp(16), dp(12), dp(16), dp(12));
    input.setHint("Yer ara veya adres gir...");
    String initialQ = not lastSpokenNavQuery.isEmpty() ? lastSpokenNavQuery : sp.getString("last_nav_query", "");
    input.setText(initialQ);
    if (not initialQ.isEmpty()): input.setSelection(initialQ.length());
    searchRow.addView(input, new LinearLayout.LayoutParams(0, -2, 1f));

    TextView searchBtn = makeNavChipBtn("Ara", 0xFF2563EB, v ->:
      final String q = input.getText().toString().trim();
      if (q.isEmpty()): return;
      if (dlgRef[0] != None): dlgRef[0].dismiss();
      searchAndNavigateQuery(q);
    );
    LinearLayout.LayoutParams sLp = new LinearLayout.LayoutParams(-2, dp(66));
    sLp.leftMargin = dp(14);
    searchRow.addView(searchBtn, sLp);
    box.addView(searchRow, new LinearLayout.LayoutParams(-1, -2));

    GeoPoint savedHome = getSavedHomePoint();
    TextView homeBtn = makeNavChipBtn(
        savedHome != None ? ("🏠 Eve Git (" + getSavedHomeLabel() + ")") : "🏠 Evimi Kaydet",
        savedHome != None ? 0xFF0369A1 : 0xFF065F46,
        v ->:
          GeoPoint hp = getSavedHomePoint();
          if (hp == None):
            saveCurrentLocationAsHome();
            refreshHomeMarkerOnMap();
            if (dlgRef[0] != None): dlgRef[0].dismiss();
            return;
          if (dlgRef[0] != None): dlgRef[0].dismiss();
          GeoPoint startPt = getBestGpsOrMapPoint();
          navTargetPt = hp;
          navTargetLabel = getSavedHomeLabel();
          fetchAndDrawOsrmRoute(startPt, hp, navTargetLabel);
        );
    homeBtn.setOnLongClickListener(v ->:
      saveCurrentLocationAsHome();
      homeBtn.setText("🏠 Eve Git (" + getSavedHomeLabel() + ")");
      return True;
    );
    LinearLayout.LayoutParams hLp = new LinearLayout.LayoutParams(-1, dp(66));
    hLp.topMargin = dp(18);
    box.addView(homeBtn, hLp);

    LinearLayout bottomRow = new LinearLayout(this);
    bottomRow.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams bLp = new LinearLayout.LayoutParams(-1, -2);
    bLp.topMargin = dp(16);
    bottomRow.addView(makeNavChipBtn("📍 Ev Konumunu Güncelle", 0xFF334155, v ->:
      saveCurrentLocationAsHome();
      homeBtn.setText("🏠 Eve Git (" + getSavedHomeLabel() + ")");
    ), new LinearLayout.LayoutParams(0, dp(62), 1f));
    TextView closeBtn = makeNavChipBtn(navRouteLine != None ? "🗑 Rotayı Sil" : "✕ Kapat", 0xFF991B1B, v ->:
      if (navRouteLine != None): clearNavRoute();
      if (dlgRef[0] != None): dlgRef[0].dismiss();
    );
    LinearLayout.LayoutParams cLp = new LinearLayout.LayoutParams(0, dp(62), 0.85f);
    cLp.leftMargin = dp(14);
    bottomRow.addView(closeBtn, cLp);
    box.addView(bottomRow, bLp);

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Nereye Gitmek İstiyorsun?")
        .setView(scroller)
        .create();
    dlgRef[0] = dlg;
    dlg.setOnDismissListener(x -> immersive());
    dlg.show();
    if (dlg.getWindow() != None):
      int w = getResources().getDisplayMetrics().widthPixels;
      if (w > 0):
        dlg.getWindow().setLayout(Math.min(w - dp(48), dp(720)), android.view.WindowManager.LayoutParams.WRAP_CONTENT);

  boolean tryValhallaRoadRoute(final GeoPoint fromPt, final GeoPoint toPt,
      final java.util.List<GeoPoint> pts, final java.util.List<NavStep> steps, final double[] stats):
    java.net.HttpURLConnection conn = None;
    try:
      conn = (java.net.HttpURLConnection) new java.net.URL("https://valhalla1.openstreetmap.de/route").openConnection();
      conn.setRequestMethod("POST"); conn.setDoOutput(True);
      conn.setConnectTimeout(12000); conn.setReadTimeout(18000);
      conn.setRequestProperty("User-Agent", "SahinLauncher/1.0 (Android navigation)");
      conn.setRequestProperty("X-Client-Id", "sahin-launcher-android");
      conn.setRequestProperty("Accept", "application/json");
      conn.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
      JSONObject req = new JSONObject(); org.json.JSONArray locs = new org.json.JSONArray();
      JSONObject a = new JSONObject(); a.put("lat", fromPt.getLatitude()); a.put("lon", fromPt.getLongitude()); locs.put(a);
      JSONObject b = new JSONObject(); b.put("lat", toPt.getLatitude()); b.put("lon", toPt.getLongitude()); locs.put(b);
      req.put("locations", locs); req.put("costing", "auto"); req.put("format", "osrm");
      req.put("shape_format", "geojson"); req.put("directions_type", "instructions"); req.put("units", "kilometers");
      try (java.io.OutputStream os = conn.getOutputStream()): os.write(req.toString().getBytes("UTF-8")); os.flush();
      int code = conn.getResponseCode();
      java.io.InputStream stream = (code >= 200 and code < 300) ? conn.getInputStream() : conn.getErrorStream();
      if (stream == None): return False;
      String body;
      try (InputStream in = stream; Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")):
        body = sc.hasNext() ? sc.next() : "";
      if (code < 200 or code >= 300 or body.isEmpty()): return False;
      JSONObject root = new JSONObject(body); org.json.JSONArray routes = root.optJSONArray("routes");
      if (routes == None or routes.length() == 0): return False;
      JSONObject route = routes.getJSONObject(0);
      stats[0] = route.optDouble("distance", 0.0) / 1000.0; stats[1] = route.optDouble("duration", 0.0) / 60.0;
      JSONObject geom = route.optJSONObject("geometry"); org.json.JSONArray coords = geom != None ? geom.optJSONArray("coordinates") : None;
      if (coords == None or coords.length() < 2): return False;
      for (int i = 0; i < coords.length(); i++):
        org.json.JSONArray c = coords.getJSONArray(i);
        if (c.length() >= 2): pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
      org.json.JSONArray legs = route.optJSONArray("legs");
      if (legs != None and legs.length() > 0):
        org.json.JSONArray arr = legs.getJSONObject(0).optJSONArray("steps");
        if (arr != None):
          for (int i = 0; i < arr.length(); i++):
            JSONObject st = arr.getJSONObject(i); JSONObject man = st.optJSONObject("maneuver"); GeoPoint point = toPt;
            org.json.JSONArray loc = man != None ? man.optJSONArray("location") : None;
            if (loc != None and loc.length() >= 2): point = new GeoPoint(loc.getDouble(1), loc.getDouble(0));
            steps.add(new NavStep(point, translateManeuverTr(man != None ? man.optString("type", "") : "", man != None ? man.optString("modifier", "") : "", st.optString("name", "")), st.optDouble("distance", 0.0)));
      return pts.size() >= 2;
    except Exception ignored:
      return False;
    finally:
      if (conn != None):
        try: conn.disconnect(); except Exception ignored: pass

  float getLiveGpsSpeedMps():
    android.location.Location best = None;
    long nowNs = android.os.SystemClock.elapsedRealtimeNanos();
    try:
      if (lastLoc != None):
        long age = (nowNs - lastLoc.getElapsedRealtimeNanos()) / 1000000L;
        if (age >= 0L and age <= 12000L and lastLoc.hasSpeed()): best = new android.location.Location(lastLoc);
    except Exception ignored: pass
    if (best == None):
      try:
        boolean granted = android.os.Build.VERSION.SDK_INT < 23
            or checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED
            or checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED;
        if (granted):
          android.location.LocationManager lm = (android.location.LocationManager) getSystemService(Context.LOCATION_SERVICE);
          if (lm != None):
            android.location.Location gps = None, net = None;
            try: gps = lm.getLastKnownLocation(android.location.LocationManager.GPS_PROVIDER); except Exception ignored: pass
            try: net = lm.getLastKnownLocation(android.location.LocationManager.NETWORK_PROVIDER); except Exception ignored: pass
            if (gps != None and gps.hasSpeed()): best = gps;
            if (net != None and net.hasSpeed()):
              long gpsAge = best == None ? Long.MAX_VALUE : Math.abs(nowNs - best.getElapsedRealtimeNanos());
              long netAge = Math.abs(nowNs - net.getElapsedRealtimeNanos());
              if (best == None or (netAge < gpsAge and netAge < 12000000000L)): best = net;
      except Exception ignored: pass
    if (best == None): return 0f;
    try:
      long age = (nowNs - best.getElapsedRealtimeNanos()) / 1000000L;
      if (age < 0L or age > 12000L): return 0f;
      long sample = best.getElapsedRealtimeNanos();
      float speed = best.hasSpeed() ? best.getSpeed() : 0f;
      if (speed < 0.35f and lastMotionLocation != None and sample > lastMotionLocationElapsedNs):
        float sec = (sample - lastMotionLocationElapsedNs) / 1000000000f;
        float meters = lastMotionLocation.distanceTo(best);
        if (sec >= 0.4f and sec <= 12f and meters >= 2f): speed = meters / sec;
      if (sample > lastMotionLocationElapsedNs):
        lastMotionLocation = new android.location.Location(best);
        lastMotionLocationElapsedNs = sample;
      if (Float.isNaN(speed) or Float.isInfinite(speed) or speed < 0f or speed > MAX_SANE_SPEED_MPS): return 0f;
      return speed;
    except Exception ignored:
      return 0f;

def patch_wifi_bt_voice_fixes(src: str) -> str:
    if "SAHIN_WIFI_BT_ICON_SIZE_V2" not in src:
        helper = r"""
  // SAHIN_WIFI_BT_ICON_SIZE_V2
  boolean subtreeHasWifiBluetoothLabel(View v) {
    if (v == null) return false;
    if (v instanceof TextView) {
      String t = ((TextView) v).getText() == null ? "" : ((TextView) v).getText().toString().toLowerCase(java.util.Locale.ROOT);
      if (t.contains("wi-fi") || t.contains("wifi") || t.contains("bluetooth") || t.equals("bt")) return true;
    }
    CharSequence d = v.getContentDescription();
    if (d != null) { String x = d.toString().toLowerCase(java.util.Locale.ROOT); if (x.contains("wi-fi") || x.contains("wifi") || x.contains("bluetooth")) return true; }
    if (v instanceof ViewGroup) { ViewGroup g=(ViewGroup)v; for(int i=0;i<g.getChildCount();i++) if(subtreeHasWifiBluetoothLabel(g.getChildAt(i))) return true; }
    return false;
  }
  void enlargeWifiTileIcons(View v) {
    if (!(v instanceof ViewGroup) || !subtreeHasWifiBluetoothLabel(v)) return;
    ViewGroup g=(ViewGroup)v; boolean nested=false;
    for(int i=0;i<g.getChildCount();i++) { View c=g.getChildAt(i); if(c instanceof ViewGroup && subtreeHasWifiBluetoothLabel(c)) { nested=true; enlargeWifiTileIcons(c); } }
    if(!nested) enlargeWifiTileGlyphs(g);
  }
  void enlargeWifiTileGlyphs(View v) {
    if(v instanceof ImageView) { ImageView iv=(ImageView)v; if(iv.getDrawable()!=null) { ViewGroup.LayoutParams p=iv.getLayoutParams(); if(p!=null){p.width=Math.max(p.width>0?p.width:0,dp(34));p.height=Math.max(p.height>0?p.height:0,dp(34));iv.setLayoutParams(p);} iv.setScaleType(ImageView.ScaleType.FIT_CENTER); } return; }
    if(v instanceof TextView && !(v instanceof EditText)) { TextView t=(TextView)v; String x=t.getText()==null?"":t.getText().toString().trim().toLowerCase(java.util.Locale.ROOT); if(!x.equals("wi-fi")&&!x.equals("wifi")&&!x.equals("bluetooth")&&!x.equals("bt")&&!x.isEmpty()&&x.length()<=4){t.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP,27f);t.setGravity(Gravity.CENTER);} return; }
    if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)enlargeWifiTileGlyphs(g.getChildAt(i));}
"""
        m = re.search(r"(?:protected|public)\s+void\s+onResume\s*\(\s*\)\s*\{", src)
        if m:
            src = src[:m.start()] + helper + "\n" + src[m.start():]
    if "enlargeWifiTileIcons(" in src and "enlargeWifiTileIcons(findViewById(android.R.id.content))" not in src:
        src = re.sub(r"((?:protected|public)\s+void\s+onResume\s*\(\s*\)\s*\{)",
                     r"\1\n    enlargeWifiTileIcons(findViewById(android.R.id.content));", src, count=1)

    for marker in ("// SAHIN_VOICE_SEARCH_RESULT_V2", "// SAHIN_VOICE_SEARCH_RESULT_V3", "// SAHIN_VOICE_SEARCH_RESULT_V4"):
        while marker in src:
            mi = src.index(marker)
            oi = src.find("if (requestCode == 9401)", mi)
            if oi < 0:
                src = src[:mi] + src[mi + len(marker):]
                continue
            brace = src.find("{", oi)
            if brace < 0:
                break
            depth = 0
            close = None
            for j in range(brace, len(src)):
                if src[j] == "{": depth += 1
                elif src[j] == "}":
                    depth -= 1
                    if depth == 0:
                        close = j + 1
                        break
            if close is None:
                break
            a = mi
            while a > 0 and src[a-1] in " \t": a -= 1
            b = close
            while b < len(src) and src[b] in " \t": b += 1
            if b < len(src) and src[b] == "\n": b += 1
            src = src[:a] + src[b:]

    return src


def patch_navigation_and_car_java(src: str) -> str:
    helper = r"""
  boolean tryValhallaRoadRoute(final GeoPoint fromPt, final GeoPoint toPt,
      final java.util.List<GeoPoint> pts, final java.util.List<NavStep> steps, final double[] stats) {
    java.net.HttpURLConnection conn = null;
    try {
      conn = (java.net.HttpURLConnection) new java.net.URL("https://valhalla1.openstreetmap.de/route").openConnection();
      conn.setRequestMethod("POST"); conn.setDoOutput(true);
      conn.setConnectTimeout(12000); conn.setReadTimeout(18000);
      conn.setRequestProperty("User-Agent", "SahinLauncher/1.0 (Android navigation)");
      conn.setRequestProperty("X-Client-Id", "sahin-launcher-android");
      conn.setRequestProperty("Accept", "application/json");
      conn.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
      JSONObject req = new JSONObject(); org.json.JSONArray locs = new org.json.JSONArray();
      JSONObject a = new JSONObject(); a.put("lat", fromPt.getLatitude()); a.put("lon", fromPt.getLongitude()); locs.put(a);
      JSONObject b = new JSONObject(); b.put("lat", toPt.getLatitude()); b.put("lon", toPt.getLongitude()); locs.put(b);
      req.put("locations", locs); req.put("costing", "auto"); req.put("format", "osrm");
      req.put("shape_format", "geojson"); req.put("directions_type", "instructions"); req.put("units", "kilometers");
      try (java.io.OutputStream os = conn.getOutputStream()) { os.write(req.toString().getBytes("UTF-8")); os.flush(); }
      int code = conn.getResponseCode();
      java.io.InputStream stream = (code >= 200 && code < 300) ? conn.getInputStream() : conn.getErrorStream();
      if (stream == null) return false; String body;
      try (InputStream in = stream; Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")) { body = sc.hasNext() ? sc.next() : ""; }
      if (code < 200 || code >= 300 || body.isEmpty()) return false;
      JSONObject root = new JSONObject(body); org.json.JSONArray routes = root.optJSONArray("routes");
      if (routes == null || routes.length() == 0) return false; JSONObject route = routes.getJSONObject(0);
      stats[0] = route.optDouble("distance", 0.0) / 1000.0; stats[1] = route.optDouble("duration", 0.0) / 60.0;
      JSONObject geom = route.optJSONObject("geometry"); org.json.JSONArray coords = geom != null ? geom.optJSONArray("coordinates") : null;
      if (coords == null || coords.length() < 2) return false;
      for (int i=0;i<coords.length();i++) { org.json.JSONArray c=coords.getJSONArray(i); if(c.length()>=2) pts.add(new GeoPoint(c.getDouble(1),c.getDouble(0))); }
      org.json.JSONArray legs=route.optJSONArray("legs");
      if(legs!=null && legs.length()>0){ org.json.JSONArray arr=legs.getJSONObject(0).optJSONArray("steps");
        if(arr!=null) for(int i=0;i<arr.length();i++){ JSONObject st=arr.getJSONObject(i); JSONObject man=st.optJSONObject("maneuver"); GeoPoint point=toPt;
          org.json.JSONArray loc=man!=null?man.optJSONArray("location"):null; if(loc!=null&&loc.length()>=2) point=new GeoPoint(loc.getDouble(1),loc.getDouble(0));
          steps.add(new NavStep(point,translateManeuverTr(man!=null?man.optString("type",""):"",man!=null?man.optString("modifier",""):"",st.optString("name","")),st.optDouble("distance",0.0)));
        }
      }
      return pts.size() >= 2;
    } catch (Exception ignored) { return false; }
    finally { if(conn!=null) try { conn.disconnect(); } catch(Exception ignored) {} }
  }
"""
    if "boolean tryValhallaRoadRoute(" not in src:
        m = re.search(r"\bvoid\s+fetchAndDrawOsrmRoute\s*\(", src)
        if m:
            src = src[:m.start()] + helper + "\n" + src[m.start():]
        else:
            last_brace = src.rfind("}")
            if last_brace != -1:
                src = src[:last_brace] + helper + "\n}\n"

    if "tryValhallaRoadRoute(" in src and "class NavStep" not in src:
        nav_step_cls = r"""
  static class NavStep {
    final GeoPoint loc;
    final String instruction;
    final double distM;
    boolean announcedNear = false;
    NavStep(GeoPoint loc, String instruction, double distM) {
      this.loc = loc; this.instruction = instruction; this.distM = distM;
    }
  }
"""
        m_val = re.search(r"\bboolean\s+tryValhallaRoadRoute\s*\(", src)
        if m_val:
            src = src[:m_val.start()] + nav_step_cls + "\n" + src[m_val.start():]

    gps_helper = r"""
  float getLiveGpsSpeedMps() {
    android.location.Location best = null;
    long nowNs = android.os.SystemClock.elapsedRealtimeNanos();
    try { if (lastLoc != null) { long age=(nowNs-lastLoc.getElapsedRealtimeNanos())/1000000L; if(age>=0L&&age<=12000L&&lastLoc.hasSpeed()) best=new android.location.Location(lastLoc); } } catch(Exception ignored) {}
    if(best==null) try {
      boolean granted=android.os.Build.VERSION.SDK_INT<23 || checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION)==android.content.pm.PackageManager.PERMISSION_GRANTED || checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION)==android.content.pm.PackageManager.PERMISSION_GRANTED;
      if(granted){ android.location.LocationManager lm=(android.location.LocationManager)getSystemService(Context.LOCATION_SERVICE); if(lm!=null){ android.location.Location g=null,n=null; try{g=lm.getLastKnownLocation(android.location.LocationManager.GPS_PROVIDER);}catch(Exception ignored){} try{n=lm.getLastKnownLocation(android.location.LocationManager.NETWORK_PROVIDER);}catch(Exception ignored){} if(g!=null&&g.hasSpeed())best=g; if(n!=null&&n.hasSpeed()&&(best==null||Math.abs(nowNs-n.getElapsedRealtimeNanos())<Math.abs(nowNs-best.getElapsedRealtimeNanos())))best=n; } }
    } catch(Exception ignored) {}
    if(best==null)return 0f;
    try { long age=(nowNs-best.getElapsedRealtimeNanos())/1000000L; if(age<0L||age>12000L)return 0f; long sample=best.getElapsedRealtimeNanos(); float speed=best.hasSpeed()?best.getSpeed():0f; if(speed<0.35f&&lastMotionLocation!=null&&sample>lastMotionLocationElapsedNs){float sec=(sample-lastMotionLocationElapsedNs)/1000000000f;float meters=lastMotionLocation.distanceTo(best);if(sec>=0.4f&&sec<=12f&&meters>=2f)speed=meters/sec;} if(sample>lastMotionLocationElapsedNs){lastMotionLocation=new android.location.Location(best);lastMotionLocationElapsedNs=sample;} if(Float.isNaN(speed)||Float.isInfinite(speed)||speed<0f||speed>MAX_SANE_SPEED_MPS)return 0f; return speed; } catch(Exception ignored){return 0f;}
  }
"""
    if "float getLiveGpsSpeedMps()" not in src:
        m = re.search(r"\bvoid\s+updateCarMotion\s*\(", src)
        if m:
            src = src[:m.start()] + gps_helper + "\n" + src[m.start():]
    if "lastMotionLocationElapsedNs" not in src and "  boolean carMoving;" in src:
        src = src.replace("  boolean carMoving;", "  boolean carMoving;\n  android.location.Location lastMotionLocation;\n  long lastMotionLocationElapsedNs = 0L;", 1)
    if "lastMps = getLiveGpsSpeedMps();" not in src:
        src = src.replace("updateCarMotion(lastMps);", "lastMps = getLiveGpsSpeedMps();\n      updateCarMotion(lastMps);", 1)

    src = re.sub(r"[ \t]*CarLightsOverlayView\s+carLightsView\s*;\s*\n", "", src)
    src = re.sub(r"[ \t]*carLightsView\s*=\s*new\s+CarLightsOverlayView\([^)]*\);\s*\n", "", src)
    src = re.sub(r"[ \t]*stage\.addView\(\s*carLightsView[^\n]*\n", "", src)
    src = re.sub(r"[ \t]*if\s*\(\s*carLightsView\s*!=\s*null\s*\)[^\n]*\n", "", src)
    src = re.sub(r"[ \t]*carLightsView\.[^\n]*\n", "", src)
    src = re.sub(r"\n\s*class\s+CarLightsOverlayView\s+extends\s+View\s*\{[\s\S]*?\n  \}", "", src)
    src = re.sub(r"\n\s*void\s+drawBackwardTaillightStreaks\([\s\S]*?\n    \}", "", src)
    src = re.sub(r"[ \t]*drawBackwardTaillightStreaks\([^\n]*\);\s*\n", "", src)

    return src


def patch_home_java():
    for path in ROOT.rglob("Home.java"):
        if "build" in path.parts or ".git" in path.parts:
            continue
        src = path.read_text(encoding="utf-8", errors="ignore")
        src = inject_home_features(src)
        src = patch_wifi_bt_voice_fixes(src)
        src = patch_navigation_and_car_java(src)
        for old, new in PHRASE_REPLACEMENTS.items():
            src = src.replace(old, new)
        path.write_text(src, encoding="utf-8")


def main():
    patch_app_branding_and_permissions()
    sync_car_assets()
    patch_strings_xml()
    patch_home_java()


if __name__ == "__main__":
    main()
