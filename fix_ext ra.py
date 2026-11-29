
#!/usr/bin/env python3
# Kesh Car - Ekrem icin ek ozellikler
# Mevcut fix.py dosyasindan SONRA calistirilir.
# Orijinal fix.py ve arac PNG dosyalarina dokunmaz.

from pathlib import Path

ROOT = Path(".")
HOME_REL = Path(
    "kesh-car-launcher-1.1.0/app/src/main/java/"
    "io/github/kesh2k/keshcar/Home.java"
)

JAVA_FIELDS = r"""
  // Buyuk hava durumu karti
  TextView bigWeatherLocation, bigWeatherTemp, bigWeatherDesc, bigWeatherRange;
  Glyph bigWeatherIcon;

  // Kalici uygulama secimleri
  String selectedPackage(String key) {
    return getSharedPreferences("home", MODE_PRIVATE)
        .getString(key + "_pkg", "");
  }

  String selectedClass(String key) {
    return getSharedPreferences("home", MODE_PRIVATE)
        .getString(key + "_cls", "");
  }

  void openOrChooseApp(String key, String title, boolean launchAfterChoose) {
    String pkg = selectedPackage(key);
    String cls = selectedClass(key);

    if (pkg != null && !pkg.isEmpty() && cls != null && !cls.isEmpty()) {
      Intent saved = new Intent(Intent.ACTION_MAIN);
      saved.addCategory(Intent.CATEGORY_LAUNCHER);
      saved.setComponent(new ComponentName(pkg, cls));
      if (start(saved)) return;
    }

    chooseInstalledApp(key, title, launchAfterChoose, null);
  }

  void chooseInstalledApp(
      String key, String title, boolean launchAfterChoose, Runnable refresh) {

    Intent query = new Intent(Intent.ACTION_MAIN);
    query.addCategory(Intent.CATEGORY_LAUNCHER);

    List<ResolveInfo> apps =
        getPackageManager().queryIntentActivities(query, 0);

    Collections.sort(apps, (a, b) ->
        String.CASE_INSENSITIVE_ORDER.compare(
            String.valueOf(a.loadLabel(getPackageManager())),
            String.valueOf(b.loadLabel(getPackageManager()))));

    if (apps.isEmpty()) {
      Toast.makeText(this, "Yuklu uygulama bulunamadi",
          Toast.LENGTH_LONG).show();
      return;
    }

    String[] labels = new String[apps.size()];
    for (int i = 0; i < apps.size(); i++) {
      labels[i] = String.valueOf(
          apps.get(i).loadLabel(getPackageManager()));
    }

    new AlertDialog.Builder(
        this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(title)
        .setItems(labels, (dialog, which) -> {
          ResolveInfo ri = apps.get(which);
          String pkg = ri.activityInfo.packageName;
          String cls = ri.activityInfo.name;

          getSharedPreferences("home", MODE_PRIVATE).edit()
              .putString(key + "_pkg", pkg)
              .putString(key + "_cls", cls)
              .apply();

          if (refresh != null) refresh.run();

          if (launchAfterChoose) {
            Intent launch = new Intent(Intent.ACTION_MAIN);
            launch.addCategory(Intent.CATEGORY_LAUNCHER);
            launch.setComponent(new ComponentName(pkg, cls));
            start(launch);
          }
        })
        .setNegativeButton(R.string.cancel, null)
        .show();
  }

  void refreshQuickAppTile(
      ImageView icon, TextView title, TextView subtitle) {

    String pkg = selectedPackage("quick_app");
    String cls = selectedClass("quick_app");

    if (pkg == null || pkg.isEmpty() || cls == null || cls.isEmpty()) {
      icon.setImageDrawable(getPackageManager().getDefaultActivityIcon());
      title.setText("Uygulama sec");
      subtitle.setText("Dokun ve sec");
      return;
    }

    try {
      ComponentName cn = new ComponentName(pkg, cls);
      icon.setImageDrawable(getPackageManager().getActivityIcon(cn));
      title.setText(getPackageManager()
          .getActivityInfo(cn, 0).loadLabel(getPackageManager()));
      subtitle.setText("Ac");
    } catch (Exception e) {
      icon.setImageDrawable(getPackageManager().getDefaultActivityIcon());
      title.setText("Uygulama sec");
      subtitle.setText("Yeniden sec");
    }
  }

  View buildQuickAppTile() {
    LinearLayout tile = new LinearLayout(this);
    tile.setOrientation(LinearLayout.VERTICAL);
    tile.setGravity(Gravity.CENTER);
    tile.setPadding(dp(6), 0, dp(6), 0);

    ImageView icon = new ImageView(this);
    icon.setBackground(circleBg(0xFF0EA5E9));
    icon.setPadding(dp(14), dp(14), dp(14), dp(14));
    icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
    icon.setElevation(dp(6));

    tile.addView(icon,
        new LinearLayout.LayoutParams(dp(68), dp(68)));

    TextView title = text(15, TXT, "sans-serif-medium");
    title.setGravity(Gravity.CENTER);
    title.setSingleLine(true);
    title.setEllipsize(TextUtils.TruncateAt.END);
    title.setPadding(0, dp(10), 0, 0);

    tile.addView(title,
        new LinearLayout.LayoutParams(-1, -2));

    TextView subtitle = text(12, MUTED, "sans-serif");
    subtitle.setGravity(Gravity.CENTER);

    tile.addView(subtitle,
        new LinearLayout.LayoutParams(-1, -2));

    Runnable refresh = () ->
        refreshQuickAppTile(icon, title, subtitle);

    refresh.run();

    tile.setOnClickListener(v -> {
      String pkg = selectedPackage("quick_app");

      if (pkg == null || pkg.isEmpty()) {
        chooseInstalledApp(
            "quick_app", "Kisayol uygulamasi sec", false, refresh);
      } else {
        openOrChooseApp(
            "quick_app", "Kisayol uygulamasi sec", false);
      }
    });

    tile.setOnLongClickListener(v -> {
      chooseInstalledApp(
          "quick_app", "Kisayol uygulamasini degistir", false, refresh);
      return true;
    });

    press(tile);
    return tile;
  }

  void openChosenMapApp() {
    openOrChooseApp("map_app", "Harita uygulamasi sec", true);
  }

  void updateBigWeatherLocation() {
    if (bigWeatherLocation == null) return;

    String place = street == null
        ? "" : street.getText().toString().trim();

    if (place.isEmpty()
        || place.contains("GPS")
        || place.contains("Konum")
        || place.contains("aran")
        || place.contains("Searching")) {

      place = lastLoc == null
          ? "Konum bekleniyor" : "Konum bulundu";
    }

    bigWeatherLocation.setText(place);
  }

  View buildWeatherWidget() {
    LinearLayout card = glassBg(dp(24));
    card.setOrientation(LinearLayout.HORIZONTAL);
    card.setGravity(Gravity.CENTER_VERTICAL);
    card.setPadding(dp(16), dp(8), dp(18), dp(8));

    bigWeatherIcon = new Glyph(Glyph.CLOUD);

    ImageView icon = new ImageView(this);
    icon.setBackground(circleBg(0xFFF59E0B));
    icon.setImageDrawable(bigWeatherIcon);
    icon.setPadding(dp(11), dp(11), dp(11), dp(11));
    icon.setElevation(dp(4));

    card.addView(icon,
        new LinearLayout.LayoutParams(dp(50), dp(50)));

    LinearLayout middle = new LinearLayout(this);
    middle.setOrientation(LinearLayout.VERTICAL);
    middle.setPadding(dp(14), 0, dp(8), 0);

    bigWeatherLocation = text(15, TXT, "sans-serif-medium");
    bigWeatherLocation.setSingleLine(true);
    bigWeatherLocation.setEllipsize(TextUtils.TruncateAt.END);
    middle.addView(bigWeatherLocation);

    bigWeatherDesc = text(12, MUTED, "sans-serif");
    bigWeatherDesc.setText("Konum bekleniyor");
    bigWeatherDesc.setSingleLine(true);
    bigWeatherDesc.setEllipsize(TextUtils.TruncateAt.END);
    middle.addView(bigWeatherDesc);

    bigWeatherRange = text(11, MUTED, "sans-serif-medium");
    middle.addView(bigWeatherRange);

    card.addView(middle,
        new LinearLayout.LayoutParams(0, -2, 1));

    bigWeatherTemp = text(24, TXT, "sans-serif-black");
    bigWeatherTemp.setText("--°");
    bigWeatherTemp.setIncludeFontPadding(false);

    card.addView(bigWeatherTemp,
        new LinearLayout.LayoutParams(-2, -2));

    updateBigWeatherLocation();

    card.setOnClickListener(v -> {
      lastWeatherAt = 0;
      if (lastLoc == null) startGps();
      maybeWeather();
    });

    press(card);
    return card;
  }
"""


