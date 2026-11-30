#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(".")

NAV_HELPER = """
  org.osmdroid.views.overlay.Polyline navRouteLine;
  GeoPoint navTargetPt;
  String navTargetLabel = "";

  void clearNavRoute() {
    navTargetPt = null;
    navTargetLabel = "";
    if (map != null && navRouteLine != null) {
      map.getOverlays().remove(navRouteLine);
      navRouteLine = null;
      map.invalidate();
    }
  }

  void openExternalNav(String queryText, GeoPoint pt) {
    String uriStr;
    if (pt != null) {
      uriStr = "google.navigation:q=" + pt.getLatitude() + "," + pt.getLongitude();
    } else {
      uriStr = "geo:0,0?q=" + android.net.Uri.encode(queryText);
    }
    Intent base = new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(uriStr));
    Intent chooser = Intent.createChooser(base, "Navigasyon Seç");
    start(chooser);
  }

  void fetchAndDrawOsrmRoute(final GeoPoint fromPt, final GeoPoint toPt, final String label) {
    new Thread(() -> {
      final java.util.List<GeoPoint> pts = new java.util.ArrayList<>();
      double distKm = 0;
      double durMin = 0;
      try {
        String urlStr = String.format(java.util.Locale.US,
            "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson",
            fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
        java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
        conn.setRequestProperty("User-Agent", USER_AGENT);
        conn.setConnectTimeout(7000);
        conn.setReadTimeout(7000);
        String body;
        try (InputStream in = conn.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) {
          body = sc.hasNext() ? sc.next() : "";
        }
        JSONObject rootJson = new JSONObject(body);
        org.json.JSONArray routes = rootJson.optJSONArray("routes");
        if (routes != null && routes.length() > 0) {
          JSONObject r0 = routes.getJSONObject(0);
          distKm = r0.optDouble("distance", 0.0) / 1000.0;
          durMin = r0.optDouble("duration", 0.0) / 60.0;
          JSONObject geom = r0.optJSONObject("geometry");
          org.json.JSONArray coords = geom != null ? geom.optJSONArray("coordinates") : null;
          if (coords != null) {
            for (int i = 0; i < coords.length(); i++) {
              org.json.JSONArray c = coords.getJSONArray(i);
              pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
            }
          }
        }
      } catch (Exception ignored) {}

      final double fDist = distKm;
      final double fDur = durMin;
      ui.post(() -> {
        if (map == null) return;
        if (pts.isEmpty()) {
          Toast.makeText(this, "Rota alınamadı, harici navigasyona aktarılıyor...", Toast.LENGTH_SHORT).show();
          openExternalNav(label, toPt);
          return;
        }
        if (navRouteLine != null) {
          map.getOverlays().remove(navRouteLine);
        }
        navRouteLine = new org.osmdroid.views.overlay.Polyline();
        navRouteLine.setPoints(pts);
        navRouteLine.getOutlinePaint().setColor(0xFF38BDF8);
        navRouteLine.getOutlinePaint().setStrokeWidth(dp(7f));
        map.getOverlays().add(navRouteLine);
        following = false;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(60));
        map.invalidate();
        Toast.makeText(this,
            String.format(java.util.Locale.getDefault(), "%s • %.1f km • %.0f dk", label, fDist, fDur),
            Toast.LENGTH_LONG).show();
      });
    }).start();
  }

  void openWhereToDialog() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(24), dp(12), dp(24), dp(4));

    final EditText input = new EditText(this);
    input.setSingleLine(true);
    input.setHint("Örn. Eskişehir Odunpazarı veya Bozüyük");
    input.setText(sp.getString("last_nav_query", ""));
    box.addView(input, new LinearLayout.LayoutParams(-1, -2));

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Nereye Gitmek İstiyorsun?")
        .setView(box)
        .setPositiveButton("Rota Çiz", (d, w) -> {
          final String q = input.getText().toString().trim();
          if (q.isEmpty()) return;
          sp.edit().putString("last_nav_query", q).apply();
          new Thread(() -> {
            GeoPoint dest = null;
            String foundName = q;
            try {
              String u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&accept-language="
                  + java.util.Locale.getDefault().toLanguageTag()
                  + "&q=" + java.net.URLEncoder.encode(q, "UTF-8");
              java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
              c.setRequestProperty("User-Agent", USER_AGENT);
              c.setConnectTimeout(7000);
              c.setReadTimeout(7000);
              String body;
              try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) {
                body = sc.hasNext() ? sc.next() : "[]";
              }
              org.json.JSONArray arr = new org.json.JSONArray(body);
              if (arr.length() > 0) {
                JSONObject o = arr.getJSONObject(0);
                dest = new GeoPoint(o.getDouble("lat"), o.getDouble("lon"));
                foundName = o.optString("display_name", q).split(",")[0];
              }
            } catch (Exception ignored) {}

            final GeoPoint fDest = dest;
            final String fName = foundName;
            ui.post(() -> {
              if (fDest == null) {
                Toast.makeText(this, "İnternet yok veya yer bulunamadı; dış navigasyon açılıyor.", Toast.LENGTH_SHORT).show();
                openExternalNav(q, null);
                return;
              }
              navTargetPt = fDest;
              navTargetLabel = fName;
              GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : map.getMapCenter().copy();
              fetchAndDrawOsrmRoute(startPt, fDest, fName);
            });
          }).start();
        })
        .setNeutralButton("Dış Navigasyon Seç", (d, w) -> {
          String q = input.getText().toString().trim();
          sp.edit().putString("last_nav_query", q).apply();
          openExternalNav(q, navTargetPt);
        })
        .setNegativeButton(navRouteLine != null ? "Rotayı Temizle" : getString(R.string.cancel), (d, w) -> {
          if (navRouteLine != null) clearNavRoute();
        })
        .create();
    dlg.setOnDismissListener(x -> immersive());
    dlg.show();
  }
"""


def patch_home(path: Path):
    src = path.read_text(encoding="utf-8", errors="ignore")
    if "openWhereToDialog()" in src:
        return

    src = re.sub(r"(void\s+showSpeed\s*\(\s*\)\s*\{)", NAV_HELPER + r"\n  \1", src, count=1)
    src = re.sub(
        r"go\.setOnClickListener\(v\s*->\s*\{[\s\S]*?\}\);",
        "go.setOnClickListener(v -> openWhereToDialog());",
        src,
        count=1,
    )
    path.write_text(src, encoding="utf-8")


def main():
    for hf in ROOT.rglob("Home.java"):
        if "build" not in hf.parts:
            patch_home(hf)


if __name__ == "__main__":
    main()
