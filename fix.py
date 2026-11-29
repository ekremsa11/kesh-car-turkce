#!/usr/bin/env python3
from pathlib import Path
import re
import xml.etree.ElementTree as ET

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
    "offline_area_info": r"%1$s • %2$s%3$s",
    "offline_other_server": "Farklı sunucu",
    "offline_show": "Göster",
    "offline_delete": "Sil",
    "offline_delete_confirm": "\"%1$s\" çevrimdışı haritası silinsin mi?",
    "offline_choose_area": "Bölge Seç ve İndir",
    "offline_downloading": r"%1$s indiriliyor... %%%2$d",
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

HELPERS = """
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
      roadFill.setColor(0x66050914);
      groundShadow.setColor(0xC802040A);
      edgeLine.setColor(0xFFFFFFFF);
      edgeLine.setStyle(Paint.Style.STROKE);
      edgeLine.setStrokeCap(Paint.Cap.ROUND);
      centerDash.setColor(0xFFFFFFFF);
      centerDash.setStyle(Paint.Style.STROKE);
      centerDash.setStrokeCap(Paint.Cap.ROUND);
    }
    void setSpeedMps(float mps) {
      speedMps = mps;
      if (mps > 0.6f) { lastFrame = SystemClock.uptimeMillis(); invalidate(); }
    }
    void setHeadlightGlow(boolean active) {
      if (headlightGlow != active) { headlightGlow = active; invalidate(); }
    }
    @Override protected void onDraw(Canvas cv) {
      float w = getWidth(), h = getHeight();
      if (w <= 0 || h <= 0) return;
      float cx = w * 0.5f, topY = h * 0.08f, botY = h * 0.98f;
      float topHalf = w * 0.14f, botHalf = w * 0.48f;
      shadowRect.set(cx - w * 0.16f, topY - dp(4f), cx + w * 0.16f, topY + dp(10f));
      cv.drawOval(shadowRect, groundShadow);
      roadPath.reset();
      roadPath.moveTo(cx - topHalf, topY); roadPath.lineTo(cx + topHalf, topY);
      roadPath.lineTo(cx + botHalf, botY); roadPath.lineTo(cx - botHalf, botY);
      roadPath.close();
      cv.drawPath(roadPath, roadFill);
      if (headlightGlow || speedMps > 0.6f) {
        float beamTop = topY + dp(2f), beamBot = h * 0.72f, beamRadius = w * 0.35f;
        android.graphics.RadialGradient rg = new android.graphics.RadialGradient(
            cx, beamTop + (beamBot - beamTop) * 0.22f, beamRadius,
            new int[]{0x70FFF3C4, 0x34E0F2FE, 0x00000000},
            new float[]{0f, 0.55f, 1f}, android.graphics.Shader.TileMode.CLAMP);
        beamPaint.setShader(rg);
        cv.save(); cv.clipPath(roadPath);
        cv.drawRect(cx - beamRadius, beamTop, cx + beamRadius, beamBot, beamPaint);
        cv.restore();
      }
      edgeLine.setStrokeWidth(dp(4f));
      cv.drawLine(cx - topHalf, topY, cx - botHalf, botY, edgeLine);
      cv.drawLine(cx + topHalf, topY, cx + botHalf, botY, edgeLine);
      float span = botY - topY;
      int segs = 5;
      for (int i = -1; i <= segs; i++) {
        float t0 = (i + phase) / (float) segs, t1 = t0 + 0.13f;
        float ct0 = Math.max(0f, Math.min(1f, t0)), ct1 = Math.max(0f, Math.min(1f, t1));
        if (ct1 > ct0) {
          float p0 = ct0 * ct0 * 0.5f + ct0 * 0.5f, p1 = ct1 * ct1 * 0.5f + ct1 * 0.5f;
          centerDash.setStrokeWidth(dp(3f) + dp(3.5f) * p1);
          cv.drawLine(cx, topY + span * p0, cx, topY + span * p1, centerDash);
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

  boolean isWinterTireSeason() {
    Calendar cal = Calendar.getInstance();
    int m = cal.get(Calendar.MONTH);
    int d = cal.get(Calendar.DAY_OF_MONTH);
    if (m == Calendar.NOVEMBER && d >= 15) return true;
    if (m == Calendar.DECEMBER || m == Calendar.JANUARY || m == Calendar.FEBRUARY || m == Calendar.MARCH) return true;
    if (m == Calendar.APRIL && d <= 15) return true;
    return false;
  }

  String buildWeatherAlertText(int tempC, int code) {
    boolean frost = tempC <= 0;
    boolean cold7 = tempC <= 7;
    boolean winterPeriod = isWinterTireSeason();
    boolean severe = code == 95 || code == 96 || code == 99 || code == 71 || code == 73 || code == 75 || code == 65 || code == 82 || code == 45 || code == 48;
    if (frost) return winterPeriod ? "DON / BUZLANMA • Kış lastiği (15 Kas-15 Nis)" : "DON / BUZLANMA RİSKİ • 7°C altı kış lastiği";
    if (severe && cold7) return "Kritik hava • Kış lastiği kontrolü önerilir";
    if (severe) return "Dikkat: Önemli hava olayı uyarısı";
    if (cold7 && winterPeriod) return "7°C altı • Kış lastiği dönemi (15 Kas-15 Nis)";
    if (cold7) return "7°C altı • Kış lastiği kullanın";
    if (winterPeriod) return "Kış lastiği dönemi (15 Kas–15 Nis)";
    return "";
  }

  String resolveWeatherCity(String raw) {
    if (raw == null) return "Bozüyük";
    String t = raw.trim();
    if (t.isEmpty() || t.equalsIgnoreCase("GPS ARANIYOR") || t.equalsIgnoreCase("GPS aranıyor...") || t.equalsIgnoreCase("GPS KAPALI")) {
      return "Bozüyük";
    }
    String[] parts = t.split(" · ");
    String clean = parts[parts.length - 1].trim();
    return clean.isEmpty() ? "Bozüyük" : clean;
  }

  void openQuickAppPicker() {
    PackageManager pm = getPackageManager();
    Intent mainIntent = new Intent(Intent.ACTION_MAIN, null);
    mainIntent.addCategory(Intent.CATEGORY_LAUNCHER);
    List<ResolveInfo> list = pm.queryIntentActivities(mainIntent, 0);
    Collections.sort(list, (a, b) -> a.loadLabel(pm).toString().compareToIgnoreCase(b.loadLabel(pm).toString()));
    String[] names = new String[list.size() + 1];
    String[] pkgs = new String[list.size() + 1];
    names[0] = "Kısayolu Kaldır";
    pkgs[0] = "";
    for (int i = 0; i < list.size(); i++) {
      names[i + 1] = list.get(i).loadLabel(pm).toString();
      pkgs[i + 1] = list.get(i).activityInfo.packageName;
    }
    new AlertDialog.Builder(this)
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
        Drawable ic = getPackageManager().getApplicationIcon(pkg);
        qAppIv.setImageDrawable(ic);
        qAppIv.setPadding(dp(4), dp(4), dp(4), dp(4));
        qAppVal.setText(lbl != null && !lbl.isEmpty() ? lbl : "Uygulama");
        qAppSub.setText("Hızlı Aç");
        return;
      } catch (Exception ignored) {}
    }
    qAppIv.setImageResource(android.R.drawable.ic_menu_add);
    qAppIv.setPadding(dp(10), dp(10), dp(10), dp(10));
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
    LinearLayout.LayoutParams vlp = new LinearLayout.LayoutParams(-1, -2);
    vlp.topMargin = dp(4);
    tile.addView(qAppVal, vlp);
    qAppSub = text(10, MUTED, "sans-serif");
    qAppSub.setGravity(Gravity.CENTER);
    qAppSub.setSingleLine(true);
    tile.addView(qAppSub);
    refreshQuickAppTile();
    tile.setOnClickListener(v -> {
      android.content.SharedPreferences sp = getSharedPreferences("launcher_prefs", MODE_PRIVATE);
      String pkg = sp.getString(PREF_QUICK_PKG, "");
      if (pkg != null && !pkg.isEmpty()) {
        Intent launch = getPackageManager().getLaunchIntentForPackage(pkg);
        if (launch != null) { startActivity(launch); return; }
      }
      openQuickAppPicker();
    });
    tile.setOnLongClickListener(v -> { openQuickAppPicker(); return true; });
    press(tile);
    return tile;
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
    wLoc.setText(resolveWeatherCity(street != null && street.getText() != null ? street.getText().toString() : null));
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
"""