def one_replace(src, old, new, label):
    count = src.count(old)

    if count != 1:
        raise RuntimeError(
            f"{label}: 1 eslesme bekleniyordu, bulunan: {count}"
        )

    return src.replace(old, new, 1)


def patch_home(home):
    src = home.read_text(encoding="utf-8", errors="ignore")
    original = src

    # 1 - Alanlar ve secim yardimcilari
    if "TextView bigWeatherLocation" not in src:
        src = one_replace(
            src,
            "  Bitmap lastArt;\n",
            "  Bitmap lastArt;\n" + JAVA_FIELDS + "\n",
            "Home alanlari"
        )

    # 2 - Buyuk hava durumu karti
    if "right.addView(buildWeatherWidget()" not in src:
        src = one_replace(
            src,
            "    buildStatus();\n"
            "    LinearLayout.LayoutParams mlp = "
            "new LinearLayout.LayoutParams(-1, 0, 1);\n",

            "    buildStatus();\n"
            "    LinearLayout.LayoutParams weatherLp = "
            "new LinearLayout.LayoutParams(-1, dp(96));\n"
            "    weatherLp.topMargin = dp(12);\n"
            "    right.addView(buildWeatherWidget(), weatherLp);\n"
            "    LinearLayout.LayoutParams mlp = "
            "new LinearLayout.LayoutParams(-1, 0, 1);\n",

            "buyuk hava karti"
        )

    # 3 - Kucuk hava durumu kutusu yerine uygulama kisayolu
    old_tile = (
        '    View t = statusTile(circleBg(0xFFF59E0B), wIc, "--°", 2);\n'
        '    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });\n'
        '    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });\n'
        '    t.setOnClickListener(v -> { lastWeatherAt = 0; maybeWeather(); });\n'
        '    wSub.setText(R.string.weather_searching);\n'
    )

    new_tile = (
        '    View t = statusTile(circleBg(0xFFF59E0B), wIc, "--°", 2);\n'
        '    quick.removeView(t);\n'
        '    quick.addView(buildQuickAppTile(), new LinearLayout.LayoutParams(0, -1, 1));\n'
        '    w.setOnClickListener(v -> { if (!start(new Intent("android.settings.panel.action.WIFI"))) start(new Intent(android.provider.Settings.ACTION_WIFI_SETTINGS)); });\n'
        '    b.setOnClickListener(v -> { if (!open("com.jancar.bluetooth", "com.jancar.bluetooth.activity.MainActivity")) start(new Intent(android.provider.Settings.ACTION_BLUETOOTH_SETTINGS)); });\n'
        '    wSub.setText(R.string.weather_searching);\n'
    )

    if "quick.addView(buildQuickAppTile()" not in src:
        src = one_replace(
            src, old_tile, new_tile, "kucuk hava kutusu"
        )

    # 4 - Nereye? dugmesi
    old_map = (
        '    go.setOnClickListener(v -> { if (!open("com.waze", null)) '
        'open("com.google.android.apps.maps", null); });'
    )

    new_map = (
        '    go.setOnClickListener(v -> openChosenMapApp());'
    )

    if new_map not in src:
        src = one_replace(
            src, old_map, new_map, "Nereye dugmesi"
        )

    # 5 - Hava durumu verilerini buyuk karta aktar
    weather_anchor = "          wIc.invalidateSelf();\n"

    weather_update = (
        "          wIc.invalidateSelf();\n"
        "          if (bigWeatherIcon != null) {\n"
        "            bigWeatherIcon.kind = code == 0 ? Glyph.SUN : "
        "(code >= 51 ? Glyph.RAIN : Glyph.CLOUD);\n"
        "            bigWeatherIcon.invalidateSelf();\n"
        "          }\n"
        "          updateBigWeatherLocation();\n"
        "          if (bigWeatherTemp != null) "
        "bigWeatherTemp.setText(t + \"°\");\n"
        "          if (bigWeatherDesc != null) "
        "bigWeatherDesc.setText(weatherText(code));\n"
        "          if (bigWeatherRange != null) "
        "bigWeatherRange.setText(\"En yuksek \" + max + "
        "\"°  ·  En dusuk \" + min + \"°\");\n"
    )

    if "bigWeatherTemp.setText(t" not in src:
        src = one_replace(
            src, weather_anchor, weather_update,
            "hava durumu verisi"
        )

    # 6 - Hata olursa kartta sonsuz yuklenme yazisi kalmasin
    old_catch = (
        "      } catch (Exception e) {\n"
        "        lastWeatherAt = SystemClock.elapsedRealtime() "
        "- 25 * 60_000L;\n"
        "      }\n"
    )

    new_catch = (
        "      } catch (Exception e) {\n"
        "        lastWeatherAt = SystemClock.elapsedRealtime() "
        "- 25 * 60_000L;\n"
        "        ui.post(() -> {\n"
        "          updateBigWeatherLocation();\n"
        "          if (bigWeatherDesc != null) "
        "bigWeatherDesc.setText(\"Hava durumu alinamadi\");\n"
        "          if (bigWeatherRange != null) "
        "bigWeatherRange.setText(\"Internet baglantisini kontrol edin\");\n"
        "        });\n"
        "      }\n"
    )

    if "Hava durumu alinamadi" not in src:
        src = one_replace(
            src, old_catch, new_catch, "hava durumu hata mesaji"
        )

    if src != original:
        home.write_text(src, encoding="utf-8")

    print("[ek_yama] Home.java duzenlendi:", home)


def main():
    home = HOME_REL if HOME_REL.is_file() else None

    if home is None:
        candidates = [
            p for p in ROOT.rglob("Home.java")
            if "build" not in p.parts and ".git" not in p.parts
        ]

        if len(candidates) != 1:
            raise SystemExit(
                f"[ek_yama] Tek Home.java bulunamadi: {len(candidates)}"
            )

        home = candidates[0]

    try:
        patch_home(home)
    except Exception as exc:
        raise SystemExit(
            "[ek_yama] Yama uygulanmadi; kaynak korunuyor: " + str(exc)
        )

    print("[ek_yama] Tamamlandi. Arac resimleri korunmustur.")


if __name__ == "__main__":
    main()
