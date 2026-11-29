#!/usr/bin/env python3
from pathlib import Path
import re

p = Path("Home.java")
src = p.read_text(encoding="utf-8")

# 1. Alanlar
if "TextView wLoc, wRange, wAlert, qAppVal, qAppSub;" not in src:
    src = src.replace(
        "  TextView streetLabel, clock, dockTemp, speedNum, street, mTitle, mArtist, mApp;",
        "  TextView streetLabel, clock, dockTemp, speedNum, street, mTitle, mArtist, mApp;\n"
        "  TextView wLoc, wRange, wAlert, qAppVal, qAppSub;\n"
        "  ImageView qAppIv;\n"
        "  GradientDrawable qAppBg;\n"
        '  static final String PREF_QUICK_PKG = "quick_tile_pkg";\n'
        '  static final String PREF_QUICK_LBL = "quick_tile_lbl";',
        1,
    )

# 2. Sağ panelde quick altına hava durumu kartı ekle
if "buildWeatherWidget()" not in src:
    src = src.replace(
        "    right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));",
        "    right.addView(quick, new LinearLayout.LayoutParams(-1, dp(156)));\n"
        "    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(96));\n"
        "    wlp.topMargin = dp(12);\n"
        "    right.addView(buildWeatherWidget(), wlp);",
        1,
    )

# 3. buildStatus içindeki 3. kutuyu (idx == 2) uygulama kısayol kutusuna çevir
old_status_tail = """    View w = statusTile(wifiBg, wifiIc, getString(R.string.wifi), 0);
    View b = statusTile(btBg, btIc, getString(R.string.bluetooth), 1);
    View t = statusTile(circleBg(0xFFF59E0B), wIc, "--°", 2);
    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });
    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });
    t.setOnClickListener(v -> { lastWeatherAt = 0; maybeWeather(); });
    wSub.setText(R.string.weather_searching);"""

new_status_tail = """    View w = statusTile(wifiBg, wifiIc, getString(R.string.wifi), 0);
    View b = statusTile(btBg, btIc, getString(R.string.bluetooth), 1);
    View qTile = buildQuickAppTile();
    LinearLayout.LayoutParams qTileLp = new LinearLayout.LayoutParams(0, -1, 1);
    qTileLp.leftMargin = dp(8);
    quick.addView(qTile, qTileLp);
    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });
    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });"""

assert old_status_tail in src, "buildStatus bloğu bulunamadı"
src = src.replace(old_status_tail, new_status_tail, 1)

# 4. maybeWeather içinde derece, alt/üst ve uyarıyı güncelle
old_weather_ui = """          wIc.kind = code == 0 ? Glyph.SUN : (code >= 51 ? Glyph.RAIN : Glyph.CLOUD);
          wIc.invalidateSelf();
          String extra = "   ↑" + max + "° ↓" + min + "°";
          android.text.SpannableString sp = new android.text.SpannableString(t + "°" + extra);
          int st = sp.length() - extra.length();
          sp.setSpan(new android.text.style.RelativeSizeSpan(0.75f), st, sp.length(), 0);
          sp.setSpan(new android.text.style.ForegroundColorSpan(MUTED), st, sp.length(), 0);
          wVal.setText(sp);
          wSub.setText(weatherText(code));"""

new_weather_ui = """          wIc.kind = code == 0 ? Glyph.SUN : (code >= 51 ? Glyph.RAIN : Glyph.CLOUD);
          wIc.invalidateSelf();
          if (wVal != null) wVal.setText(t + "°");
          if (wRange != null) wRange.setText("↑" + max + "° ↓" + min + "°");
          if (wSub != null) wSub.setText(weatherText(code));
          if (wLoc != null && street != null && street.getText() != null) {
            String[] parts = street.getText().toString().split(" · ");
            String clean = parts[parts.length - 1].trim();
            if (!clean.isEmpty() && !clean.equalsIgnoreCase("GPS ARANIYOR") && !clean.equalsIgnoreCase("GPS KAPALI")) {
              wLoc.setText(clean);
            }
          }
          if (wAlert != null) {
            String alertTxt = buildWeatherAlertText(t, code);
            wAlert.setText(alertTxt);
            wAlert.setVisibility(alertTxt.isEmpty() ? View.GONE : View.VISIBLE);
          }"""

assert old_weather_ui in src, "maybeWeather bloğu bulunamadı"
src = src.replace(old_weather_ui, new_weather_ui, 1)

# 5. Yardımcı metotları ekle
helpers = """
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
    wLoc.setText("Bozüyük");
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

if "View buildQuickAppTile()" not in src:
    idx = src.rfind("}")
    src = src[:idx] + helpers + "\n}\n"

p.write_text(src, encoding="utf-8")
print("OK: Home.java güncellendi.")