def dedupe_fields(src: str) -> str:
    lines = src.splitlines()
    out = []
    seen_vars = set()
    for line in lines:
        stripped = line.strip()
        m_const = re.match(r"^(?:static\s+final\s+String\s+)(PREF_QUICK_PKG|PREF_QUICK_LBL)\s*=", stripped)
        if m_const:
            name = m_const.group(1)
            if name in seen_vars:
                continue
            seen_vars.add(name)
        m_field = re.match(r"^(?:TextView|ImageView|GradientDrawable|RoadMotionView|boolean)\s+([^;]+);$", stripped)
        if m_field and not stripped.startswith("final "):
            parts = [x.strip() for x in m_field.group(1).split(",")]
            kept = []
            for p in parts:
                var_name = p.split("=")[0].strip()
                if var_name in {"wLoc", "wRange", "wAlert", "qAppVal", "qAppSub", "qAppIv", "qAppBg", "roadView", "carMoving"}:
                    if var_name in seen_vars:
                        continue
                    seen_vars.add(var_name)
                kept.append(p)
            if not kept:
                continue
            indent = line[: len(line) - len(line.lstrip())]
            prefix = stripped.split()[0]
            out.append(f"{indent}{prefix} {', '.join(kept)};")
            continue
        out.append(line)
    return "\n".join(out) + ("\n" if src.endswith("\n") else "")


