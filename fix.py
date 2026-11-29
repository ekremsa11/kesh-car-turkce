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
    "area_osm_limit": "OSM varsayılan sunucusunda yüksek detay için seçili alan çok büyük",
    "area_too_big": "Seçili alan çok büyük, biraz yakınlaştırın",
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
        1 for x, y in corners if px[x, y][0] < 45 and px[x, y][1] < 45 and px[x, y][2] < 45
    )
    if dark_corners == 0:
        im.save(img_path, "PNG")
        return

    visited = [[False] * w for _ in range(h)]
    stack = []
    for sx, sy in corners:
        r, g, b, _ = px[sx, sy]
        if r < 45 and g < 45 and b < 45:
            stack.append((sx, sy))
            visited[sy][sx] = True

    while stack:
        x, y = stack.pop()
        r, g, b, a = px[x, y]
        if r < 55 and g < 55 and b < 55:
            px[x, y] = (r, g, b, 0)
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                    nr, ng, nb, _ = px[nx, ny]
                    if nr < 65 and ng < 65 and nb < 65:
                        visited[ny][nx] = True
                        stack.append((nx, ny))
        elif r < 95 and g < 95 and b < 95:
            lum = (r + g + b) / 3.0
            new_a = int(max(0, min(255, ((lum - 45.0) / 50.0) * 255)))
            px[x, y] = (r, g, b, min(a, new_a))

    im.save(img_path, "PNG")


