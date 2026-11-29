#!/usr/bin/env python3
# Ekrem icin ek yamalar:
# 1) Kucuk hava durumu kutusunu uygulama kisayoluna cevirir.
# 2) Haritadaki "Nereye?" dugmesine secilebilir harita uygulamasi baglar.
# 3) Buyuk hava durumu kartina mevcut Open-Meteo sonucunu aktarir.
#
# Bu dosya, kullanicinin buyuk hava durumu kartini ekleyen fix.py dosyasindan
# SONRA calistirilmalidir. Arac resimlerine dokunmaz.

import re
from pathlib import Path

ROOT = Path(".")
JAVA_PATH = Path("kesh-car-launcher-1.1.0/app/src/main/java/io/github/kesh2k/keshcar/Home.java")
MANIFEST_PATH = Path("kesh-car-launcher-1.1.0/app/src/main/AndroidManifest.xml")

JAVA_METHODS = r'''
  // ---- Kalici uygulama secimleri ----
  String selectedAppPackage(String key) {
    return getSharedPreferences("home", MODE_PRIVATE).getString(key + "_pkg", "");
  }

  String selectedAppClass(String key) {
    return getSharedPreferences("home", MODE_PRIVATE).getString(key + "_cls", "");
  }

  Intent selectedAppIntent(String key) {
    String pkg = selectedAppPackage(key);
    String cls = selectedAppClass(key);
    if (pkg == null || pkg.isEmpty() || cls == null || cls.isEmpty()) return null;
    try {
      Intent i = new Intent(Intent.ACTION_MAIN);
      i.addCategory(Intent.CATEGORY_LAUNCHER);
      i.setComponent(new ComponentName(pkg, cls));
      return i;
    } catch (Exception e) { return null; }
  }

  void launchOrChooseApp(String key, String title, Runnable afterChoose) {
    Intent saved = selectedAppIntent(key);
    if (saved != null) {
      try { startActivity(saved); return; } catch (Exception ignored) {}
    }
    chooseInstalledApp(key, title, afterChoose);
  }

  void chooseInstalledApp(String key, String title, Runnable afterChoose) {
    Intent query = new Intent(Intent.ACTION_MAIN);
    query.addCategory(Intent.CATEGORY_LAUNCHER);
    List<ResolveInfo> apps = getPackageManager().queryIntentActivities(query, 0);
    Collections.sort(apps, (a, b) ->
        String.CASE_INSENSITIVE_ORDER.compare(
            String.valueOf(a.loadLabel(getPackageManager())),
            String.valueOf(b.loadLabel(getPackageManager()))));
    if (apps.isEmpty()) {
      Toast.makeText(this, "Yuklu uygulama bulunamadi", Toast.LENGTH_LONG).show();
      return;
    }
    String[] names = new String[apps.size()];
    for (int i = 0; i < apps.size(); i++)
      names[i] = String.valueOf(apps.get(i).loadLabel(getPackageManager()));

    new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(title)
        .setItems(names, (dialog, which) -> {
          ResolveInfo ri = apps.get(which);
          String pkg = ri.activityInfo.packageName;
          String cls = ri.activityInfo.name;
          getSharedPreferences("home", MODE_PRIVATE).edit()
              .putString(key + "_pkg", pkg)
              .putString(key + "_cls", cls)
              .apply();
          if (afterChoose != null) afterChoose.run();
          Intent launch = new Intent(Intent.ACTION_MAIN);
          launch.addCategory(Intent.CATEGORY_LAUNCHER);
          launch.setComponent(new ComponentName(pkg, cls));
          try { startActivity(launch); }
          catch (Exception e) {
            Toast.makeText(this, "Uygulama acilamadi", Toast.LENGTH_LONG).show();
          }
        })
        .setNegativeButton(R.string.cancel, null)
        .show();
  }

  View buildChosenAppTile() {
    LinearLayout tile = new LinearLayout(this);
    tile.setOrientation(LinearLayout.VERTICAL);
    tile.setGravity(Gravity.CENTER);
    tile.setPadding(dp(6), 0, dp(6), 0);

    ImageView appIcon = new ImageView(this);
    appIcon.setBackground(circleBg(0xFF0EA5E9));
    appIcon.setPadding(dp(15), dp(15), dp(15), dp(15));
    appIcon.setScaleType(ImageView.ScaleType.FIT_CENTER);
    appIcon.setElevation(dp(6));
    tile.addView(appIcon, new LinearLayout.LayoutParams(dp(68), dp(68)));

    TextView appName = text(16, TXT, "sans-serif-medium");
    appName.setGravity(Gravity.CENTER);
    appName.setSingleLine(true);
    appName.setEllipsize(TextUtils.TruncateAt.END);
    appName.setPadding(0, dp(10), 0, 0);
    tile.addView(appName, new LinearLayout.LayoutParams(-1, -2));

    TextView hint = text(13, MUTED, "sans-serif");
    hint.setGravity(Gravity.CENTER);
    tile.addView(hint, new LinearLayout.LayoutParams(-1, -2));

    Runnable refresh = () -> {
      String pkg = selectedAppPackage("quick_app");
      String cls = selectedAppClass("quick_app");
      if (pkg == null || pkg.isEmpty()) {
        appName.setText("Uygulama sec");
        hint.setText("Dokun ve sec");
        appIcon.setImageDrawable(getPackageManager().getDefaultActivityIcon());
      } else {
        try {
          ComponentName cn = new ComponentName(pkg, cls);
          appIcon.setImageDrawable(getPackageManager().getActivityIcon(cn));
          appName.setText(getPackageManager().getActivityInfo(cn, 0).loadLabel(getPackageManager()));
          hint.setText("Ac");
        } catch (Exception e) {
          appName.setText("Uygulama sec");
          hint.setText("Yeniden sec");
          appIcon.setImageDrawable(getPackageManager().getDefaultActivityIcon());
        }
      }
    };
    refresh.run();
    tile.setOnClickListener(v -> launchOrChooseApp("quick_app", "Kisayol uygulamasi sec", refresh));
    tile.setOnLongClickListener(v -> {
      chooseInstalledApp("quick_app", "Kisayol uygulamasini degistir", refresh);
      return true;
    });
    press(tile);
    return tile;
  }

  void openChosenMapApp() {
    launchOrChooseApp("map_app", "Harita uygulamasi sec", null);
  }
'''