def dedupe_methods(src: str, method_name: str) -> str:
    pattern = re.compile(rf"\n\s*(?:[\w<>[\]]+\s+)+{re.escape(method_name)}\s*\([^)]*\)\s*\{{")
    matches = list(pattern.finditer(src))
    if len(matches) <= 1:
        return src
    for m in reversed(matches[1:]):
        start = m.start()
        brace_idx = src.find("{", m.start())
        depth = 0
        i = brace_idx
        while i < len(src):
            if src[i] == "{":
                depth += 1
            elif src[i] == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    while end < len(src) and src[end] in "\r\n":
                        end += 1
                    src = src[:start] + "\n" + src[end:]
                    break
            i += 1
    return src


def patch_strings_xml():
    for res_dir in ROOT.rglob("res"):
        if not res_dir.is_dir() or "build" in res_dir.parts:
            continue
        sf = res_dir / "values" / "strings.xml"
        if not sf.is_file():
            continue
        try:
            tree = ET.parse(sf)
            for elem in tree.getroot().findall("string"):
                k = elem.attrib.get("name", "")
                if k in TR_STRINGS:
                    elem.text = TR_STRINGS[k]
            tree.write(sf, encoding="utf-8", xml_declaration=True)
        except Exception:
            pass


def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts and ".git" not in p.parts]
    for p in home_files:
        src = p.read_text(encoding="utf-8", errors="ignore")

        if "TextView wLoc, wRange, wAlert, qAppVal, qAppSub;" not in src:
            src = re.sub(
                r"(\bTextView\b[^\n]*\bdockTemp\b[^\n]*;)",
                lambda m: m.group(1)
                + "\n  TextView wLoc, wRange, wAlert, qAppVal, qAppSub;\n"
                + "  ImageView qAppIv;\n"
                + "  GradientDrawable qAppBg;\n"
                + '  static final String PREF_QUICK_PKG = "quick_tile_pkg";\n'
                + '  static final String PREF_QUICK_LBL = "quick_tile_lbl";',
                src,
                count=1,
            )

        if "buildWeatherWidget()" not in src:
            src = re.sub(
                r"(right\.addView\(quick,\s*new\s+LinearLayout\.LayoutParams\(-1,\s*dp\(\d+\)\)\);)",
                lambda m: m.group(1)
                + "\n    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(96));\n"
                + "    wlp.topMargin = dp(12);\n"
                + "    right.addView(buildWeatherWidget(), wlp);",
                src,
                count=1,
            )

        if "buildQuickAppTile()" not in src:
            src, c_tile = re.subn(
                r"View\s+t\s*=\s*statusTile\([^;]*,\s*2\s*\);\s*\n[^\n]*w\.setOnClickListener[^\n]*\n[^\n]*b\.setOnClickListener[^\n]*\n[^\n]*t\.setOnClickListener[^\n]*\n[^\n]*wSub\.setText[^\n]*",
                "View qTile = buildQuickAppTile();\n"
                "    LinearLayout.LayoutParams qTileLp = new LinearLayout.LayoutParams(0, -1, 1);\n"
                "    qTileLp.leftMargin = dp(8);\n"
                "    quick.addView(qTile, qTileLp);\n"
                '    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });\n'
                '    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });',
                src,
                count=1,
            )
            if c_tile > 0:
                src = re.sub(
                    r"else\s*\{\s*wVal\s*=\s*v;\s*wSub\s*=\s*sub;\s*\}",
                    "else { /* wVal ve wSub alt kartta tutuluyor */ }",
                    src,
                    count=1,
                )

        # Konum satırında "GPS aranıyor..." yerine şehir/ilçe adı yaz
        src = re.sub(
            r"if\s*\(wLoc\s*!=\s*null[^)]*\)\s*\{[\s\S]*?\}\s*\n",
            lambda m: (
                "          if (wLoc != null) {\n"
                "            String rawSt = (street != null && street.getText() != null) ? street.getText().toString() : null;\n"
                "            wLoc.setText(resolveWeatherCity(rawSt));\n"
                "          }\n"
            ),
            src,
            count=1,
        )

        # roadView + carImg yerleştirme (ön/arka görünüm ve yol çizgileri)
        if "roadView = new RoadMotionView(this);" not in src:
            src = re.sub(
                r"([ \t]*)(stage\.addView\(\s*carImg\b[^\n]*;)",
                lambda m: (
                    f"{m.group(1)}{m.group(2)}\n"
                    f"{m.group(1)}carImg.setTranslationY(dp(24));\n"
                    f"{m.group(1)}roadView = new RoadMotionView(this);\n"
                    f"{m.group(1)}FrameLayout.LayoutParams rvl = new FrameLayout.LayoutParams(-1, dp(164), Gravity.BOTTOM);\n"
                    f"{m.group(1)}rvl.bottomMargin = dp(6);\n"
                    f"{m.group(1)}stage.addView(roadView, rvl);\n"
                    f"{m.group(1)}roadView.setElevation(dp(2));\n"
                    f"{m.group(1)}carImg.setElevation(dp(4));"
                ),
                src,
                count=1,
            )

        if "resolveWeatherCity" not in src:
            idx = src.rfind("}")
            if idx != -1:
                src = src[:idx] + HELPERS + "\n}\n"

        for fn in (
            "updateCarMotion",
            "isWinterTireSeason",
            "buildWeatherAlertText",
            "resolveWeatherCity",
            "openQuickAppPicker",
            "refreshQuickAppTile",
            "buildQuickAppTile",
            "buildWeatherWidget",
        ):
            src = dedupe_methods(src, fn)

        src = dedupe_fields(src)
        p.write_text(src, encoding="utf-8")


def main():
    patch_strings_xml()
    patch_home_java()


if __name__ == "__main__":
    main()
