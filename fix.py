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
    "offline_area_info": "%1$s • %2$s%3$s",
    "offline_other_server": "Farklı sunucu",
    "offline_show": "Göster",
    "offline_delete": "Sil",
    "offline_delete_confirm": "\"%1$s\" çevrimdışı haritası silinsin mi?",
    "offline_choose_area": "Bölge Seç ve İndir",
    "offline_downloading": "%1$s indiriliyor... %%%2$d",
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
                    rf"\g<1>{tr}\g<3>",
                    new_txt,
                )
            if new_txt != txt:
                strings_file.write_text(new_txt, encoding="utf-8")
    return present_keys


def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts]
    for hf in home_files:
        src = hf.read_text(encoding="utf-8", errors="ignore")

        old_right = """    quick = glassBg(dp(26));
    quick.setOrientation(LinearLayout.HORIZONTAL);
    quick.setGravity(Gravity.CENTER);
    right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));
    buildStatus();
    LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(-1, 0, 1);
    mlp.topMargin = dp(14);
    right.addView(buildMedia(), mlp);"""

        new_right = """    quick = glassBg(dp(26));
    quick.setOrientation(LinearLayout.HORIZONTAL);
    quick.setGravity(Gravity.CENTER);
    right.addView(quick, new LinearLayout.LayoutParams(-1, dp(132)));
    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(92));
    wlp.topMargin = dp(12);
    right.addView(buildWeatherWidget(), wlp);
    buildStatus();
    LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(-1, 0, 1);
    mlp.topMargin = dp(12);
    right.addView(buildMedia(), mlp);"""

        if old_right in src:
            src = src.replace(old_right, new_right, 1)

        src = src.replace(
            "int quickH = shortScreen ? dp(124) : dp(170);\n    int mediaH = innerH - quickH - dp(14);",
            "int quickH = shortScreen ? dp(108) : dp(132);\n    int weatherH = dp(92);\n    int mediaH = innerH - quickH - weatherH - dp(24);",
            1,
        )

        old_status = """  void buildStatus() {
    wifiIc = new Glyph(Glyph.WIFI);
    btIc = new Glyph(Glyph.BT);
    wIc = new Glyph(Glyph.CLOUD);
    wifiBg = circleBg(0xFF3B82F6);
    btBg = circleBg(0xFF6366F1);
    View w = statusTile(wifiBg, wifiIc, getString(R.string.wifi), 0);
    View b = statusTile(btBg, btIc, getString(R.string.bluetooth), 1);
    View t = statusTile(circleBg(0xFFF59E0B), wIc, "--°", 2);
    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });
    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });
    t.setOnClickListener(v -> { lastWeatherAt = 0; maybeWeather(); });
    wSub.setText(R.string.weather_searching);
  }"""

        new_status = """  TextView wLoc, wRange, wAlert, qAppVal, qAppSub;
  ImageView qAppIv;
  GradientDrawable qAppBg;
  static final int QUICK_SLOT = 99;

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

  View buildWeatherWidget() {
    LinearLayout card = glassBg(dp(24));
    card.setOrientation(LinearLayout.HORIZONTAL);
    card.setGravity(Gravity.CENTER_VERTICAL);
    card.setPadding(dp(16), dp(8), dp(18), dp(8));
    wIc = new Glyph(Glyph.CLOUD);
    ImageView iv = new ImageView(this);
    iv.setBackground(circleBg(0xFFF59E0B));
    iv.setImageDrawable(wIc);
    iv.setPadding(dp(11), dp(11), dp(11), dp(11));
    iv.setElevation(dp(4));
    card.addView(iv, new LinearLayout.LayoutParams(dp(50), dp(50)));

    LinearLayout mid = new LinearLayout(this);
    mid.setOrientation(LinearLayout.VERTICAL);
    mid.setPadding(dp(14), 0, dp(8), 0);
    wLoc = text(15, TXT, "sans-serif-medium");
    wLoc.setText("Konum bekleniyor");
    wLoc.setSingleLine(true);
    wLoc.setEllipsize(TextUtils.TruncateAt.END);
    mid.addView(wLoc);
    wSub = text(12, MUTED, "sans-serif");
    wSub.setText(R.string.weather_searching);
    wSub.setSingleLine(true);
    wSub.setEllipsize(TextUtils.TruncateAt.END);
    mid.addView(wSub);
    wAlert = text(11, 0xFFFBBF24, "sans-serif-medium");
    String initAlert = buildWeatherAlertText(99, 0);
    wAlert.setText(initAlert);
    wAlert.setVisibility(initAlert.isEmpty() ? View.GONE : View.VISIBLE);
    wAlert.setSingleLine(true);
    wAlert.setEllipsize(TextUtils.TruncateAt.END);
    mid.addView(wAlert);
    card.addView(mid, new LinearLayout.LayoutParams(0, -2, 1));

    LinearLayout rightTemp = new LinearLayout(this);
    rightTemp.setOrientation(LinearLayout.VERTICAL);
    rightTemp.setGravity(Gravity.END);
    wVal = text(23, TXT, "sans-serif-black");
    wVal.setText("--°");
    wVal.setIncludeFontPadding(false);
    rightTemp.addView(wVal);
    wRange = text(11, MUTED, "sans-serif-medium");
    wRange.setText("");
    rightTemp.addView(wRange);
    card.addView(rightTemp, new LinearLayout.LayoutParams(-2, -2));

    card.setOnClickListener(v -> { lastWeatherAt = 0; maybeWeather(); });
    press(card);
    return card;
  }

  void updateQuickAppTile() {
    if (qAppIv == null) return;
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String pkg = sp.getString("quick_app_pkg", null);
    String cls = sp.getString("quick_app_cls", null);
    String lbl = sp.getString("quick_app_lbl", null);
    Intent it = pkg == null ? null : launchIntent(pkg, cls);
    Drawable ic = null;
    if (it != null) {
      try { ic = getPackageManager().getActivityIcon(it); } catch (Exception ignored) {}
    }
    if (ic != null) {
      qAppIv.setPadding(dp(8), dp(8), dp(8), dp(8));
      qAppIv.setImageDrawable(ic);
      qAppBg.setColor(0x26FFFFFF);
      qAppVal.setText(lbl != null && !lbl.isEmpty() ? lbl : pmLabel(pkg));
      qAppSub.setText("Kısayol");
    } else {
      qAppIv.setPadding(dp(18), dp(18), dp(18), dp(18));
      qAppIv.setImageDrawable(new Plus());
      qAppBg.setColor(0x33FFFFFF);
      qAppVal.setText("Uygulama");
      qAppSub.setText("Ekle");
    }
  }

  void buildStatus() {
    wifiIc = new Glyph(Glyph.WIFI);
    btIc = new Glyph(Glyph.BT);
    wifiBg = circleBg(0xFF3B82F6);
    btBg = circleBg(0xFF6366F1);
    qAppBg = circleBg(0x33FFFFFF);
    View w = statusTile(wifiBg, wifiIc, getString(R.string.wifi), 0);
    View b = statusTile(btBg, btIc, getString(R.string.bluetooth), 1);

    LinearLayout q = new LinearLayout(this);
    q.setOrientation(LinearLayout.VERTICAL);
    q.setGravity(Gravity.CENTER);
    q.setPadding(dp(6), 0, dp(6), 0);
    qAppIv = new ImageView(this);
    qAppIv.setBackground(qAppBg);
    qAppIv.setElevation(dp(6));
    q.addView(qAppIv, new LinearLayout.LayoutParams(dp(64), dp(64)));
    qAppVal = text(15, TXT, "sans-serif-medium");
    qAppVal.setSingleLine(true);
    qAppVal.setEllipsize(TextUtils.TruncateAt.END);
    qAppVal.setGravity(Gravity.CENTER);
    qAppVal.setPadding(0, dp(8), 0, 0);
    q.addView(qAppVal, new LinearLayout.LayoutParams(-1, -2));
    qAppSub = text(12, MUTED, "sans-serif");
    qAppSub.setSingleLine(true);
    qAppSub.setEllipsize(TextUtils.TruncateAt.END);
    qAppSub.setGravity(Gravity.CENTER);
    q.addView(qAppSub, new LinearLayout.LayoutParams(-1, -2));
    press(q);
    quick.addView(q, new LinearLayout.LayoutParams(0, -1, 1));
    updateQuickAppTile();

    q.setOnClickListener(v -> {
      android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
      String pkg = sp.getString("quick_app_pkg", null);
      String cls = sp.getString("quick_app_cls", null);
      if (pkg != null && open(pkg, cls)) return;
      openDrawer(QUICK_SLOT);
    });
    q.setOnLongClickListener(v -> { openDrawer(QUICK_SLOT); return true; });

    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });
    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });
  }"""

        if old_status in src:
            src = src.replace(old_status, new_status, 1)

        src = src.replace(
            "if (slot >= 0 && loadFavs()[slot] != null) {",
            "if (slot == QUICK_SLOT && getSharedPreferences(\"home\", MODE_PRIVATE).getString(\"quick_app_pkg\", null) != null) {\n      TextView rmQ = text(17, 0xFFFDA4AF, \"sans-serif-medium\");\n      rmQ.setText(R.string.remove_shortcut);\n      rmQ.setPadding(dp(20), dp(10), dp(20), dp(10));\n      rmQ.setOnClickListener(v -> { closeDrawer(); getSharedPreferences(\"home\", MODE_PRIVATE).edit().remove(\"quick_app_pkg\").remove(\"quick_app_cls\").remove(\"quick_app_lbl\").apply(); updateQuickAppTile(); });\n      head.addView(rmQ);\n    } else if (slot >= 0 && slot < SLOTS && loadFavs()[slot] != null) {",
            1,
        )
        src = src.replace(
            "if (slot >= 0) { saveFav(slot, new String[]{names.get(idx.get(p)), r.activityInfo.packageName, r.activityInfo.name}); return; }",
            "if (slot == QUICK_SLOT) { getSharedPreferences(\"home\", MODE_PRIVATE).edit().putString(\"quick_app_pkg\", r.activityInfo.packageName).putString(\"quick_app_cls\", r.activityInfo.name).putString(\"quick_app_lbl\", names.get(idx.get(p))).apply(); updateQuickAppTile(); return; }\n      if (slot >= 0) { saveFav(slot, new String[]{names.get(idx.get(p)), r.activityInfo.packageName, r.activityInfo.name}); return; }",
            1,
        )
        src = src.replace("updateCanChip();", "updateCanChip(); updateQuickAppTile();", 1)

        old_weather_ui = """          String extra = "   ↑" + max + "° ↓" + min + "°";
          android.text.SpannableString sp = new android.text.SpannableString(t + "°" + extra);
          int st = sp.length() - extra.length();
          sp.setSpan(new android.text.style.RelativeSizeSpan(0.75f), st, sp.length(), 0);
          sp.setSpan(new android.text.style.ForegroundColorSpan(MUTED), st, sp.length(), 0);
          wVal.setText(sp);
          wSub.setText(weatherText(code));"""

        new_weather_ui = """          wVal.setText(t + "°");
          if (wRange != null) wRange.setText("↑" + max + "° ↓" + min + "°");
          wSub.setText(weatherText(code));
          if (wAlert != null) {
            String alertTxt = buildWeatherAlertText(t, code);
            wAlert.setText(alertTxt);
            wAlert.setVisibility(alertTxt.isEmpty() ? View.GONE : View.VISIBLE);
            wAlert.setTextColor(t <= 0 ? 0xFF38BDF8 : (t <= 7 ? 0xFFFBBF24 : 0xFF93C5FD));
          }"""

        if old_weather_ui in src:
            src = src.replace(old_weather_ui, new_weather_ui, 1)

        src = src.replace(
            "        street.setText(r);",
            "        street.setText(r);\n        if (wLoc != null) { String[] parts = r.split(\" · \"); wLoc.setText(parts[parts.length - 1]); }",
        )
        src = src.replace(
            "        if (!txt.equals(offlineShown)) { street.setText(txt); offlineShown = txt; }",
            "        if (!txt.equals(offlineShown)) { street.setText(txt); offlineShown = txt; if (wLoc != null && city != null) wLoc.setText(city); }",
        )

        old_car_info = """  void showCarInfo() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String n = sp.getString("car_name", ""), d = sp.getString("car_details", "");
    carName.setText(n.isEmpty() ? getString(R.string.car_default_name) : n);
    carDetails.setText(n.isEmpty() && d.isEmpty() ? getString(R.string.car_default_details) : d);
  }"""

        new_car_info = """  void showCarInfo() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String n = sp.getString("car_name", ""), d = sp.getString("car_details", "");
    if (d.contains("Gümüş")) {
      d = d.replace("Gümüş", "Beyaz");
      sp.edit().putString("car_details", d).apply();
    }
    carName.setText(n.isEmpty() ? "Fiat Linea 2012" : n);
    carDetails.setText(d.isEmpty() ? "16 ALJ 169 • Beyaz" : d);
  }"""

        if old_car_info in src:
            src = src.replace(old_car_info, new_car_info, 1)

        # Uzun perspektifli yol görünümü + zemin gölgesi + araç yerleşimi
        old_stage = """    FrameLayout.LayoutParams cl = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM);
    cl.bottomMargin = dp(16);
    stage.addView(carImg, cl);"""

        new_stage = """    roadView = new RoadMotionView(this);
    FrameLayout.LayoutParams rvl = new FrameLayout.LayoutParams(-1, dp(156), Gravity.BOTTOM);
    rvl.bottomMargin = dp(4);
    stage.addView(roadView, rvl);
    FrameLayout.LayoutParams cl = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM);
    cl.bottomMargin = dp(68);
    stage.addView(carImg, cl);"""

        if old_stage in src:
            src = src.replace(old_stage, new_stage, 1)

        old_show_speed = """  void showSpeed() {
    if (lastMps < 0) return;
    int v = Math.round(lastMps * (mph ? 2.2369363f : 3.6f));
    setIfChanged(speedNum, String.valueOf(v < 2 ? 0 : v));
  }"""

        new_show_speed = """  RoadMotionView roadView;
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
    final RectF shadowRect = new RectF();
    float phase = 0f, speedMps = 0f;
    boolean headlightGlow = false;
    long lastFrame = 0L;

    RoadMotionView(Context c) {
      super(c);
      roadFill.setColor(0x52050914);
      groundShadow.setColor(0xAA02040A);
      edgeLine.setColor(0xF2FFFFFF);
      edgeLine.setStyle(Paint.Style.STROKE);
      edgeLine.setStrokeCap(Paint.Cap.ROUND);
      centerDash.setColor(0xFAFFFFFF);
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
      float topY = h * 0.03f;
      float botY = h * 0.99f;
      float topHalf = w * 0.13f;
      float botHalf = w * 0.47f;

      // Aracın altına zemine basma hissi veren koyu gölge
      shadowRect.set(cx - w * 0.17f, 0f, cx + w * 0.17f, dp(14f));
      cv.drawOval(shadowRect, groundShadow);

      // Uzatılmış perspektif yol yüzeyi
      roadPath.reset();
      roadPath.moveTo(cx - topHalf, topY);
      roadPath.lineTo(cx + topHalf, topY);
      roadPath.lineTo(cx + botHalf, botY);
      roadPath.lineTo(cx - botHalf, botY);
      roadPath.close();
      cv.drawPath(roadPath, roadFill);

      // Hareket / far ışığı aktifken yol önünde yayılan ışık parlaması
      if (headlightGlow || speedMps > 0.6f) {
        float beamTop = topY + dp(4f);
        float beamBot = h * 0.72f;
        float beamRadius = w * 0.34f;
        android.graphics.RadialGradient rg = new android.graphics.RadialGradient(
            cx, beamTop + (beamBot - beamTop) * 0.25f, beamRadius,
            new int[]{0x66FFF3C4, 0x2EE0F2FE, 0x00000000},
            new float[]{0f, 0.55f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        beamPaint.setShader(rg);
        cv.save();
        cv.clipPath(roadPath);
        cv.drawRect(cx - beamRadius, beamTop, cx + beamRadius, beamBot, beamPaint);
        cv.restore();
      }

      // Sol ve sağ perspektif yol kenar çizgileri
      edgeLine.setStrokeWidth(dp(3.5f));
      cv.drawLine(cx - topHalf, topY, cx - botHalf, botY, edgeLine);
      cv.drawLine(cx + topHalf, topY, cx + botHalf, botY, edgeLine);

      // Orta kesikli çizgi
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

  void showSpeed() {
    if (lastMps < 0) return;
    int v = Math.round(lastMps * (mph ? 2.2369363f : 3.6f));
    setIfChanged(speedNum, String.valueOf(v < 2 ? 0 : v));
    updateCarMotion(lastMps);
  }"""

        if old_show_speed in src:
            src = src.replace(old_show_speed, new_show_speed, 1)

        old_load_car = """    if (!f.isFile()) { carImg.setImageResource(R.drawable.car_generic); return; }"""
        new_load_car = """    if (!f.isFile()) {
      int resId = getResources().getIdentifier(carMoving ? "car_on" : "car_off", "drawable", getPackageName());
      carImg.setImageResource(resId != 0 ? resId : R.drawable.car_generic);
      return;
    }"""
        if old_load_car in src:
            src = src.replace(old_load_car, new_load_car, 1)

        old_where_to = """    go.setOnClickListener(v -> { if (!open("com.waze", null)) open("com.google.android.apps.maps", null); });"""
        new_where_to = """    go.setOnClickListener(v -> openNavChooser());"""
        if old_where_to in src:
            src = src.replace(old_where_to, new_where_to, 1)

        nav_helper = """  void openNavChooser() {
    PackageManager pm = getPackageManager();
    Intent geo = new Intent(Intent.ACTION_VIEW, android.net.Uri.parse("geo:0,0?q="));
    List<ResolveInfo> list = pm.queryIntentActivities(geo, 0);
    final List<ResolveInfo> apps = new ArrayList<>();
    java.util.Set<String> seen = new java.util.HashSet<>();
    if (list != null) {
      for (ResolveInfo r : list) {
        String pkg = r.activityInfo.packageName;
        if (!pkg.equals(getPackageName()) && seen.add(pkg)) apps.add(r);
      }
    }
    String[] extraNavs = {"com.generalmagic.magicearth", "com.waze", "com.google.android.apps.maps", "ru.yandex.yandexmaps", "ru.yandex.yandexnavi", "com.here.app.maps", "com.sygic.aura"};
    for (String pkg : extraNavs) {
      if (seen.contains(pkg)) continue;
      Intent li = pm.getLaunchIntentForPackage(pkg);
      if (li != null) {
        ResolveInfo ri = pm.resolveActivity(li, 0);
        if (ri != null && seen.add(pkg)) apps.add(ri);
      }
    }
    if (apps.isEmpty()) {
      Toast.makeText(this, "Yüklü navigasyon uygulaması bulunamadı", Toast.LENGTH_SHORT).show();
      return;
    }
    if (apps.size() == 1) {
      open(apps.get(0).activityInfo.packageName, null);
      return;
    }
    String[] labels = new String[apps.size()];
    for (int i = 0; i < apps.size(); i++) labels[i] = String.valueOf(apps.get(i).loadLabel(pm));
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Navigasyon Uygulaması Seç")
        .setItems(labels, (dlg, which) -> open(apps.get(which).activityInfo.packageName, null))
        .setNegativeButton(R.string.cancel, null)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();
  }

  Intent launchIntent(String pkg, String act) {"""

        if "  Intent launchIntent(String pkg, String act) {" in src:
            src = src.replace("  Intent launchIntent(String pkg, String act) {", nav_helper, 1)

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
                new_txt = re.sub(
                    rf"\bgetString\(\s*R\.string\.{re.escape(k)}\s*\)",
                    f'"{escaped}"',
                    new_txt,
                )
                new_txt = re.sub(
                    rf"\bR\.string\.{re.escape(k)}\b",
                    f'"{escaped}"',
                    new_txt,
                )
        if new_txt != txt:
            path.write_text(new_txt, encoding="utf-8")


def main():
    sync_car_assets()
    present_keys = patch_strings_xml()
    patch_home_java()
    patch_map_limits()
    patch_remaining_strings(present_keys)


if __name__ == "__main__":
    main()