def sync_car_assets():
    if Image is None:
        return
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
    off_src = next((p for p in targets if p.name == "car_off.png"), None)
    on_src = next((p for p in targets if p.name == "car_on.png"), None)
    gen_src = next((p for p in targets if p.name == "car_generic.png"), None)

    for dd in drawable_dirs:
        if off_src and off_src.is_file():
            (dd / "car_off.png").write_bytes(off_src.read_bytes())
        if on_src and on_src.is_file():
            (dd / "car_on.png").write_bytes(on_src.read_bytes())
        chosen = off_src or gen_src
        if chosen and chosen.is_file():
            (dd / "car_generic.png").write_bytes(chosen.read_bytes())
            xml_old = dd / "car_generic.xml"
            if xml_old.is_file():
                xml_old.unlink()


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

        # 1) Sağ panelde Wi-Fi/Bluetooth ile Müzik kartı arasına Hava Durumu Widget'ı yerleştir
        old_right_block = """    quick = glassBg(dp(26));
    quick.setOrientation(LinearLayout.HORIZONTAL);
    quick.setGravity(Gravity.CENTER);
    right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));
    buildStatus();
    LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(-1, 0, 1);
    mlp.topMargin = dp(14);
    right.addView(buildMedia(), mlp);"""

        new_right_block = """    quick = glassBg(dp(26));
    quick.setOrientation(LinearLayout.HORIZONTAL);
    quick.setGravity(Gravity.CENTER);
    right.addView(quick, new LinearLayout.LayoutParams(-1, dp(128)));
    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(88));
    wlp.topMargin = dp(12);
    right.addView(buildWeatherWidget(), wlp);
    buildStatus();
    LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(-1, 0, 1);
    mlp.topMargin = dp(12);
    right.addView(buildMedia(), mlp);"""

        if old_right_block in src:
            src = src.replace(old_right_block, new_right_block, 1)

        # fitPanel içindeki quickH ve mediaH değerlerini yeni widget yüksekliğine göre ayarla
        src = src.replace(
            "int quickH = shortScreen ? dp(124) : dp(170);\n    int mediaH = innerH - quickH - dp(14);",
            "int quickH = shortScreen ? dp(104) : dp(128);\n    int weatherH = dp(88);\n    int mediaH = innerH - quickH - weatherH - dp(24);",
            1,
        )

        # 2) buildStatus() içinden 3. hava durumu karosunu çıkar (sadece Wi-Fi ve Bluetooth kalsın)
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

        new_status = """  TextView wLoc, wRange;

  View buildWeatherWidget() {
    LinearLayout card = glassBg(dp(24));
    card.setOrientation(LinearLayout.HORIZONTAL);
    card.setGravity(Gravity.CENTER_VERTICAL);
    card.setPadding(dp(16), dp(10), dp(18), dp(10));
    wIc = new Glyph(Glyph.CLOUD);
    ImageView iv = new ImageView(this);
    iv.setBackground(circleBg(0xFFF59E0B));
    iv.setImageDrawable(wIc);
    iv.setPadding(dp(12), dp(12), dp(12), dp(12));
    iv.setElevation(dp(4));
    card.addView(iv, new LinearLayout.LayoutParams(dp(54), dp(54)));

    LinearLayout mid = new LinearLayout(this);
    mid.setOrientation(LinearLayout.VERTICAL);
    mid.setPadding(dp(14), 0, dp(8), 0);
    wLoc = text(15, TXT, "sans-serif-medium");
    wLoc.setText("Konum bekleniyor");
    wLoc.setSingleLine(true);
    wLoc.setEllipsize(TextUtils.TruncateAt.END);
    mid.addView(wLoc);
    wSub = text(13, MUTED, "sans-serif");
    wSub.setText(R.string.weather_searching);
    wSub.setSingleLine(true);
    wSub.setEllipsize(TextUtils.TruncateAt.END);
    mid.addView(wSub);
    card.addView(mid, new LinearLayout.LayoutParams(0, -2, 1));

    LinearLayout rightTemp = new LinearLayout(this);
    rightTemp.setOrientation(LinearLayout.VERTICAL);
    rightTemp.setGravity(Gravity.END);
    wVal = text(24, TXT, "sans-serif-black");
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

  void buildStatus() {
    wifiIc = new Glyph(Glyph.WIFI);
    btIc = new Glyph(Glyph.BT);
    wifiBg = circleBg(0xFF3B82F6);
    btBg = circleBg(0xFF6366F1);
    View w = statusTile(wifiBg, wifiIc, getString(R.string.wifi), 0);
    View b = statusTile(btBg, btIc, getString(R.string.bluetooth), 1);
    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });
    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });
  }"""

        if old_status in src:
            src = src.replace(old_status, new_status, 1)

        # 3) Hava durumu güncellemesinde dereceyi ve alt/üst sıcaklığı widget'a yaz
        old_weather_ui = """          String extra = "   ↑" + max + "° ↓" + min + "°";
          android.text.SpannableString sp = new android.text.SpannableString(t + "°" + extra);
          int st = sp.length() - extra.length();
          sp.setSpan(new android.text.style.RelativeSizeSpan(0.75f), st, sp.length(), 0);
          sp.setSpan(new android.text.style.ForegroundColorSpan(MUTED), st, sp.length(), 0);
          wVal.setText(sp);
          wSub.setText(weatherText(code));"""

        new_weather_ui = """          wVal.setText(t + "°");
          if (wRange != null) wRange.setText("↑" + max + "° ↓" + min + "°");
          wSub.setText(weatherText(code));"""

        if old_weather_ui in src:
            src = src.replace(old_weather_ui, new_weather_ui, 1)

        # Konum/şehir adını hava durumu widget'ındaki wLoc alanına da aktar
        src = src.replace(
            "        street.setText(r);",
            "        street.setText(r);\n        if (wLoc != null) { String[] parts = r.split(\" · \"); wLoc.setText(parts[parts.length - 1]); }",
        )
        src = src.replace(
            "        if (!txt.equals(offlineShown)) { street.setText(txt); offlineShown = txt; }",
            "        if (!txt.equals(offlineShown)) { street.setText(txt); offlineShown = txt; if (wLoc != null && city != null) wLoc.setText(city); }",
        )

        # 4) Araç bilgisi varsayılanı: Fiat Linea 2012 • 16 ALJ 169 • Beyaz (Gümüş varsa temizle)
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

        # 5) Hareketli yol animasyonu + hareket/duruş görseli (car_off / car_on)
        old_stage = """    FrameLayout.LayoutParams cl = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM);
    cl.bottomMargin = dp(16);
    stage.addView(carImg, cl);"""

        new_stage = """    roadView = new RoadMotionView(this);
    FrameLayout.LayoutParams rvl = new FrameLayout.LayoutParams(-1, dp(52), Gravity.BOTTOM);
    rvl.bottomMargin = dp(4);
    stage.addView(roadView, rvl);
    FrameLayout.LayoutParams cl = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM);
    cl.bottomMargin = dp(16);
    stage.addView(carImg, cl);"""

        if old_stage in src:
            src = src.replace(old_stage, new_stage, 1)

        # showSpeed() içine araç hareket durumunu bağla
        old_show_speed = """  void showSpeed() {
    if (lastMps < 0) return;
    int v = Math.round(lastMps * (mph ? 2.2369363f : 3.6f));
    setIfChanged(speedNum, String.valueOf(v < 2 ? 0 : v));
  }"""

        new_show_speed = """  RoadMotionView roadView;
  boolean carMoving;

  void updateCarMotion(float mps) {
    boolean moving = mps > 0.5f;
    if (roadView != null) roadView.setSpeedMps(moving ? mps : 0f);
    if (moving != carMoving) {
      carMoving = moving;
      if (carImg != null && !new File(getFilesDir(), CAR_PHOTO).isFile()) {
        int resId = getResources().getIdentifier(moving ? "car_on" : "car_off", "drawable", getPackageName());
        carImg.setImageResource(resId != 0 ? resId : R.drawable.car_generic);
      }
    }
  }

  class RoadMotionView extends View {
    final Paint roadPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint stripePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    float offset = 0f, speedMps = 0f;
    long lastFrame = 0L;

    RoadMotionView(Context c) {
      super(c);
      roadPaint.setColor(0x550F172A);
      stripePaint.setColor(0xCCFFFFFF);
      stripePaint.setStrokeCap(Paint.Cap.ROUND);
    }

    void setSpeedMps(float mps) {
      speedMps = mps;
      if (mps > 0.5f) {
        lastFrame = SystemClock.uptimeMillis();
        invalidate();
      }
    }

    @Override protected void onDraw(Canvas cv) {
      float w = getWidth(), h = getHeight();
      if (w <= 0 || h <= 0) return;
      cv.drawRoundRect(dp(12), h * 0.25f, w - dp(12), h * 0.9f, dp(14), dp(14), roadPaint);
      float dashW = dp(34), gapW = dp(26), step = dashW + gapW;
      stripePaint.setStrokeWidth(dp(4));
      float y = h * 0.58f;
      for (float x = -step + (offset % step); x < w - dp(16); x += step) {
        float sx = Math.max(dp(20), x);
        float ex = Math.min(w - dp(20), x + dashW);
        if (ex > sx) cv.drawLine(sx, y, ex, y, stripePaint);
      }
      if (speedMps > 0.5f) {
        long now = SystemClock.uptimeMillis();
        float dt = Math.min(0.05f, (now - lastFrame) / 1000f);
        lastFrame = now;
        offset -= speedMps * dp(18) * dt;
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

        # loadCarImage() içinde car_off / car_generic önceliği
        old_load_car = """    if (!f.isFile()) { carImg.setImageResource(R.drawable.car_generic); return; }"""
        new_load_car = """    if (!f.isFile()) {
      int offId = getResources().getIdentifier(carMoving ? "car_on" : "car_off", "drawable", getPackageName());
      carImg.setImageResource(offId != 0 ? offId : R.drawable.car_generic);
      return;
    }"""
        if old_load_car in src:
            src = src.replace(old_load_car, new_load_car, 1)

        hf.write_text(src, encoding="utf-8")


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
    patch_remaining_strings(present_keys)


if __name__ == "__main__":
    main()
