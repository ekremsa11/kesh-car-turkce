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
    "car_label": "ARABAM",
    "car_default_name": "Fiat Linea 2012",
    "car_default_details": "16 ALJ 169 • Beyaz",
    "car_edit": "Düzenle",
    "car_edit_title": "Araç Bilgileri",
    "car_name_hint": "Araç adı (ör. Fiat Linea 2012)",
    "car_details_hint": "Plaka / renk (ör. 16 ALJ 169 • Beyaz)",
    "car_choose_photo": "Fotoğraf Seç",
    "car_remove_photo": "Fotoğrafı Kaldır",
    "car_photo_error": "Fotoğraf kaydedilemedi",
    "car_no_gallery": "Galeri uygulaması bulunamadı",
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
    "panel_medium": "Orta (%32)",
    "panel_small": "Dar (%20)",
    "panel_hidden": "Gizli",
    "settings_offline_maps": "ÇEVRİMDIŞI HARİTALAR",
    "offline_none": "İndirilmiş çevrimdışı harita yok",
    "offline_area_info": "%1$s • %2$s\%3$s",
    "offline_other_server": "Farklı sunucu",
    "offline_show": "Göster",
    "offline_delete": "Sil",
    "offline_delete_confirm": "\"%1$s\" çevrimdışı haritası silinsin mi?",
    "offline_choose_area": "Bölge Seç ve İndir",
    "offline_downloading": "%1$s indiriliyor... \%\%\%2$d",
    "offline_failed": "Harita indirilemedi",
    "offline_partial": "%1$s kısmen indirildi (%2$d hata)",
    "offline_done": "%1$s indirildi",
    "offline_cancel_confirm": "\"%1$s\" indirmesi iptal edilsin mi?",
    "offline_stop": "Durdur",
    "offline_keep": "Devam Et",
    "detail_low": "Düşük",
    "detail_medium": "Orta",
    "detail_high": "Yüksek",
    "detail_max": "En Yüksek",
    "settings_server": "HARİTA SUNUCUSU",
    "server_osm": "OpenStreetMap (Varsayılan)",
    "server_hint": "{z}/{x}/{y} şablonu girilmezse OpenStreetMap kullanılır",
    "server_change": "Sunucuyu Değiştir",
    "server_title": "Harita Sunucusu URL",
    "server_help": "Örnek: https://tile.example.com/{z}/{x}/{y}.png",
    "server_invalid": "Geçerli bir {z}, {x}, {y} içeren http(s) URL girin",
    "server_osm_short": "OSM Varsayılan",
    "settings_streets": "ÇEVRİMDIŞI SOKAK VERİSİ",
    "settings_streets_hint": "İnternetsiz sokak adı için streets.bin içe aktarabilirsiniz",
    "settings_streets_import": "streets.bin İçe Aktar",
    "streets_imported": "Sokak verisi içe aktarıldı",
    "streets_invalid": "Geçersiz streets.bin dosyası",
    "area_search_hint": "İl, ilçe veya bölge ara...",
    "area_search": "Ara",
    "area_title": "SEÇİLİ BÖLGE",
    "area_detail": "Detay: %1$s",
    "area_download": "İndir",
    "area_osm_limit": "OSM sunucusunda geniş alan için detay seviyesini düşürebilirsiniz",
    "area_too_big": "Alan çok geniş, biraz daha yakınlaştırın",
    "area_size": "%1$s karo • Tahmini %2$s",
    "area_not_found": "Konum bulunamadı",
    "area_name_hint": "Bölge adı",
    "area_name_title": "Bölgeye İsim Ver",
    "area_default_name": "Bölge %1$d",
    "trip": "YOLCULUK",
    "driving": "SÜRÜŞ",
    "top_speed": "EN YÜKSEK HIZ",
    "total": "TOPLAM",
    "trip_none": "Aktif yolculuk yok • GPS ile ölçülüyor",
    "trip_since": "Başlangıç: %1$s",
    "you_are_on": "BULUNDUĞUNUZ YOL",
    "where_to": "Nereye?",
    "searching_gps": "GPS aranıyor...",
    "gps_off": "GPS kapalı",
    "gps_off_label": "GPS KAPALI",
    "gps_searching_label": "GPS ARANIYOR",
    "gps_last_position_label": "SON KONUM",
    "offline_last_street": "SON BİLİNEN SOKAK",
    "no_location_permission": "Konum izni verilmedi",
    "osm_attribution": "© OpenStreetMap katkıda bulunanlar",
    "wifi": "Wi-Fi",
    "bluetooth": "Bluetooth",
    "state_off": "Kapalı",
    "wifi_no_network": "Ağ Yok",
    "wifi_connected": "Bağlı",
    "bt_device": "Bluetooth Cihazı",
    "bt_none_connected": "Bağlı cihaz yok",
    "weather_searching": "Hava durumu alınıyor...",
    "weather_clear": "Açık",
    "weather_partly_cloudy": "Parçalı Bulutlu",
    "weather_overcast": "Kapalı",
    "weather_fog": "Sisli",
    "weather_thunderstorm": "Fırtına",
    "weather_showers": "Sağanak Yağışlı",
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
        try:
            tree = ET.parse(strings_file)
            root = tree.getroot()
            for elem in root.findall("string"):
                k = elem.attrib.get("name", "")
                if k:
                    present_keys.add(k)
                if k in TR_STRINGS:
                    elem.text = TR_STRINGS[k]
            tree.write(strings_file, encoding="utf-8", xml_declaration=True)
        except Exception:
            txt = strings_file.read_text(encoding="utf-8", errors="ignore")
            new_txt = txt
            for k, tr in TR_STRINGS.items():
                present_keys.add(k)
                new_txt = re.sub(
                    rf'(<string\s+name="{re.escape(k)}"[^>]*>)([\s\S]*?)(</string>)',
                    lambda m, t=tr: f"{m.group(1)}{t}{m.group(3)}",
                    new_txt,
                )
            if new_txt != txt:
                strings_file.write_text(new_txt, encoding="utf-8")
    return present_keys


