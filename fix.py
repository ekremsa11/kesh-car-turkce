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
    boolean validVal = !v.isEmpty() && !v.startsWith("--");
    if (!validSub && !validVal) return;
    if (s.equals(cachedWeatherSub) && v.equals(cachedWeatherVal)) return;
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
    simMotionActive = enableMotion && mps > 0.05f;
    simSpeedMps = simMotionActive ? Math.min(MAX_SANE_SPEED_MPS, mps) : 0f;
    lightUiHandler.removeCallbacks(simMotionRunnable);
    lastMps = simMotionActive ? simSpeedMps : 0f;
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
    rowSpeed.addView(makeNavChipBtn("🛑 Dur (0)", 0xFF334155, v -> applyTestCarSpeed(0f, false)), new LinearLayout.LayoutParams(0, dp(60), 1));
    TextView b45 = makeNavChipBtn("▶ 45 km/h", 0xFF0369A1, v -> applyTestCarSpeed(12.5f, true));
    LinearLayout.LayoutParams b45Lp = new LinearLayout.LayoutParams(0, dp(60), 1);
    b45Lp.leftMargin = dp(10);
    rowSpeed.addView(b45, b45Lp);
    TextView b110 = makeNavChipBtn("⚡ 110 km/h", 0xFF1D4ED8, v -> applyTestCarSpeed(30.5f, true));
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
        applyTestWeather("Karlı", "-1°", RoadMotionView.FX_SNOW, true)), new LinearLayout.LayoutParams(0, dp(60), 1));
    TextView bRain = makeNavChipBtn("🌧️ Yağmurlu (2°)", 0xFF1E3A8A, v ->
        applyTestWeather("Yağmurlu", "2°", RoadMotionView.FX_RAIN, false));
    LinearLayout.LayoutParams brLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    brLp.leftMargin = dp(10);
    rowW1.addView(bRain, brLp);
    TextView bFog = makeNavChipBtn("🌫️ Sisli (0°)", 0xFF475569, v ->
        applyTestWeather("Sisli", "0°", RoadMotionView.FX_FOG, true));
    LinearLayout.LayoutParams bfLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    bfLp.leftMargin = dp(10);
    rowW1.addView(bFog, bfLp);
    box.addView(rowW1, rw1Lp);

    LinearLayout rowW2 = new LinearLayout(this);
    rowW2.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams rw2Lp = new LinearLayout.LayoutParams(-1, -2);
    rw2Lp.topMargin = dp(10);
    rowW2.addView(makeNavChipBtn("⛅ Parçalı (6°)", 0xFF334155, v ->
        applyTestWeather("Parçalı Bulutlu", "6°", RoadMotionView.FX_NONE, false)), new LinearLayout.LayoutParams(0, dp(60), 1));
    TextView bSun = makeNavChipBtn("☀️ Açık (12°)", 0xFFB45309, v ->
        applyTestWeather("Açık", "12°", RoadMotionView.FX_NONE, false));
    LinearLayout.LayoutParams bsLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    bsLp.leftMargin = dp(10);
    rowW2.addView(bSun, bsLp);
    TextView bExitTest = makeNavChipBtn("⏹ Testten Çık", 0xFF065F46, v -> {
      exitTestModeCompletely();
      if (dlgRef[0] != null) dlgRef[0].dismiss();
    });
    LinearLayout.LayoutParams beLp = new LinearLayout.LayoutParams(0, dp(60), 1);
    beLp.leftMargin = dp(10);
    rowW2.addView(bExitTest, beLp);
    box.addView(rowW2, rw2Lp);

    TextView bClose = makeNavChipBtn("✕ Kapat", 0xFF991B1B, v -> {
      if (dlgRef[0] != null) dlgRef[0].dismiss();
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
  }

  void persistVehicleSectionSnapshot() {
    android.content.SharedPreferences.Editor ed = getSharedPreferences("vehicle_persist", MODE_PRIVATE).edit();
    try {
      android.content.SharedPreferences hsp = getSharedPreferences("home", MODE_PRIVATE);
      for (java.util.Map.Entry<String, ?> entry : hsp.getAll().entrySet()) {
        String k = entry.getKey();
        Object val = entry.getValue();
        if (k == null || val == null) continue;
        String kl = k.toLowerCase(java.util.Locale.ROOT);
        if (kl.contains("car") || kl.contains("vehicle") || kl.contains("plate") || kl.contains("plaka") || kl.contains("color") || kl.contains("renk") || kl.contains("photo")) {
          if (val instanceof String) ed.putString("h_" + k, (String) val);
          else if (val instanceof Integer) ed.putInt("h_" + k, (Integer) val);
          else if (val instanceof Long) ed.putLong("h_" + k, (Long) val);
          else if (val instanceof Float) ed.putFloat("h_" + k, (Float) val);
          else if (val instanceof Boolean) ed.putBoolean("h_" + k, (Boolean) val);
        }
      }
    } catch (Exception ignored) {}
    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()) {
      try {
        f.setAccessible(true);
        String n = f.getName();
        String nl = n.toLowerCase(java.util.Locale.ROOT);
        if (nl.contains("car") || nl.contains("vehicle") || nl.contains("plate") || nl.contains("plaka")) {
          Object v = f.get(this);
          if (v instanceof String) ed.putString("f_" + n, (String) v);
          else if (v instanceof Integer) ed.putInt("f_" + n, (Integer) v);
          else if (v instanceof Long) ed.putLong("f_" + n, (Long) v);
          else if (v instanceof Float) ed.putFloat("f_" + n, (Float) v);
        }
      } catch (Exception ignored) {}
    }
    ed.commit();
  }

  void restoreVehicleSectionSnapshot() {
    android.content.SharedPreferences vsp = getSharedPreferences("vehicle_persist", MODE_PRIVATE);
    if (vsp.getAll().isEmpty()) return;
    try {
      android.content.SharedPreferences.Editor hed = getSharedPreferences("home", MODE_PRIVATE).edit();
      for (java.util.Map.Entry<String, ?> entry : vsp.getAll().entrySet()) {
        String k = entry.getKey();
        Object val = entry.getValue();
        if (k != null && k.startsWith("h_") && val != null) {
          String origKey = k.substring(2);
          if (val instanceof String) hed.putString(origKey, (String) val);
          else if (val instanceof Integer) hed.putInt(origKey, (Integer) val);
          else if (val instanceof Long) hed.putLong(origKey, (Long) val);
          else if (val instanceof Float) hed.putFloat(origKey, (Float) val);
          else if (val instanceof Boolean) hed.putBoolean(origKey, (Boolean) val);
        }
      }
      hed.commit();
    } catch (Exception ignored) {}
    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()) {
      try {
        f.setAccessible(true);
        String key = "f_" + f.getName();
        if (!vsp.contains(key)) continue;
        if (f.getType() == String.class) {
          String sv = vsp.getString(key, null);
          if (sv != null && !sv.isEmpty()) f.set(this, sv);
        } else if (f.getType() == int.class) {
          f.setInt(this, vsp.getInt(key, f.getInt(this)));
        } else if (f.getType() == long.class) {
          f.setLong(this, vsp.getLong(key, f.getLong(this)));
        } else if (f.getType() == float.class) {
          f.setFloat(this, vsp.getFloat(key, f.getFloat(this)));
        }
      } catch (Exception ignored) {}
    }
  }

  void saveTripStateToPrefs(boolean clearAll) {
    if (restoringTripState) return;
    long now = SystemClock.uptimeMillis();
    if (!clearAll && (now - lastTripSaveMs) < 1500L) return;
    lastTripSaveMs = now;
    android.content.SharedPreferences.Editor ed = getSharedPreferences("trip_persist", MODE_PRIVATE).edit();
    if (clearAll) {
      ed.clear().commit();
      return;
    }
    for (String fname : new String[]{"tripDist", "tripMeters", "tripKm", "distanceM", "distMeters"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        double d = (f.getType() == double.class) ? f.getDouble(this)
            : (f.getType() == float.class) ? f.getFloat(this) : 0.0;
        if (d > 0.0 && d < 5000000.0) ed.putString("f_" + fname, String.valueOf(d));
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"maxSpeedMps", "topSpeedMps"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        float fl = (f.getType() == float.class) ? f.getFloat(this)
            : (f.getType() == double.class) ? (float) f.getDouble(this) : 0f;
        float sane = sanitizeTopSpeedMps(fl, false);
        if (sane > 0f) ed.putString("f_" + fname, String.valueOf(sane));
      } catch (Exception ignored) {}
    }
    for (String fname : new String[]{"topSpeedKmh", "maxSpeedKmh"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        float fl = (f.getType() == float.class) ? f.getFloat(this)
            : (f.getType() == double.class) ? (float) f.getDouble(this) : 0f;
        float saneMps = sanitizeTopSpeedMps(fl, true);
        if (saneMps > 0f) ed.putString("f_" + fname, String.valueOf(saneMps * 3.6f));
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
    ed.commit();
    persistVehicleSectionSnapshot();
  }

  void restoreTripStateFromPrefs() {
    restoreVehicleSectionSnapshot();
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
            if (saved <= 0.0 || saved >= 5000000.0) continue;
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
            float saved = sanitizeTopSpeedMps(Double.parseDouble(raw), false);
            if (saved <= 0f) continue;
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(true);
            if (f.getType() == float.class && f.getFloat(this) < saved) f.setFloat(this, saved);
            else if (f.getType() == double.class && f.getDouble(this) < (double) saved) f.setDouble(this, (double) saved);
          } catch (Exception ignored) {}
        }
      }
      for (String fname : new String[]{"topSpeedKmh", "maxSpeedKmh"}) {
        String raw = sp.getString("f_" + fname, null);
        if (raw != null) {
          try {
            float savedMps = sanitizeTopSpeedMps(Double.parseDouble(raw), true);
            float savedKmh = savedMps * 3.6f;
            if (savedKmh <= 0f) continue;
            java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
            f.setAccessible(true);
            if (f.getType() == float.class && f.getFloat(this) < savedKmh) f.setFloat(this, savedKmh);
            else if (f.getType() == double.class && f.getDouble(this) < (double) savedKmh) f.setDouble(this, (double) savedKmh);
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
    exitTestModeCompletely();
    saveTripStateToPrefs(true);
    for (java.lang.reflect.Field f : Home.class.getDeclaredFields()) {
      try {
        f.setAccessible(true);
        String n = f.getName().toLowerCase(java.util.Locale.ROOT);
        if (n.contains("trip") || n.contains("dist") || n.contains("topspeed") || n.contains("maxspeed")
            || n.contains("drivems") || n.contains("movingms") || n.contains("elapsed")) {
          if (n.contains("start")) {
            if (f.getType() == long.class) f.setLong(this, System.currentTimeMillis());
          } else if (f.getType() == double.class) f.setDouble(this, 0.0);
          else if (f.getType() == float.class) f.setFloat(this, 0f);
          else if (f.getType() == long.class) f.setLong(this, 0L);
          else if (f.getType() == int.class) f.setInt(this, 0);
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
  }

  View buildTestMenuBtn() {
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
  }

  void attachResetNextToEdit(ViewGroup rootGroup) {
    if (rootGroup == null) return;
    for (int i = 0; i < rootGroup.getChildCount(); i++) {
      View ch = rootGroup.getChildAt(i);
      if ("reset_trip_next_edit".equals(ch.getTag())) return;
      if (ch instanceof TextView && "Düzenle".contentEquals(((TextView) ch).getText())) {
        if (ch.getParent() instanceof LinearLayout) {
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
        }
      }
      if (ch instanceof ViewGroup) {
        attachResetNextToEdit((ViewGroup) ch);
      }
    }
  }

  void tuneMediaPlayIconScale(View root) {
    if (!(root instanceof ViewGroup)) return;
    ViewGroup g = (ViewGroup) root;
    g.setClipChildren(false);
    g.setClipToPadding(false);
    for (int i = 0; i < g.getChildCount(); i++) {
      View c = g.getChildAt(i);
      if (c instanceof ViewGroup) {
        tuneMediaPlayIconScale(c);
      } else if (c instanceof ImageView) {
        ImageView iv = (ImageView) c;
        ViewGroup.LayoutParams lp = iv.getLayoutParams();
        if (lp != null && lp.width >= dp(36) && lp.width <= dp(76) && lp.height >= dp(36) && lp.height <= dp(76)) {
          iv.setClipToOutline(false);
          iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
          iv.setPadding(dp(6), dp(6), dp(6), dp(6));
          iv.setScaleX(0.90f);
          iv.setScaleY(0.90f);
        }
      }
    }
  }

  // SAHIN_WIFI_BT_ICON_SIZE_V2
  boolean subtreeHasWifiBluetoothLabel(View v) {
    if (v == null) return false;
    if (v instanceof TextView) {
      CharSequence cs = ((TextView) v).getText();
      String t = cs == null ? "" : cs.toString().toLowerCase(java.util.Locale.ROOT);
      if (t.contains("wi-fi") || t.contains("wifi") || t.contains("bluetooth") || t.equals("bt")) return true;
    }
    CharSequence desc = v.getContentDescription();
    if (desc != null) {
      String d = desc.toString().toLowerCase(java.util.Locale.ROOT);
      if (d.contains("wi-fi") || d.contains("wifi") || d.contains("bluetooth")) return true;
    }
    if (v instanceof ViewGroup) {
      ViewGroup g = (ViewGroup) v;
      for (int i = 0; i < g.getChildCount(); i++) {
        if (subtreeHasWifiBluetoothLabel(g.getChildAt(i))) return true;
      }
    }
    return false;
  }

  void enlargeIconsInsideStatusTile(View v, boolean[] foundImage) {
    if (v == null) return;
    if (v instanceof ImageView) {
      ImageView iv = (ImageView) v;
      if (iv.getDrawable() != null) {
        ViewGroup.LayoutParams lp = iv.getLayoutParams();
        if (lp != null) {
          lp.width = Math.max(lp.width > 0 ? lp.width : 0, dp(34));
          lp.height = Math.max(lp.height > 0 ? lp.height : 0, dp(34));
          iv.setLayoutParams(lp);
        }
        iv.setScaleType(ImageView.ScaleType.FIT_CENTER);
        iv.setPadding(dp(2), dp(2), dp(2), dp(2));
        foundImage[0] = true;
      }
      return;
    }
    if (v instanceof ViewGroup) {
      ViewGroup g = (ViewGroup) v;
      for (int i = 0; i < g.getChildCount(); i++) enlargeIconsInsideStatusTile(g.getChildAt(i), foundImage);
    }
  }

  void enlargeTextGlyphsInsideStatusTile(View v) {
    if (v == null) return;
    if (v instanceof TextView && !(v instanceof EditText)) {
      TextView tv = (TextView) v;
      String t = tv.getText() == null ? "" : tv.getText().toString().trim().toLowerCase(java.util.Locale.ROOT);
      boolean label = t.equals("wi-fi") || t.equals("wifi") || t.equals("bluetooth") || t.equals("bt");
      if (!label && !t.isEmpty() && t.length() <= 4) {
        tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 27f);
        tv.setIncludeFontPadding(false);
        tv.setGravity(Gravity.CENTER);
      }
      return;
    }
    if (v instanceof ViewGroup) {
      ViewGroup g = (ViewGroup) v;
      for (int i = 0; i < g.getChildCount(); i++) enlargeTextGlyphsInsideStatusTile(g.getChildAt(i));
    }
  }

  void findAndEnlargeWifiBluetoothTiles(View v) {
    if (!(v instanceof ViewGroup)) return;
    ViewGroup g = (ViewGroup) v;
    if (!subtreeHasWifiBluetoothLabel(g)) return;
    boolean nestedLabelContainer = false;
    for (int i = 0; i < g.getChildCount(); i++) {
      View child = g.getChildAt(i);
      if (child instanceof ViewGroup && subtreeHasWifiBluetoothLabel(child)) {
        nestedLabelContainer = true;
        findAndEnlargeWifiBluetoothTiles(child);
      }
    }
    if (!nestedLabelContainer) {
      boolean[] imageFound = new boolean[]{false};
      enlargeIconsInsideStatusTile(g, imageFound);
      if (!imageFound[0]) enlargeTextGlyphsInsideStatusTile(g);
      g.setClipChildren(false);
      g.setClipToPadding(false);
    }
  }

  void enlargeWifiBluetoothIcons(View root) {
    if (root != null) findAndEnlargeWifiBluetoothTiles(root);
  }

  void styleQuickTextsOnce(View v) {
    if (v instanceof ViewGroup) {
      ViewGroup vg = (ViewGroup) v;
      vg.setClipChildren(false);
      vg.setClipToPadding(false);
      for (int i = 0; i < vg.getChildCount(); i++) {
        View child = vg.getChildAt(i);
        ViewGroup.LayoutParams lp = child.getLayoutParams();
        if (lp != null && lp.width > dp(42) && lp.height > dp(42) && lp.width == lp.height) {
          lp.width = dp(42);
          lp.height = dp(42);
          child.setLayoutParams(lp);
        }
        styleQuickTextsOnce(child);
      }
    } else if (v instanceof TextView && !(v instanceof EditText)) {
      TextView tv = (TextView) v;
      tv.setSingleLine(true);
      tv.setMaxLines(1);
      tv.setIncludeFontPadding(false);
      tv.setEllipsize(android.text.TextUtils.TruncateAt.END);
      float spSize = tv.getTextSize() / getResources().getDisplayMetrics().scaledDensity;
      if (spSize > 11.5f) {
        tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 10.5f);
      }
    }
  }

  void applyLightweightLayoutOnce(boolean force) {
    View content = findViewById(android.R.id.content);
    if (content instanceof ViewGroup) {
      attachResetNextToEdit((ViewGroup) content);
      tuneMediaPlayIconScale(content);
    }
    enlargeWifiBluetoothIcons(content);
    if (rightColumnLockedOnce && !force) {
      return;
    }
    if (quick != null) {
      rightColumnLockedOnce = true;
      int fixedQuickH = dp(105);
      quick.setClipChildren(false);
      quick.setClipToPadding(false);
      quick.setMinimumHeight(fixedQuickH);
      quick.setPadding(dp(6), dp(5), dp(6), dp(5));
      styleQuickTextsOnce(quick);
      ViewGroup.LayoutParams qlp = quick.getLayoutParams();
      if (qlp instanceof LinearLayout.LayoutParams) {
        LinearLayout.LayoutParams lq = (LinearLayout.LayoutParams) qlp;
        lq.height = fixedQuickH;
        lq.weight = 0f;
        quick.setLayoutParams(lq);
      }
    }
    if (winterCardView != null) {
      int fixedWeatherH = dp(74);
      winterCardView.setMinimumHeight(fixedWeatherH);
      ViewGroup.LayoutParams wlp = winterCardView.getLayoutParams();
      if (wlp instanceof LinearLayout.LayoutParams) {
        LinearLayout.LayoutParams lw = (LinearLayout.LayoutParams) wlp;
        lw.height = fixedWeatherH;
        lw.weight = 0f;
        winterCardView.setLayoutParams(lw);
      }
    }
  }

  static class NavStep {
    final GeoPoint loc;
    final String instruction;
    final double distM;
    boolean announcedNear = false;
    NavStep(GeoPoint loc, String instruction, double distM) {
      this.loc = loc; this.instruction = instruction; this.distM = distM;
    }
  }

  static class PlaceCandidate {
    final String title;
    final String subtitle;
    final GeoPoint pt;
    final double score;
    PlaceCandidate(String title, String subtitle, GeoPoint pt, double score) {
      this.title = title; this.subtitle = subtitle; this.pt = pt; this.score = score;
    }
  }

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
  boolean navTtsReady = false;
  boolean navVoiceEnabled = true;
  LinearLayout navBannerBox;
  TextView navBannerTv;
  TextView navVoiceToggleTv;
  EditText activeNavInput;

  boolean isNavVoiceEnabled() {
    return getSharedPreferences("home", MODE_PRIVATE).getBoolean("nav_voice_enabled", true);
  }

  void syncNavVoiceToggleUi() {
    navVoiceEnabled = isNavVoiceEnabled();
    if (navVoiceToggleTv != null) {
      navVoiceToggleTv.setText(navVoiceEnabled ? "🔊 Ses Açık" : "🔇 Ses Kapalı");
      GradientDrawable bg = new GradientDrawable();
      bg.setColor(navVoiceEnabled ? 0xFF0369A1 : 0xFF334155);
      bg.setCornerRadius(dp(14));
      navVoiceToggleTv.setBackground(bg);
    }
  }

  void toggleNavVoiceEnabled() {
    boolean next = !isNavVoiceEnabled();
    getSharedPreferences("home", MODE_PRIVATE).edit().putBoolean("nav_voice_enabled", next).commit();
    navVoiceEnabled = next;
    syncNavVoiceToggleUi();
    if (!next && navTts != null) {
      try { navTts.stop(); } catch (Exception ignored) {}
    }
    Toast.makeText(this, next ? "Sesli navigasyon açıldı" : "Sesli navigasyon kapatıldı", Toast.LENGTH_SHORT).show();
  }

  String formatNavInstructionWithArrow(String rawInstruction) {
    String txt = rawInstruction == null ? "" : rawInstruction.trim();
    if (txt.isEmpty()) return "↑ Düz devam edin";
    String low = txt.toLowerCase(java.util.Locale.ROOT);
    if (low.startsWith("↰") || low.startsWith("↱") || low.startsWith("↩") || low.startsWith("⟳") || low.startsWith("↑")) {
      return txt;
    }
    if (low.contains("sola")) return "↰ " + txt;
    if (low.contains("sağa")) return "↱ " + txt;
    if (low.contains("u dönüş")) return "↩ " + txt;
    if (low.contains("kavşak")) return "⟳ " + txt;
    return "↑ " + txt;
  }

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

  void refreshHomeMarkerOnMap() {
    if (map == null) return;
    GeoPoint hp = getSavedHomePoint();
    if (hp == null) {
      if (homeMapMarker != null) {
        map.getOverlays().remove(homeMapMarker);
        homeMapMarker = null;
        map.invalidate();
      }
      return;
    }
    if (homeMapMarker == null) {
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
    }
    homeMapMarker.setPosition(hp);
    homeMapMarker.setTitle("Evim: " + getSavedHomeLabel());
    map.invalidate();
  }

  void saveHomeLocation(GeoPoint pt, String label) {
    if (pt == null) return;
    String clean = (label == null || label.trim().isEmpty()) ? "Evim" : label.trim();
    getSharedPreferences("home", MODE_PRIVATE).edit()
        .putBoolean("home_saved", true)
        .putString("home_lat", String.valueOf(pt.getLatitude()))
        .putString("home_lon", String.valueOf(pt.getLongitude()))
        .putString("home_label", clean).commit();
    refreshHomeMarkerOnMap();
    if (map != null) {
      map.getController().animateTo(pt);
    }
    Toast.makeText(this, "Evim haritada işaretlendi: " + clean, Toast.LENGTH_SHORT).show();
  }

  void saveCurrentLocationAsHome() {
    GeoPoint pt = getBestGpsOrMapPoint();
    saveHomeLocation(pt, "Evim");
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
    if (!isNavVoiceEnabled()) return;
    if (msg == null || msg.trim().isEmpty()) return;
    long now = SystemClock.uptimeMillis();
    if (!force && msg.equals(lastNavSpoken) && (now - lastNavVoiceMs) < 12000L) return;
    if (!force && (now - lastNavVoiceMs) < 3200L) return;
    lastNavSpoken = msg;
    lastNavVoiceMs = now;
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
    if ("depart".equals(t)) return "↑ Yola çıkın" + r;
    if ("roundabout".equals(t) || "rotary".equals(t)) return "⟳ Kavşağa girin" + r;
    if (m.contains("sharp left")) return "↰ Keskin sola dönün" + r;
    if (m.contains("slight left")) return "↰ Hafif sola dönün" + r;
    if (m.contains("left")) return "↰ Sola dönün" + r;
    if (m.contains("sharp right")) return "↱ Keskin sağa dönün" + r;
    if (m.contains("slight right")) return "↱ Hafif sağa dönün" + r;
    if (m.contains("right")) return "↱ Sağa dönün" + r;
    if (m.contains("uturn")) return "↩ U dönüşü yapın" + r;
    return "↑ Düz devam edin" + r;
  }

  void ensureNavBanner() {
    if (navBannerBox != null || map == null || !(map.getParent() instanceof FrameLayout)) return;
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

    navBannerTv.setOnClickListener(v -> {
      if (!navSteps.isEmpty() && navStepIdx < navSteps.size()) speakNav(navSteps.get(navStepIdx).instruction, true);
    });
    navBannerBox.setOnLongClickListener(v -> {
      clearNavRoute();
      Toast.makeText(this, "Rota kapatıldı", Toast.LENGTH_SHORT).show();
      return true;
    });
  }

  void updateLiveNavGuidance() {
    refreshHomeMarkerOnMap();
    if (navSteps.isEmpty() || navTargetPt == null) return;
    ensureNavBanner();
    syncNavVoiceToggleUi();
    GeoPoint cur = getBestGpsOrMapPoint();
    while (navStepIdx < navSteps.size() - 1 && cur.distanceToAsDouble(navSteps.get(navStepIdx).loc) < 28.0) navStepIdx++;
    NavStep step = navSteps.get(Math.min(navStepIdx, navSteps.size() - 1));
    double distM = cur.distanceToAsDouble(step.loc);
    double remKm = cur.distanceToAsDouble(navTargetPt) / 1000.0;
    String distStr = distM >= 1000 ? String.format(java.util.Locale.getDefault(), "%.1f km", distM / 1000.0)
        : String.format(java.util.Locale.getDefault(), "%.0f m", Math.max(10.0, distM));
    String prettyStep = formatNavInstructionWithArrow(step.instruction);
    if (navBannerBox != null && navBannerTv != null) {
      navBannerBox.setVisibility(View.VISIBLE);
      navBannerTv.setText(String.format(java.util.Locale.getDefault(), "%s • %s sonra  |  Hedef: %.1f km", prettyStep, distStr, remKm));
    }
    if (distM < 130.0 && !step.announcedNear) {
      step.announcedNear = true;
      speakNav((distM > 25.0 ? (Math.round(distM / 10.0) * 10) + " metre sonra " : "") + step.instruction, false);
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
    if (navBannerBox != null) navBannerBox.setVisibility(View.GONE);
  }

  void applyDirectLocalRoute(final GeoPoint fromPt, final GeoPoint toPt, final String label, final boolean offlineFallback) {
    if (map == null || fromPt == null || toPt == null) return;
    java.util.List<GeoPoint> pts = new java.util.ArrayList<>();
    pts.add(fromPt);
    pts.add(toPt);
    double distKm = fromPt.distanceToAsDouble(toPt) / 1000.0;
    double durMin = Math.max(1.0, (distKm / 55.0) * 60.0);
    navSteps.clear();
    navSteps.add(new NavStep(toPt, "↑ " + label + " yönüne ilerleyin", distKm * 1000.0));
    navStepIdx = 0;
    lastNavSpoken = "";
    if (navRouteLine != null) map.getOverlays().remove(navRouteLine);
    navRouteLine = new org.osmdroid.views.overlay.Polyline();
    navRouteLine.setPoints(pts);
    navRouteLine.getOutlinePaint().setColor(0xFF38BDF8);
    navRouteLine.getOutlinePaint().setStrokeWidth(dp(8f));
    map.getOverlays().add(navRouteLine);
    refreshHomeMarkerOnMap();
    following = false;
    map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(64));
    map.invalidate();
    updateLiveNavGuidance();
    String infoMsg = String.format(java.util.Locale.getDefault(), "%s • %.1f km • ~%.0f dk", label, distKm, durMin);
    if (offlineFallback) {
      infoMsg = "Çevrimdışı/yerel rota: " + infoMsg;
    }
    speakNav(label + " rotası başlatıldı. Hedefe " + String.format(java.util.Locale.getDefault(), "%.1f kilometre", distKm), true);
    Toast.makeText(this, infoMsg, Toast.LENGTH_LONG).show();
  }

  void searchAndNavigateQuery(final String q) {
    if (q == null || q.trim().isEmpty()) return;
    final String cleanQ = q.trim();
    lastSpokenNavQuery = cleanQ;
    getSharedPreferences("home", MODE_PRIVATE).edit().putString("last_nav_query", cleanQ).commit();
    if (activeNavInput != null) {
      try {
        activeNavInput.setText(cleanQ);
        activeNavInput.setSelection(cleanQ.length());
      } catch (Exception ignored) {}
    }
    final GeoPoint startPt = getBestGpsOrMapPoint();
    Toast.makeText(this, cleanQ + " aranıyor...", Toast.LENGTH_SHORT).show();
    new Thread(() -> {
      final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(cleanQ, startPt);
      ui.post(() -> {
        if (cands.isEmpty()) {
          GeoPoint fallbackPt = (map != null) ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : startPt;
          navTargetPt = fallbackPt;
          navTargetLabel = cleanQ;
          applyDirectLocalRoute(startPt, fallbackPt, cleanQ, true);
        } else if (cands.size() == 1) {
          navTargetPt = cands.get(0).pt;
          navTargetLabel = cands.get(0).title;
          fetchAndDrawOsrmRoute(startPt, cands.get(0).pt, cands.get(0).title);
        } else {
          showCandidatePicker(cleanQ, startPt, cands);
        }
      });
    }).start();
  }

  java.util.List<PlaceCandidate> searchPlacesNominatim(String query, GeoPoint refPt) {
    java.util.List<PlaceCandidate> out = new java.util.ArrayList<>();
    try {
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
      try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
        body = sc.hasNext() ? sc.next() : "[]";
      }
      org.json.JSONArray arr = new org.json.JSONArray(body);
      for (int i = 0; i < arr.length(); i++) {
        JSONObject o = arr.getJSONObject(i);
        GeoPoint gp = new GeoPoint(o.getDouble("lat"), o.getDouble("lon"));
        String disp = o.optString("display_name", query);
        String[] parts = disp.split(",");
        String title = parts.length > 0 ? parts[0].trim() : query;
        StringBuilder sub = new StringBuilder();
        for (int p = 1; p < Math.min(parts.length, 4); p++) {
          if (sub.length() > 0) sub.append(", ");
          sub.append(parts[p].trim());
        }
        String lowerAll = disp.toLowerCase(java.util.Locale.ROOT);
        double score = -(refPt.distanceToAsDouble(gp) / 1000.0);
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
      final double[] stats = new double[]{0.0, 0.0};
      String[] endpoints = new String[]{
          "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true",
          "https://routing.openstreetmap.de/routed-car/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true"
      };
      for (String tpl : endpoints) {
        if (!pts.isEmpty()) break;
        try {
          String urlStr = String.format(java.util.Locale.US, tpl,
              fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
          java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
          conn.setRequestProperty("User-Agent", "Mozilla/5.0 (Android) SahinLauncher/1.0");
          conn.setConnectTimeout(9000);
          conn.setReadTimeout(9000);
          int code = conn.getResponseCode();
          if (code < 200 || code >= 300) {
            conn.disconnect();
            continue;
          }
          String body;
          try (InputStream in = conn.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
            body = sc.hasNext() ? sc.next() : "";
          }
          conn.disconnect();
          org.json.JSONArray routes = new JSONObject(body).optJSONArray("routes");
          if (routes != null && routes.length() > 0) {
            JSONObject r0 = routes.getJSONObject(0);
            stats[0] = r0.optDouble("distance", 0.0) / 1000.0;
            stats[1] = r0.optDouble("duration", 0.0) / 60.0;
            JSONObject geom = r0.optJSONObject("geometry");
            org.json.JSONArray coords = geom != null ? geom.optJSONArray("coordinates") : null;
            if (coords != null) {
              for (int i = 0; i < coords.length(); i++) {
                org.json.JSONArray c = coords.getJSONArray(i);
                pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
              }
            }
            steps.clear();
            org.json.JSONArray legs = r0.optJSONArray("legs");
            if (legs != null && legs.length() > 0) {
              org.json.JSONArray stArr = legs.getJSONObject(0).optJSONArray("steps");
              if (stArr != null) {
                for (int s = 0; s < stArr.length(); s++) {
                  JSONObject st = stArr.getJSONObject(s);
                  JSONObject man = st.optJSONObject("maneuver");
                  GeoPoint sPt = toPt;
                  org.json.JSONArray locArr = man != null ? man.optJSONArray("location") : null;
                  if (locArr != null && locArr.length() >= 2) sPt = new GeoPoint(locArr.getDouble(1), locArr.getDouble(0));
                  steps.add(new NavStep(sPt,
                      translateManeuverTr(man != null ? man.optString("type", "") : "",
                          man != null ? man.optString("modifier", "") : "", st.optString("name", "")),
                      st.optDouble("distance", 0.0)));
                }
              }
            }
          }
        } catch (Exception ignored) {}
      }
      final double fDist = stats[0], fDur = stats[1];
      ui.post(() -> {
        if (map == null) return;
        if (pts.isEmpty()) {
          applyDirectLocalRoute(fromPt, toPt, label, true);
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
        navRouteLine.getOutlinePaint().setStrokeWidth(dp(8f));
        map.getOverlays().add(navRouteLine);
        refreshHomeMarkerOnMap();
        following = false;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(64));
        map.invalidate();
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
      labels[i] = String.format(java.util.Locale.getDefault(), "%s%s • %.0f km",
          c.title, c.subtitle.isEmpty() ? "" : (" (" + c.subtitle + ")"), c.pt.distanceToAsDouble(startPt) / 1000.0);
    }
    AlertDialog pickDlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Önerilen Yerler: " + rawQuery)
        .setItems(labels, (dlg, which) -> {
          PlaceCandidate chosen = items.get(which);
          navTargetPt = chosen.pt;
          navTargetLabel = chosen.title;
          fetchAndDrawOsrmRoute(startPt, chosen.pt, chosen.title);
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    pickDlg.setOnDismissListener(x -> immersive());
    pickDlg.show();
  }

  TextView makeNavChipBtn(String label, int bgColor, View.OnClickListener onClick) {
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
  }

  void openWhereToDialog() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(true);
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
    input.setSingleLine(true);
    input.setTextSize(20);
    input.setMinHeight(dp(66));
    input.setPadding(dp(16), dp(12), dp(16), dp(12));
    input.setHint("Yer ara veya adres gir...");
    String initialQ = !lastSpokenNavQuery.isEmpty() ? lastSpokenNavQuery : sp.getString("last_nav_query", "");
    input.setText(initialQ);
    if (!initialQ.isEmpty()) input.setSelection(initialQ.length());
    searchRow.addView(input, new LinearLayout.LayoutParams(0, -2, 1f));

    TextView searchBtn = makeNavChipBtn("Ara", 0xFF2563EB, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) return;
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      searchAndNavigateQuery(q);
    });
    LinearLayout.LayoutParams sLp = new LinearLayout.LayoutParams(-2, dp(66));
    sLp.leftMargin = dp(14);
    searchRow.addView(searchBtn, sLp);
    box.addView(searchRow, new LinearLayout.LayoutParams(-1, -2));

    GeoPoint savedHome = getSavedHomePoint();
    TextView homeBtn = makeNavChipBtn(
        savedHome != null ? ("🏠 Eve Git (" + getSavedHomeLabel() + ")") : "🏠 Evimi Kaydet",
        savedHome != null ? 0xFF0369A1 : 0xFF065F46,
        v -> {
          GeoPoint hp = getSavedHomePoint();
          if (hp == null) {
            saveCurrentLocationAsHome();
            refreshHomeMarkerOnMap();
            if (dlgRef[0] != null) dlgRef[0].dismiss();
            return;
          }
          if (dlgRef[0] != null) dlgRef[0].dismiss();
          GeoPoint startPt = getBestGpsOrMapPoint();
          navTargetPt = hp;
          navTargetLabel = getSavedHomeLabel();
          fetchAndDrawOsrmRoute(startPt, hp, navTargetLabel);
        });
    homeBtn.setOnLongClickListener(v -> {
      saveCurrentLocationAsHome();
      homeBtn.setText("🏠 Eve Git (" + getSavedHomeLabel() + ")");
      return true;
    });
    LinearLayout.LayoutParams hLp = new LinearLayout.LayoutParams(-1, dp(66));
    hLp.topMargin = dp(18);
    box.addView(homeBtn, hLp);

    LinearLayout bottomRow = new LinearLayout(this);
    bottomRow.setOrientation(LinearLayout.HORIZONTAL);
    LinearLayout.LayoutParams bLp = new LinearLayout.LayoutParams(-1, -2);
    bLp.topMargin = dp(16);
    bottomRow.addView(makeNavChipBtn("📍 Ev Konumunu Güncelle", 0xFF334155, v -> {
      saveCurrentLocationAsHome();
      homeBtn.setText("🏠 Eve Git (" + getSavedHomeLabel() + ")");
    }), new LinearLayout.LayoutParams(0, dp(62), 1f));
    TextView closeBtn = makeNavChipBtn(navRouteLine != null ? "🗑 Rotayı Sil" : "✕ Kapat", 0xFF991B1B, v -> {
      if (navRouteLine != null) clearNavRoute();
      if (dlgRef[0] != null) dlgRef[0].dismiss();
    });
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
    if (dlg.getWindow() != null) {
      int w = getResources().getDisplayMetrics().widthPixels;
      if (w > 0) {
        dlg.getWindow().setLayout(Math.min(w - dp(48), dp(720)), android.view.WindowManager.LayoutParams.WRAP_CONTENT);
      }
    }
  }
"""
    m = re.search(r"void\s+showSpeed\s*\(\s*\)\s*\{", src)
    if m:
        src = src[:m.start()] + helper_block + "\n  " + src[m.start():]

    road_motion = r"""
  RoadMotionView roadView;
  CarLightsOverlayView carLightsView;
  boolean carMoving;
  android.location.Location lastMotionLocation;
  long lastMotionLocationElapsedNs = 0L;

  void applyCarImageState(boolean moving) {
    if (carImg == null) return;
    carImg.setScaleX(1.0f);
    carImg.setScaleY(1.0f);
    carImg.setTranslationX(0f);
    carImg.setTranslationY(0f);
    if (new File(getFilesDir(), CAR_PHOTO).isFile()) return;
    int resId = getResources().getIdentifier(moving ? "car_on" : "car_off", "drawable", getPackageName());
    if (resId == 0) {
      resId = getResources().getIdentifier(moving ? "car_off" : "car_on", "drawable", getPackageName());
    }
    if (resId != 0) {
      carImg.setImageDrawable(null);
      carImg.setImageResource(resId);
      carImg.invalidate();
    } else {
      carImg.setImageResource(R.drawable.car_generic);
    }
  }

  float getLiveGpsSpeedMps() {
    android.location.Location best = null;
    long nowNs = android.os.SystemClock.elapsedRealtimeNanos();
    try {
      if (lastLoc != null) {
        long ageMs = (nowNs - lastLoc.getElapsedRealtimeNanos()) / 1000000L;
        if (ageMs >= 0L && ageMs <= 12000L && lastLoc.hasSpeed()) best = new android.location.Location(lastLoc);
      }
    } catch (Exception ignored) {}
    if (best == null) {
      try {
        boolean granted = android.os.Build.VERSION.SDK_INT < 23
            || checkSelfPermission(android.Manifest.permission.ACCESS_FINE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED
            || checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION) == android.content.pm.PackageManager.PERMISSION_GRANTED;
        if (granted) {
          android.location.LocationManager lm = (android.location.LocationManager) getSystemService(Context.LOCATION_SERVICE);
          if (lm != null) {
            android.location.Location gps = null, net = null;
            try { gps = lm.getLastKnownLocation(android.location.LocationManager.GPS_PROVIDER); } catch (Exception ignored) {}
            try { net = lm.getLastKnownLocation(android.location.LocationManager.NETWORK_PROVIDER); } catch (Exception ignored) {}
            if (gps != null && gps.hasSpeed()) best = gps;
            if (net != null && net.hasSpeed()) {
              long gpsAge = best == null ? Long.MAX_VALUE : Math.abs(nowNs - best.getElapsedRealtimeNanos());
              long netAge = Math.abs(nowNs - net.getElapsedRealtimeNanos());
              if (best == null || (netAge < gpsAge && netAge < 12000000000L)) best = net;
            }
          }
        }
      } catch (Exception ignored) {}
    }
    if (best == null) return 0f;
    try {
      long ageMs = (nowNs - best.getElapsedRealtimeNanos()) / 1000000L;
      if (ageMs < 0L || ageMs > 12000L) return 0f;
      long sampleNs = best.getElapsedRealtimeNanos();
      float speed = best.hasSpeed() ? best.getSpeed() : 0f;
      if (speed < 0.35f && lastMotionLocation != null && sampleNs > lastMotionLocationElapsedNs) {
        long deltaNs = sampleNs - lastMotionLocationElapsedNs;
        float deltaSec = deltaNs / 1000000000f;
        float movedM = lastMotionLocation.distanceTo(best);
        if (deltaSec >= 0.4f && deltaSec <= 12f && movedM >= 2.0f) speed = movedM / deltaSec;
      }
      if (sampleNs > lastMotionLocationElapsedNs) {
        lastMotionLocation = new android.location.Location(best);
        lastMotionLocationElapsedNs = sampleNs;
      }
      if (Float.isNaN(speed) || Float.isInfinite(speed) || speed < 0f || speed > MAX_SANE_SPEED_MPS) return 0f;
      return speed;
    } catch (Exception ignored) { return 0f; }
  }

  void updateCarMotion(float mps) {
    float cleanMps = Math.max(0f, Math.min(MAX_SANE_SPEED_MPS, mps));
    smoothedSpeedMps += (cleanMps - smoothedSpeedMps) * 0.45f;
    float driveSpd = Math.max(cleanMps, smoothedSpeedMps);
    boolean moving = driveSpd >= 0.65f;
    if (moving && cleanMps <= 0.05f) {
      driveSpd = Math.max(driveSpd, 1.5f);
    }
    if (roadView != null) {
      roadView.setSpeedMps(driveSpd);
      roadView.setHeadlightGlow(moving);
    }
    if (carLightsView != null) carLightsView.setVisibility(View.GONE);
    if (carImg != null) {
      carImg.setLayerType(View.LAYER_TYPE_NONE, null);
      carMoving = moving;
      applyCarImageState(moving);
    }
  }

  class CarLightsOverlayView extends View {
    final Paint tailLampPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint tailGlowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    boolean lightsOn = false;
    float spdMps = 0f;

    CarLightsOverlayView(Context c) {
      super(c);
      setLayerType(View.LAYER_TYPE_NONE, null);
      tailLampPaint.setStyle(Paint.Style.FILL);
      tailGlowPaint.setStyle(Paint.Style.FILL);
    }

    void setLightsActive(boolean on, float mps) {
      float clamped = Math.max(0f, Math.min(MAX_SANE_SPEED_MPS, mps));
      if (lightsOn != on || Math.abs(spdMps - clamped) > 0.35f) {
        lightsOn = on;
        spdMps = clamped;
        invalidate();
      }
    }

    @Override protected void onDraw(Canvas cv) {
      if (!lightsOn) return;
      float w = getWidth(), h = getHeight();
      if (w <= 0 || h <= 0) return;

      float cx = w * 0.5f;
      float lampY = h * 0.615f;
      float leftLampX = cx - w * 0.088f;
      float rightLampX = cx + w * 0.088f;
      float intensity = Math.min(1f, 0.70f + (spdMps / 25f) * 0.30f);
      int glowR = Math.round(dp(24f) * intensity);

      for (float lx : new float[]{leftLampX, rightLampX}) {
        android.graphics.RadialGradient rg = new android.graphics.RadialGradient(
            lx, lampY, Math.max(10, glowR),
            new int[]{0xD8FF2A1F, 0x70FF1E1E, 0x00FF0000},
            new float[]{0f, 0.52f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        tailGlowPaint.setShader(rg);
        cv.drawCircle(lx, lampY, glowR, tailGlowPaint);

        tailLampPaint.setColor(0xFFFF3B30);
        cv.drawRoundRect(lx - dp(7.5f), lampY - dp(3.8f), lx + dp(7.5f), lampY + dp(3.8f), dp(3f), dp(3f), tailLampPaint);
      }
    }
  }

  class RoadMotionView extends View {
    static final int FX_NONE = 0;
    static final int FX_RAIN = 1;
    static final int FX_SNOW = 2;
    static final int FX_FOG = 3;

    final Paint roadFill = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint tailWakePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint centerDashPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint curbStonePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint curbShadowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint sideWhitePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint horizonSpeedPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint rainPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint snowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint fogPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Path roadPath = new Path();
    final Path curbBlockPath = new Path();
    final Path curbShadowPath = new Path();
    final java.util.Random rng = new java.util.Random(42L);
    final float[] px = new float[56];
    final float[] py = new float[56];
    final float[] pSpeed = new float[56];
    final float[] pSize = new float[56];
    final float[] pPhase = new float[56];
    float phase = 0f, speedMps = 0f;
    int weatherMode = FX_NONE;
    boolean headlightGlow = false;
    boolean frostyRoad = false;
    long lastFrame = 0L;

    RoadMotionView(Context c) {
      super(c);
      setLayerType(View.LAYER_TYPE_NONE, null);
      roadFill.setStyle(Paint.Style.FILL);
      tailWakePaint.setStyle(Paint.Style.FILL);
      centerDashPaint.setStyle(Paint.Style.STROKE);
      centerDashPaint.setStrokeCap(Paint.Cap.ROUND);
      curbStonePaint.setStyle(Paint.Style.FILL);
      curbShadowPaint.setStyle(Paint.Style.FILL);
      sideWhitePaint.setStyle(Paint.Style.STROKE);
      sideWhitePaint.setStrokeCap(Paint.Cap.ROUND);
      sideWhitePaint.setColor(0xFFF8FAFC);

      horizonSpeedPaint.setColor(0xFFF8FAFC);
      horizonSpeedPaint.setTextAlign(Paint.Align.CENTER);
      horizonSpeedPaint.setTypeface(android.graphics.Typeface.create("sans-serif-black", android.graphics.Typeface.BOLD));

      rainPaint.setColor(0xB8CFEFFF);
      rainPaint.setStyle(Paint.Style.STROKE);
      rainPaint.setStrokeCap(Paint.Cap.ROUND);

      snowPaint.setColor(0xF2FFFFFF);
      snowPaint.setStyle(Paint.Style.FILL);

      fogPaint.setStyle(Paint.Style.FILL);

      for (int i = 0; i < px.length; i++) {
        px[i] = rng.nextFloat();
        py[i] = rng.nextFloat();
        pSpeed[i] = 0.72f + rng.nextFloat() * 0.76f;
        pSize[i] = 0.70f + rng.nextFloat() * 0.75f;
        pPhase[i] = rng.nextFloat() * 6.2831853f;
      }
    }

    float roadPerspective(float t) {
      float c = Math.max(0f, Math.min(1f, t));
      return c * c * 0.64f + c * 0.36f;
    }

    float effectiveMotionSpeed() {
      float liveMps = Math.max(0f, Math.min(MAX_SANE_SPEED_MPS, lastMps));
      float best = Math.max(speedMps, liveMps);
      return best > 0.05f ? best : 0f;
    }

    boolean hasContinuousWeatherFx() {
      return weatherMode == FX_RAIN || weatherMode == FX_SNOW;
    }

    String getHorizonSpeedText() {
      float mps = Math.max(0f, Math.min(MAX_SANE_SPEED_MPS, Math.max(speedMps, lastMps)));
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

    void drawCenterDashedLane(Canvas cv, float cx, float topY, float botY, float scrollPhase, boolean icy) {
      float span = botY - topY;
      int segs = 7;
      for (int i = -1; i <= segs + 1; i++) {
        float t0 = (i + scrollPhase) / (float) segs;
        float t1 = (i + 0.62f + scrollPhase) / (float) segs;
        float ct0 = Math.max(0f, Math.min(1f, t0));
        float ct1 = Math.max(0f, Math.min(1f, t1));
        if (ct1 <= ct0) continue;

        float p0 = roadPerspective(ct0);
        float p1 = roadPerspective(ct1);
        float y0 = topY + span * p0;
        float y1 = topY + span * p1;

        int alpha = (int) (Math.min(235f, 48f + p1 * 187f));
        int dashColor = icy ? ((alpha << 24) | 0xE2F1FF) : ((alpha << 24) | 0xF8FAFC);
        centerDashPaint.setColor(dashColor);
        centerDashPaint.setStrokeWidth(Math.max(dp(2.0f), dp(2.4f) + dp(4.4f) * p1));
        cv.drawLine(cx, y0, cx, y1, centerDashPaint);
      }
    }

    void drawCurbStonesWithShadow(Canvas cv, float cx, float topY, float botY, float topHalf, float botHalf, float scrollPhase, boolean icy) {
      float span = botY - topY;
      int stoneCount = 11;

      for (int side : new int[]{-1, 1}) {
        for (int i = -1; i <= stoneCount + 1; i++) {
          float t0 = (i + scrollPhase) / (float) stoneCount;
          float t1 = (i + 0.86f + scrollPhase) / (float) stoneCount;
          float ct0 = Math.max(0f, Math.min(1f, t0));
          float ct1 = Math.max(0f, Math.min(1f, t1));
          if (ct1 <= ct0) continue;

          float p0 = roadPerspective(ct0);
          float p1 = roadPerspective(ct1);
          float y0 = topY + span * p0;
          float y1 = topY + span * p1;

          float edgeX0 = cx + side * (topHalf + (botHalf - topHalf) * p0);
          float edgeX1 = cx + side * (topHalf + (botHalf - topHalf) * p1);
          float w0 = dp(7.0f) + dp(18.0f) * p0;
          float w1 = dp(7.0f) + dp(18.0f) * p1;

          float outerX0 = edgeX0 + side * w0;
          float outerX1 = edgeX1 + side * w1;

          int idxMod = Math.floorMod(i, 2);
          int alpha = Math.min(248, (int) (135f + p1 * 113f));
          int baseRgb = (idxMod == 0) ? (icy ? 0xF0F9FF : 0xFFFFFF) : 0xFACC15;
          curbStonePaint.setColor((alpha << 24) | baseRgb);

          curbBlockPath.reset();
          curbBlockPath.moveTo(edgeX0, y0);
          curbBlockPath.lineTo(outerX0, y0);
          curbBlockPath.lineTo(outerX1, y1);
          curbBlockPath.lineTo(edgeX1, y1);
          curbBlockPath.close();
          cv.drawPath(curbBlockPath, curbStonePaint);

          float shDx0 = side * (dp(3.0f) + dp(7.0f) * p0);
          float shDx1 = side * (dp(3.0f) + dp(7.0f) * p1);
          float shDy0 = -(dp(3.0f) + dp(7.0f) * p0);
          float shDy1 = -(dp(3.0f) + dp(7.0f) * p1);
          int shadowAlpha = Math.min(215, (int) (95f + p1 * 120f));
          int shadowRgb = (idxMod == 0) ? 0x090D16 : 0x451A03;
          curbShadowPaint.setColor((shadowAlpha << 24) | shadowRgb);

          curbShadowPath.reset();
          curbShadowPath.moveTo(outerX0, y0);
          curbShadowPath.lineTo(outerX0 + shDx0, y0 + shDy0);
          curbShadowPath.lineTo(outerX1 + shDx1, y1 + shDy1);
          curbShadowPath.lineTo(outerX1, y1);
          curbShadowPath.close();
          cv.drawPath(curbShadowPath, curbShadowPaint);
        }
      }
    }

    void drawStraightWhiteSideLines(Canvas cv, float cx, float topY, float botY, float topHalf, float botHalf, float effSpeed, float scrollPhase) {
      sideWhitePaint.setShader(null);
      sideWhitePaint.setStrokeWidth(dp(3.4f));
      cv.drawLine(cx - topHalf * 0.98f, topY, cx - botHalf * 0.98f, botY, sideWhitePaint);
      cv.drawLine(cx + topHalf * 0.98f, topY, cx + botHalf * 0.98f, botY, sideWhitePaint);
      if (effSpeed > 0.05f) {
        int pulseAlpha = Math.min(180, (int) (60f + Math.min(100f, effSpeed * 3.5f)));
        sideWhitePaint.setColor((pulseAlpha << 24) | 0xFFFFFF);
        sideWhitePaint.setStrokeWidth(dp(2.0f));
        float pY = topY + (botY - topY) * roadPerspective(scrollPhase);
        cv.drawCircle(cx - (topHalf + (botHalf - topHalf) * roadPerspective(scrollPhase)) * 0.98f, pY, dp(2.4f), sideWhitePaint);
        cv.drawCircle(cx + (topHalf + (botHalf - topHalf) * roadPerspective(scrollPhase)) * 0.98f, pY, dp(2.4f), sideWhitePaint);
        sideWhitePaint.setColor(0xFFF8FAFC);
      }
    }

    void drawBackwardTaillightStreaks(Canvas cv, float cx, float topY, float botY, float tailStartY, float tailSpread, float effSpeed, float scrollPhase) {
      if (effSpeed <= 0.05f) return;
      float stretchLen = dp(76f) + Math.min(dp(95f), effSpeed * dp(3.6f));
      float endY = Math.min(botY, tailStartY + stretchLen);

      for (int side : new int[]{-1, 1}) {
        float laneX = cx + side * tailSpread * 0.36f;
        android.graphics.LinearGradient wakeGrad = new android.graphics.LinearGradient(
            laneX, tailStartY, laneX, endY,
            new int[]{0x77EF4444, 0x33DC2626, 0x00991B1B},
            new float[]{0f, 0.55f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        tailWakePaint.setShader(wakeGrad);
        cv.drawRect(laneX - dp(18f), tailStartY - dp(8f), laneX + dp(18f), endY, tailWakePaint);

        for (int k = 0; k < 3; k++) {
          float frac = ((k / 3f) + scrollPhase) % 1.0f;
          float sy0 = tailStartY + (endY - tailStartY) * Math.max(0f, frac - 0.22f);
          float sy1 = tailStartY + (endY - tailStartY) * frac;
          float sx = laneX + (k - 1f) * dp(5.5f);
          int a = (int) (Math.max(24f, (1f - frac) * 165f));
          android.graphics.LinearGradient streakLg = new android.graphics.LinearGradient(
              sx, sy0, sx, sy1,
              new int[]{0x00EF4444, (a << 24) | 0xFF3B30},
              new float[]{0f, 1f},
              android.graphics.Shader.TileMode.CLAMP
          );
          sideWhitePaint.setShader(streakLg);
          sideWhitePaint.setStrokeWidth(dp(2.6f) - k * dp(0.35f));
          cv.drawLine(sx, sy0, sx, sy1, sideWhitePaint);
        }
      }
      sideWhitePaint.setShader(null);
      sideWhitePaint.setColor(0xFFF8FAFC);
    }

    void setSpeedMps(float mps) {
      speedMps = Math.max(0f, Math.min(MAX_SANE_SPEED_MPS, mps));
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
      weatherMode = mode;
      lastFrame = SystemClock.uptimeMillis();
      invalidate();
    }

    @Override protected void onDraw(Canvas cv) {
      float w = getWidth(), h = getHeight();
      if (w <= 0 || h <= 0) return;
      float cx = w * 0.5f;
      float topY = dp(24f);
      float botY = h * 0.92f;
      float topHalf = w * 0.14f;
      float botHalf = w * 0.45f;

      long now = SystemClock.uptimeMillis();
      float dt = lastFrame > 0L ? Math.min(0.05f, (now - lastFrame) / 1000f) : 0.016f;
      lastFrame = now;

      float effSpeed = effectiveMotionSpeed();
      boolean drivingFast = effSpeed > 0.05f;
      boolean weatherAnim = hasContinuousWeatherFx();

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

      drawCurbStonesWithShadow(cv, cx, topY, botY, topHalf, botHalf, phase, frostyRoad || weatherMode == FX_SNOW);

      cv.save();
      cv.clipPath(roadPath);

      drawCenterDashedLane(cv, cx, topY, botY, phase, frostyRoad || weatherMode == FX_SNOW);
      drawStraightWhiteSideLines(cv, cx, topY, botY, topHalf, botHalf, effSpeed, phase);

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
        rainPaint.setStrokeWidth(dp(1.6f));
        float tilt = dp(4.5f) + Math.min(dp(7f), effSpeed * 0.35f);
        for (int i = 0; i < 38; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          float len = dp(14f) * pSize[i];
          cv.drawLine(x, y, x - tilt, y + len, rainPaint);
          py[i] += dt * (1.15f + pSpeed[i] * 0.90f + effSpeed * 0.03f);
          px[i] -= dt * (0.07f + effSpeed * 0.005f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
          if (px[i] < -0.05f) px[i] = 1.05f;
        }
      } else if (weatherMode == FX_SNOW) {
        for (int i = 0; i < 32; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          pPhase[i] += dt * (1.9f + pSpeed[i]);
          float sway = (float) Math.sin(pPhase[i]) * dp(9f);
          cv.drawCircle(x + sway, y, dp(2.6f) * pSize[i], snowPaint);
          py[i] += dt * (0.30f + pSpeed[i] * 0.24f + effSpeed * 0.01f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
        }
      }

      if (drivingFast) {
        float activeRate = Math.max(effSpeed * 0.45f, 0.65f);
        phase = (phase + activeRate * dt) % 1.0f;
      }

      if (drivingFast || weatherAnim) {
        postInvalidateOnAnimation();
      }
    }
  }
"""
    m2 = re.search(r"void\s+showSpeed\s*\(\s*\)\s*\{", src)
    if "RoadMotionView roadView;" not in src and m2:
        src = src[:m2.start()] + road_motion + "\n  " + src[m2.start():]

    if "stage.addView(roadView" not in src:
        src = re.sub(
            r"([ \t]*)stage\.addView\(\s*carImg\b([^\n]*\);)",
            r"\1roadView = new RoadMotionView(this);\n\1stage.addView(roadView, new FrameLayout.LayoutParams(-1, -1));\n\1stage.addView(carImg\2\n\1carLightsView = new CarLightsOverlayView(this);\n\1stage.addView(carLightsView, new FrameLayout.LayoutParams(-1, -1));\n\1carImg.setLayerType(View.LAYER_TYPE_NONE, null);\n\1applyCarImageState(false);",
            src,
            count=1,
        )

    winter_widget_method = r"""
  View buildWinterWidget() {
    LinearLayout card = new LinearLayout(this);
    winterCardView = card;
    card.setOrientation(LinearLayout.HORIZONTAL);
    card.setGravity(Gravity.CENTER_VERTICAL);
    card.setPadding(dp(12), dp(8), dp(12), dp(8));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xFF831843);
    bg.setCornerRadius(dp(20));
    card.setBackground(bg);

    winterIconView = new TextView(this);
    winterIconView.setTextSize(19);
    winterIconView.setGravity(Gravity.CENTER);
    winterIconView.setText("☀️");
    winterIconView.setBackground(circleBg(0xFFF59E0B));
    card.addView(winterIconView, new LinearLayout.LayoutParams(dp(38), dp(38)));

    LinearLayout texts = new LinearLayout(this);
    texts.setOrientation(LinearLayout.VERTICAL);
    texts.setPadding(dp(10), 0, dp(6), 0);
    wSub = text(13.5f, TXT, "sans-serif-bold");
    wSub.setText(R.string.weather_searching);
    texts.addView(wSub);
    weatherAlertView = text(10f, 0xFFFDE047, "sans-serif-medium");
    weatherAlertView.setText("");
    weatherAlertView.setVisibility(View.GONE);
    texts.addView(weatherAlertView);
    card.addView(texts, new LinearLayout.LayoutParams(0, -2, 1));

    wVal = text(19, TXT, "sans-serif-black");
    wVal.setText("--°");
    card.addView(wVal, new LinearLayout.LayoutParams(-2, -2));

    weatherRefreshBtnTv = new TextView(this);
    weatherRefreshBtnTv.setText("↻");
    weatherRefreshBtnTv.setTextColor(0xFFFFFFFF);
    weatherRefreshBtnTv.setTextSize(16);
    weatherRefreshBtnTv.setGravity(Gravity.CENTER);
    weatherRefreshBtnTv.setBackground(circleBg(0x44FFFFFF));
    LinearLayout.LayoutParams rLp = new LinearLayout.LayoutParams(dp(32), dp(32));
    rLp.leftMargin = dp(8);
    card.addView(weatherRefreshBtnTv, rLp);
    press(weatherRefreshBtnTv);
    weatherRefreshBtnTv.setOnClickListener(v -> triggerWeatherRefreshFromGps(true));

    card.setOnClickListener(v -> triggerWeatherRefreshFromGps(true));
    return card;
  }
"""
    m_bs = re.search(r"void\s+buildStatus\s*\(\s*\)\s*\{", src)
    if "buildWinterWidget()" not in src and m_bs:
        src = src[:m_bs.start()] + winter_widget_method + "\n  " + src[m_bs.start():]
        src = re.sub(
            r"right\.addView\(quick,\s*new LinearLayout\.LayoutParams\(-1,\s*dp\(\d+\)\)\);",
            "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(105)));\n    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(74));\n    wlp.topMargin = dp(8);\n    right.addView(buildWinterWidget(), wlp);",
            src,
            count=1,
        )

    plus_tile_helper = r"""
  void refreshQuickPlus() {
    if (quickPlusIv == null) return;
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String pkg = sp.getString("quick_app_pkg", null);
    String act = sp.getString("quick_app_act", null);
    Intent i = pkg != null ? launchIntent(pkg, act) : null;
    if (i != null) {
      try {
        quickPlusIv.setPadding(dp(7), dp(7), dp(7), dp(7));
        quickPlusIv.setImageDrawable(getPackageManager().getApplicationIcon(pkg));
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
              .putString("quick_app_act", r.activityInfo.name).commit();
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
    q.setPadding(dp(2), dp(0), dp(2), dp(0));
    quickPlusIv = new ImageView(this);
    quickPlusIv.setBackground(circleBg(0x33FFFFFF));
    quickPlusIv.setElevation(dp(4));
    refreshQuickPlus();
    q.addView(quickPlusIv, new LinearLayout.LayoutParams(dp(42), dp(42)));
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

    lines = src.splitlines(keepends=True)
    out = []
    for line in lines:
        if "go.setOnClickListener(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            out.append(f"{indent}go.setOnClickListener(v -> openWhereToDialog());\n")
            continue
        if "updateCarMotion(lastMps);" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            out.append(f"{indent}if (lastLoc != null) {{\n")
            out.append(f"{indent}  try {{\n")
            out.append(f"{indent}    float locSpd = lastLoc.getSpeed();\n")
            out.append(f"{indent}    if (locSpd > 0.05f && locSpd <= MAX_SANE_SPEED_MPS && locSpd > lastMps) {{\n")
            out.append(f"{indent}      lastMps = locSpd;\n")
            out.append(f"{indent}    }}\n")
            out.append(f"{indent}  }} catch (Exception ignored) {{}}\n")
            out.append(f"{indent}}}\n")
            out.append(f"{indent}if (speedNum != null && speedNum.getText() != null) {{\n")
            out.append(f'{indent}  String rawSpd = speedNum.getText().toString().replaceAll("[^0-9.,]", "").replace(",", ".").trim();\n')
            out.append(f"{indent}  if (!rawSpd.isEmpty()) {{\n")
            out.append(f"{indent}    try {{\n")
            out.append(f"{indent}      float parsedVal = Float.parseFloat(rawSpd);\n")
            out.append(f"{indent}      float mpsFromUi = parsedVal / 3.6f;\n")
            out.append(f"{indent}      if (mpsFromUi > 0.05f && mpsFromUi <= MAX_SANE_SPEED_MPS && mpsFromUi > lastMps) {{\n")
            out.append(f"{indent}        lastMps = mpsFromUi;\n")
            out.append(f"{indent}      }}\n")
            out.append(f"{indent}    }} catch (Exception ignored) {{}}\n")
            out.append(f"{indent}  }}\n")
            out.append(f"{indent}}}\n")
            out.append(f'{indent}for (String sname : new String[]{{"speedMps", "curSpeedMps", "gpsSpeedMps", "currentSpeedMps"}}) {{\n')
            out.append(f"{indent}  try {{\n")
            out.append(f"{indent}    java.lang.reflect.Field sf = Home.class.getDeclaredField(sname);\n")
            out.append(f"{indent}    sf.setAccessible(true);\n")
            out.append(f"{indent}    float sv = (sf.getType() == float.class) ? sf.getFloat(this)\n")
            out.append(f"{indent}        : (sf.getType() == double.class ? (float) sf.getDouble(this) : 0f);\n")
            out.append(f"{indent}    if (sv > lastMps && sv <= MAX_SANE_SPEED_MPS) lastMps = sv;\n")
            out.append(f"{indent}  }} catch (Exception ignored) {{}}\n")
            out.append(f"{indent}}}\n")
            out.append(f"{indent}lastMps = getLiveGpsSpeedMps();\n")
            out.append(line)
            out.append(f"{indent}restoreTripStateFromPrefs();\n")
            out.append(f"{indent}saveTripStateToPrefs(false);\n")
            out.append(f"{indent}updateLiveNavGuidance();\n")
            continue
        out.append(line)
        if "wSub.setText(" in line or "wSub.append(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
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
    src = "".join(out)

    src = re.sub(
        r"(void\s+fitPanel\s*\(\s*\)\s*\{[\s\S]*?)int quickH = shortScreen \? dp\(\d+\) : dp\(\d+\);",
        r"\1int quickH = dp(105);",
        src
    )
    src = re.sub(
        r"(void\s+fitPanel\s*\(\s*\)\s*\{[\s\S]*?)mApp\.setVisibility\(compact \? View\.GONE : View\.VISIBLE\);",
        r"\1mApp.setVisibility(View.GONE);",
        src
    )

    if "protected void onCreate(" in src and "requestRuntimePermissionsOnce(true);" not in src:
        src = re.sub(
            r"(protected void onCreate\([^)]*\)\s*\{)",
            r"\1\n    requestRuntimePermissionsOnce(true);\n    restoreTripStateFromPrefs();\n    restoreWeatherSnapshotIfNeeded();\n    ui.post(() -> applyLightweightLayoutOnce(true));\n    lightUiHandler.postDelayed(hourlyWeatherRunnable, 1200L);",
            src,
            count=1,
        )

    if "protected void onResume()" in src and "requestRuntimePermissionsOnce(false);" not in src:
        src = src.replace(
            "protected void onResume() {",
            "protected void onResume() {\n    requestRuntimePermissionsOnce(false);\n    restoreTripStateFromPrefs();\n    applyLightweightLayoutOnce(true);\n    refreshHomeMarkerOnMap();\n    syncNavVoiceToggleUi();",
            1,
        )

    if "protected void onPause()" in src and "saveTripStateToPrefs(false);" not in src.split("protected void onPause()")[1].split("}")[0]:
        src = src.replace(
            "protected void onPause() {",
            "protected void onPause() {\n    saveTripStateToPrefs(false);\n    persistWeatherSnapshot();",
            1,
        )

    if "protected void onStop()" not in src and "protected void onDestroy()" in src:
        stop_cb = r"""
  @Override
  protected void onStop() {
    saveTripStateToPrefs(false);
    persistWeatherSnapshot();
    super.onStop();
  }
"""
        src = src.replace("protected void onDestroy()", stop_cb + "\n  @Override\n  protected void onDestroy()", 1)

    if "protected void onRequestPermissionsResult(" not in src and "protected void onDestroy()" in src:
        perm_cb = r"""
  @Override
  public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
    super.onRequestPermissionsResult(requestCode, permissions, grantResults);
    if (requestCode == 9501) {
      triggerWeatherRefreshFromGps(false);
    }
  }
"""
        src = src.replace("protected void onDestroy()", perm_cb + "\n  @Override\n  protected void onDestroy()", 1)

    return src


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
  }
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
    # If place lookup succeeds but OSRM servers fail, try the public Valhalla
    # automobile router using its OSRM-compatible GeoJSON response.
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
    if "tryValhallaRoadRoute(" not in src:
        m = re.search(r"void\s+fetchAndDrawOsrmRoute\s*\(", src)
        if m: src = src[:m.start()] + helper + "\n" + src[m.start():]
    # Ensure updates are applied even when inject_home_features detects an already-patched Home.java.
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
        m = re.search(r"void\s+updateCarMotion\s*\(", src)
        if m: src = src[:m.start()] + gps_helper + "\n" + src[m.start():]
    if "lastMotionLocationElapsedNs" not in src:
        src = src.replace("  boolean carMoving;", "  boolean carMoving;\n  android.location.Location lastMotionLocation;\n  long lastMotionLocationElapsedNs = 0L;", 1)
    if "lastMps = getLiveGpsSpeedMps();" not in src:
        src = src.replace("updateCarMotion(lastMps);", "lastMps = getLiveGpsSpeedMps();\n      updateCarMotion(lastMps);", 1)
    src = src.replace("      drawBackwardTaillightStreaks(cv, cx, topY, botY, h * 0.65f, w * 0.22f, effSpeed, phase);\n", "")
    # Robustly disable the extra red taillight overlay, regardless of indentation.
    src = re.sub(
        r"if\s*\(\s*carLightsView\s*!=\s*null\s*\)\s*\{[\s\S]*?carLightsView\.invalidate\(\)\s*;?\s*\}",
        "if (carLightsView != null) carLightsView.setVisibility(View.GONE);",
        src,
        count=1,
    )
    # The preceding block already hides the unwanted overlay; no second regex is needed.
    src = src.replace("      final double fDist = s