def find_home():
    if JAVA_PATH.is_file():
        return JAVA_PATH
    matches = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts and ".git" not in p.parts]
    if not matches:
        raise SystemExit("[ek_yama] Home.java bulunamadi. Once fix.py calismali.")
    return matches[0]

def add_manifest_queries():
    manifests = [MANIFEST_PATH] if MANIFEST_PATH.is_file() else list(ROOT.rglob("AndroidManifest.xml"))
    for mf in manifests:
        if "build" in mf.parts:
            continue
        txt = mf.read_text(encoding="utf-8", errors="ignore")
        if "<queries" in txt and "android.intent.category.LAUNCHER" in txt:
            return
        block = '''
    <queries>
        <intent>
            <action android:name="android.intent.action.MAIN" />
            <category android:name="android.intent.category.LAUNCHER" />
        </intent>
    </queries>
'''
        txt = re.sub(r"(<manifest\b[^>]*>)", lambda m: m.group(1) + block, txt, count=1)
        mf.write_text(txt, encoding="utf-8")
        return

def patch_java(path):
    src = path.read_text(encoding="utf-8", errors="ignore")
    original = src

    if "void openChosenMapApp()" not in src:
        pos = src.rfind("}")
        if pos < 0:
            raise SystemExit("[ek_yama] Home.java sinif sonu bulunamadi.")
        src = src[:pos] + JAVA_METHODS + "\n" + src[pos:]

    src, n_tile = re.subn(
        r"View\s+t\s*=\s*statusTile\(circleBg\(0xFFF59E0B\),\s*wIc,\s*\"--°\",\s*2\);",
        "View t = buildChosenAppTile();",
        src, count=1
    )
    src = re.sub(
        r"\s*t\.setOnClickListener\(v\s*->\s*\{\s*lastWeatherAt\s*=\s*0;\s*maybeWeather\(\);\s*\}\);",
        "", src, count=1
    )

    src = src.replace('wSub.setText(R.string.weather_searching);', 'if (wSub != null) wSub.setText(R.string.weather_searching);')

    src, n_map = re.subn(
        r"go\.setOnClickListener\(v\s*->\s*\{\s*if\s*\(!open\(\"com\.waze\",\s*null\)\)\s*open\(\"com\.google\.android\.apps\.maps\",\s*null\);\s*\}\);",
        "go.setOnClickListener(v -> openChosenMapApp());",
        src, count=1
    )

    # Hava durumu sonucunu buyuk karta da yaz.
    anchor = "wSub.setText(weatherText(code));"
    if anchor in src and "wRange.setText" not in src and "TextView wLoc" in src and "buildWeatherAlertText" in src:
        update = r'''
          if (wLoc != null) {
            String locName = street != null ? street.getText().toString() : "";
            if (locName == null || locName.trim().isEmpty() ||
                locName.contains("GPS") || locName.contains("Konum")) locName = "Konum bulundu";
            wLoc.setText(locName);
          }
          if (wRange != null) wRange.setText("↑" + max + "°  ↓" + min + "°");
          if (wAlert != null) {
            String alertTxt = buildWeatherAlertText(t, code);
            wAlert.setText(alertTxt);
            wAlert.setVisibility(alertTxt.isEmpty() ? View.GONE : View.VISIBLE);
            wAlert.setTextColor(t <= 0 ? 0xFF38BDF8 : (t <= 7 ? 0xFFFBBF24 : 0xFF93C5FD));
          }
'''
        src = src.replace(anchor, anchor + "\n" + update, 1)

    if src != original:
        path.write_text(src, encoding="utf-8")

    print("[ek_yama] Home.java:", path)
    print("[ek_yama] Kucuk kutu:", "OK" if n_tile else "SATIR BULUNAMADI")
    print("[ek_yama] Nereye?:", "OK" if n_map else "SATIR BULUNAMADI")
    if n_tile == 0 or n_map == 0:
        raise SystemExit("[ek_yama] Beklenen kaynak satiri bulunamadi; APK olusturmadan once logu kontrol et.")

def main():
    home = find_home()
    patch_java(home)
    add_manifest_queries()
    print("[ek_yama] Bitti. Arac PNG dosyalarina dokunulmadi.")

if __name__ == "__main__":
    main()