def strip_old_road_and_car_blocks(src: str) -> str:
    src = re.sub(
        r"\n?\s*RoadMotionView\s+roadView;\s*\n\s*boolean\s+carMoving;\s*",
        "\n",
        src,
    )
    src = re.sub(
        r"\n?\s*void\s+updateCarMotion\s*\(\s*float\s+mps\s*\)\s*\{[\s\S]*?\n\s*\}\s*\n(?=\s*class\s+RoadMotionView\b)",
        "\n",
        src,
    )
    src = re.sub(
        r"\n?\s*class\s+RoadMotionView\s+extends\s+View\s*\{[\s\S]*?\n\s*\}\s*\n",
        "\n",
        src,
    )
    src = re.sub(
        r"\s*roadView\s*=\s*new\s+RoadMotionView\(this\);\s*\n\s*FrameLayout\.LayoutParams\s+rvl\s*=\s*new\s+FrameLayout\.LayoutParams\([^;]*\);\s*\n\s*rvl\.bottomMargin\s*=\s*dp\(\d+\);\s*\n\s*stage\.addView\(roadView,\s*rvl\);\s*\n",
        "\n",
        src,
    )
    src = re.sub(
        r"\n\s*updateCarMotion\(lastMps\);\s*",
        "\n",
        src,
    )
    src = re.sub(
        r"\n\s*carImg\.setTranslationY\([^;]*\);\s*",
        "\n",
        src,
    )
    src = re.sub(
        r"\n\s*roadView\.setElevation\([^;]*\);\s*\n\s*carImg\.setElevation\([^;]*\);\s*",
        "\n",
        src,
    )
    src = re.sub(
        r"\n\s*syncWeatherLocationLabel\([^;]*\);\s*\n\s*maybeWeather\(\);\s*",
        "\n",
        src,
    )
    return src


def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts]
    for hf in home_files:
        src = hf.read_text(encoding="utf-8", errors="ignore")
        src = strip_old_road_and_car_blocks(src)

        if "buildWeatherWidget()" not in src:
            src = re.sub(
                r"(right\.addView\(quick,\s*new\s+LinearLayout\.LayoutParams\(-1,\s*dp\(\d+\)\)\);)",
                lambda m: (
                    m.group(1)
                    + "\n    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(92));"
                    + "\n    wlp.topMargin = dp(12);"
                    + "\n    right.addView(buildWeatherWidget(), wlp);"
                ),
                src,
                count=1,
            )

        if "boolean isWinterTireSeason()" not in src:
            helper_methods = """  TextView wLoc, wRange, wAlert, qAppVal, qAppSub;
  ImageView qAppIv;
  GradientDrawable qAppBg;
  static final String PREF_QUICK_PKG = "quick_tile_pkg";
  static final String PREF_QUICK_LBL = "quick_tile_lbl";

  boolean isWinterTireSeason() {
    java.util.Calendar cal = java.util.Calendar.getInstance();
    int m = cal.get(java.util.Calendar.MONTH);
    int d = cal.get(java.util.Calendar.DAY_OF_MONTH);
    if (m == java.util.Calendar.NOVEMBER && d >= 15) return true;
    if (m == java.util.Calendar.DECEMBER || m == java.util.Calendar.JANUARY || m == java.util.Calendar.FEBRUARY || m == java.util.Calendar.MARCH) return true;
    if (m == java.util.Calendar.APRIL && d <= 15) return true;
    return false;
  }

  String buildWeatherAlertText(int tempC, int code) {
    boolean frost = tempC <= 0;
    boolean cold7 = tempC <= 7;
    boolean winterPeriod = isWinterTireSeason();
    boolean severe = code == 95 || code == 96 || code == 99 || code == 71 || code == 73 || code == 75 || code == 65 || code == 82 || code == 45 || code == 48;
    if (frost) {
      return winterPeriod ? "DON / BUZLANMA • Kış lastiği (15 Kas-15 Nis)" : "DON / BUZLANMA RİSKİ • 7°C altı kış lastiği";
    }
    if (severe && cold7) {
      return "Kritik hava • Kış lastiği kontrolü önerilir";
    }
    if (severe) {
      return "Dikkat: Önemli hava olayı uyarısı";
    }
    if (cold7 && winterPeriod) {
      return "7°C altı • Kış lastiği dönemi (15 Kas-15 Nis)";
    }
    if (cold7) {
      return "7°C altı • Kış lastiği kullanın";
    }
    if (winterPeriod) {
      return "Kış lastiği dönemi (15 Kas–15 Nis)";
    }
    return "";
  }

  void syncWeatherLocationLabel(int resId) {
    if (resId != 0) syncWeatherLocationLabel(getString(resId));
  }

  void syncWeatherLocationLabel(String locText) {
    if (wLoc != null && locText != null && !locText.trim().isEmpty()) {
      String[] parts = locText.split(" · ");
      String clean = parts[parts.length - 1].trim();
      if (!clean.isEmpty() && !clean.equalsIgnoreCase("GPS ARANIYOR") && !clean.equalsIgnoreCase("GPS KAPALI")) {
        wLoc.setText(clean);
      }
    }
  }

  boolean isTempLabel(String s) {
    if (s == null || s.length() < 2 || !s.endsWith("°")) return false;
    String body = s.substring(0, s.length() - 1).trim();
    if (body.isEmpty()) return false;
    int start = (body.charAt(0) == '-') ? 1 : 0;
    if (start >= body.length()) return false;
    for (int i = start; i < body.length(); i++) {
      if (!Character.isDigit(body.charAt(i))) return false;
    }
    return true;
  }

  void syncWeatherFromExistingViews() {
    if (wLoc != null && street != null) {
      CharSequence st = street.getText();
      if (st != null) syncWeatherLocationLabel(st.toString());
    }
    if (wVal != null && speedNum != null && (wVal.getText() == null || "--°".contentEquals(wVal.getText()))) {
      for (int i = 0; i < right.getChildCount(); i++) {
        View ch = right.getChildAt(i);
        if (ch instanceof LinearLayout && ch != quick) {
          LinearLayout row = (LinearLayout) ch;
          if (row.getChildCount() >= 3) {
            View last = row.getChildAt(row.getChildCount() - 1);
            if (last instanceof LinearLayout) {
              LinearLayout tile = (LinearLayout) last;
              for (int j = 0; j < tile.getChildCount(); j++) {
                View tv = tile.getChildAt(j);
                if (tv instanceof TextView) {
                  String txt = ((TextView) tv).getText().toString().trim();
                  if (isTempLabel(txt)) {
                    wVal.setText(txt);
                    if (wSub != null && "Hava durumu alınıyor...".contentEquals(wSub.getText())) {
                      wSub.setText("Güncel konum");
                    }
                    break;
                  }
                }
              }
            }
          }
        }
      }
    }
  }

  void openQuickAppPicker() {
    android.content.pm.PackageManager pm = getPackageManager();
    android.content.Intent mainIntent = new android.content.Intent(android.content.Intent.ACTION_MAIN, null);
    mainIntent.addCategory(android.content.Intent.CATEGORY_LAUNCHER);
    java.util.List<android.content.pm.ResolveInfo> list = pm.queryIntentActivities(mainIntent, 0);
    java.util.Collections.sort(list, (a, b) -> a.loadLabel(pm).toString().compareToIgnoreCase(b.loadLabel(pm).toString()));
    String[] names = new String[list.size() + 1];
    String[] pkgs = new String[list.size() + 1];
    names[0] = "Kısayolu Kaldır";
    pkgs[0] = "";
    for (int i = 0; i < list.size(); i++) {
      names[i + 1] = list.get(i).loadLabel(pm).toString();
      pkgs[i + 1] = list.get(i).activityInfo.packageName;
    }
    new android.app.AlertDialog.Builder(this)
        .setTitle("Kısayol Uygulaması Seç")
        .setItems(names, (d, which) -> {
          android.content.SharedPreferences sp = getSharedPreferences("launcher_prefs", MODE_PRIVATE);
          if (which == 0) {
            sp.edit().remove(PREF_QUICK_PKG).remove(PREF_QUICK_LBL).apply();
          } else {
            sp.edit().putString(PREF_QUICK_PKG, pkgs[which]).putString(PREF_QUICK_LBL, names[which]).apply();
          }
          refreshQuickAppTile();
        })
        .show();
  }

  void refreshQuickAppTile() {
    if (qAppVal == null || qAppSub == null || qAppIv == null) return;
    android.content.SharedPreferences sp = getSharedPreferences("launcher_prefs", MODE_PRIVATE);
    String pkg = sp.getString(PREF_QUICK_PKG, "");
    String lbl = sp.getString(PREF_QUICK_LBL, "");
    if (pkg != null && !pkg.isEmpty()) {
      try {
        android.graphics.drawable.Drawable ic = getPackageManager().getApplicationIcon(pkg);
        qAppIv.setImageDrawable(ic);
        qAppIv.setPadding(dp(4), dp(4), dp(4), dp(4));
        qAppVal.setText(lbl != null && !lbl.isEmpty() ? lbl : "Uygulama");
        qAppSub.setText("Hızlı Aç");
        return;
      } catch (Exception ignored) {}
    }
    qAppIv.setImageDrawable(new Glyph(Glyph.PLUS));
    qAppIv.setPadding(dp(11), dp(11), dp(11), dp(11));
    qAppVal.setText("Uygulama");
    qAppSub.setText("Ekle");
  }

  View buildQuickAppTile() {
    LinearLayout tile = new LinearLayout(this);
    tile.setOrientation(LinearLayout.VERTICAL);
    tile.setGravity(Gravity.CENTER);
    tile.setPadding(dp(6), dp(8), dp(6), dp(8));
    qAppBg = new GradientDrawable();
    qAppBg.setCornerRadius(dp(20));
    qAppBg.setColor(0x28FFFFFF);
    qAppBg.setStroke(dp(1), 0x33FFFFFF);
    tile.setBackground(qAppBg);

    qAppIv = new ImageView(this);
    qAppIv.setBackground(circleBg(0xFF475569));
    tile.addView(qAppIv, new LinearLayout.LayoutParams(dp(42), dp(42)));

    qAppVal = text(13, TXT, "sans-serif-medium");
    qAppVal.setGravity(Gravity.CENTER);
    qAppVal.setSingleLine(true);
    qAppVal.setEllipsize(TextUtils.TruncateAt.END);
    LinearLayout.
