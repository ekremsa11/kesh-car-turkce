def inject_hybrid_nav(src: str) -> str:
    if "void openWhereToDialog()" not in src:
        nav_block = """
  static class NavStep {
    final GeoPoint loc;
    final String instruction;
    final double distM;
    boolean announcedNear = false;
    NavStep(GeoPoint loc, String instruction, double distM) {
      this.loc = loc;
      this.instruction = instruction;
      this.distM = distM;
    }
  }

  static class PlaceCandidate {
    final String title;
    final String subtitle;
    final GeoPoint pt;
    final double score;
    PlaceCandidate(String title, String subtitle, GeoPoint pt, double score) {
      this.title = title;
      this.subtitle = subtitle;
      this.pt = pt;
      this.score = score;
    }
  }

  static final int APPWIDGET_HOST_ID = 77421;
  static final int REQ_PICK_APPWIDGET = 9402;
  static final int REQ_BIND_APPWIDGET = 9403;

  android.appwidget.AppWidgetManager appWidgetMgr;
  android.appwidget.AppWidgetHost appWidgetHost;
  android.appwidget.AppWidgetHostView hostedWidgetView;
  FrameLayout widgetHostContainer;
  LinearLayout widgetFallbackBox;
  int pendingBindWidgetId = -1;
  android.appwidget.AppWidgetProviderInfo pendingBindProvider;

  org.osmdroid.views.overlay.Polyline navRouteLine;
  GeoPoint navTargetPt;
  String navTargetLabel = "";
  final java.util.List<NavStep> navSteps = new java.util.ArrayList<>();
  int navStepIdx = 0;
  long lastNavVoiceMs = 0L;
  String lastNavSpoken = "";
  android.speech.tts.TextToSpeech navTts;
  boolean navTtsReady = false;
  TextView navBannerTv;
  EditText activeNavInput;

  void ensureAppWidgetHost() {
    if (appWidgetMgr == null) {
      appWidgetMgr = android.appwidget.AppWidgetManager.getInstance(getApplicationContext());
    }
    if (appWidgetHost == null) {
      appWidgetHost = new android.appwidget.AppWidgetHost(getApplicationContext(), APPWIDGET_HOST_ID);
    }
  }

  void startAppWidgetHostListening() {
    ensureAppWidgetHost();
    try {
      appWidgetHost.startListening();
    } catch (Exception ignored) {}
    mountSavedAppWidgetIfAny();
  }

  void stopAppWidgetHostListening() {
    if (appWidgetHost != null) {
      try {
        appWidgetHost.stopListening();
      } catch (Exception ignored) {}
    }
  }

  void mountSavedAppWidgetIfAny() {
    if (widgetHostContainer == null) return;
    ensureAppWidgetHost();
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    int widgetId = sp.getInt("page2_widget_id", -1);
    if (widgetId == -1 || appWidgetMgr == null) {
      if (hostedWidgetView != null) {
        widgetHostContainer.removeView(hostedWidgetView);
        hostedWidgetView = null;
      }
      if (widgetFallbackBox != null) widgetFallbackBox.setVisibility(View.VISIBLE);
      return;
    }
    android.appwidget.AppWidgetProviderInfo info = appWidgetMgr.getAppWidgetInfo(widgetId);
    if (info == null) {
      if (widgetFallbackBox != null) widgetFallbackBox.setVisibility(View.VISIBLE);
      return;
    }
    if (hostedWidgetView == null || hostedWidgetView.getAppWidgetId() != widgetId) {
      widgetHostContainer.removeAllViews();
      if (widgetFallbackBox != null) {
        widgetHostContainer.addView(widgetFallbackBox, new FrameLayout.LayoutParams(-1, -1));
      }
      hostedWidgetView = appWidgetHost.createView(getApplicationContext(), widgetId, info);
      hostedWidgetView.setAppWidget(widgetId, info);
      int w = widgetHostContainer.getWidth() > 0 ? widgetHostContainer.getWidth() : dp(220);
      int h = widgetHostContainer.getHeight() > 0 ? widgetHostContainer.getHeight() : dp(150);
      hostedWidgetView.updateAppWidgetSize(null,
          Math.max(120, pxToDp(w)), Math.max(90, pxToDp(h)),
          Math.max(120, pxToDp(w)), Math.max(90, pxToDp(h)));
      widgetHostContainer.addView(hostedWidgetView, new FrameLayout.LayoutParams(-1, -1));
    }
    if (widgetFallbackBox != null) {
      widgetFallbackBox.setVisibility(View.GONE);
    }
  }

  int pxToDp(int px) {
    float d = getResources().getDisplayMetrics().density;
    return d > 0 ? Math.round(px / d) : px;
  }

  void openPage2WidgetPicker() {
    if (isSwipeClickBlocked()) return;
    ensureAppWidgetHost();
    if (appWidgetMgr == null || appWidgetHost == null) {
      openMusicAppPicker();
      return;
    }
    final java.util.List<android.appwidget.AppWidgetProviderInfo> providers = new java.util.ArrayList<>();
    try {
      java.util.List<android.appwidget.AppWidgetProviderInfo> all = appWidgetMgr.getInstalledProviders();
      if (all != null) {
        for (android.appwidget.AppWidgetProviderInfo p : all) {
          if (p != null && p.provider != null && !p.provider.getPackageName().equals(getPackageName())) {
            providers.add(p);
          }
        }
      }
    } catch (Exception ignored) {}

    if (providers.isEmpty()) {
      openMusicAppPicker();
      return;
    }

    PackageManager pm = getPackageManager();
    Collections.sort(providers, (a, b) -> {
      String la = String.valueOf(a.loadLabel(pm));
      String lb = String.valueOf(b.loadLabel(pm));
      return la.compareToIgnoreCase(lb);
    });

    String[] labels = new String[providers.size()];
    for (int i = 0; i < providers.size(); i++) {
      android.appwidget.AppWidgetProviderInfo p = providers.get(i);
      String appLbl = "";
      try {
        appLbl = String.valueOf(pm.getApplicationLabel(pm.getApplicationInfo(p.provider.getPackageName(), 0)));
      } catch (Exception ignored) {}
      String wLbl = String.valueOf(p.loadLabel(pm));
      labels[i] = appLbl.isEmpty() ? wLbl : (appLbl + " • " + wLbl);
    }

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Sayfa 2 Widget Seç")
        .setItems(labels, (d, which) -> bindAndSaveWidgetProvider(providers.get(which)))
        .setNeutralButton("Widget Kaldır", (d, which) -> {
          getSharedPreferences("home", MODE_PRIVATE).edit().remove("page2_widget_id").apply();
          mountSavedAppWidgetIfAny();
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    dlg.setOnDismissListener(x -> {
      immersive();
      tabletLayoutInitialized = false;
      applyTabletLayoutPolish();
    });
    dlg.show();
  }

  void bindAndSaveWidgetProvider(android.appwidget.AppWidgetProviderInfo info) {
    if (info == null || info.provider == null) return;
    ensureAppWidgetHost();
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    int oldId = sp.getInt("page2_widget_id", -1);
    if (oldId != -1) {
      try { appWidgetHost.deleteAppWidgetId(oldId); } catch (Exception ignored) {}
    }
    int newId = appWidgetHost.allocateAppWidgetId();
    boolean bound = false;
    try {
      bound = appWidgetMgr.bindAppWidgetIdIfAllowed(newId, info.provider);
    } catch (Exception ignored) {}
    if (bound) {
      sp.edit().putInt("page2_widget_id", newId).apply();
      mountSavedAppWidgetIfAny();
      Toast.makeText(this, "Widget eklendi", Toast.LENGTH_SHORT).show();
    } else {
      pendingBindWidgetId = newId;
      pendingBindProvider = info;
      try {
        Intent bindIntent = new Intent(android.appwidget.AppWidgetManager.ACTION_APPWIDGET_BIND);
        bindIntent.putExtra(android.appwidget.AppWidgetManager.EXTRA_APPWIDGET_ID, newId);
        bindIntent.putExtra(android.appwidget.AppWidgetManager.EXTRA_APPWIDGET_PROVIDER, info.provider);
        startActivityForResult(bindIntent, REQ_BIND_APPWIDGET);
      } catch (Exception e) {
        try { appWidgetHost.deleteAppWidgetId(newId); } catch (Exception ignored) {}
        Toast.makeText(this, "Widget izni açılamadı", Toast.LENGTH_SHORT).show();
      }
    }
  }
"""
        # Also replace radioPagePanelView setup inside ensureRadioPageView
        src = src.replace(
            """  void ensureRadioPageView() {
    if (radioPagePanelView != null) return;
    LinearLayout panel = new LinearLayout(this);
    panel.setOrientation(LinearLayout.VERTICAL);
    panel.setGravity(Gravity.CENTER);
    panel.setPadding(dp(18), dp(34), dp(18), dp(18));
    panel.setVisibility(View.GONE);""",
            """  void ensureRadioPageView() {
    if (radioPagePanelView != null) return;
    LinearLayout panel = new LinearLayout(this);
    panel.setOrientation(LinearLayout.VERTICAL);
    panel.setGravity(Gravity.CENTER);
    panel.setPadding(dp(10), dp(28), dp(10), dp(10));
    panel.setVisibility(View.GONE);

    widgetHostContainer = new FrameLayout(this);

    LinearLayout fb = new LinearLayout(this);
    fb.setOrientation(LinearLayout.VERTICAL);
    fb.setGravity(Gravity.CENTER);
    fb.setPadding(dp(14), dp(10), dp(14), dp(10));
    widgetFallbackBox = fb;

    TextView fbTitle = new TextView(this);
    fbTitle.setText("SAYFA 2 • WIDGET");
    fbTitle.setTextColor(0xFFFBBF24);
    fbTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 11f);
    fbTitle.setTypeface(fbTitle.getTypeface(), android.graphics.Typeface.BOLD);
    fbTitle.setGravity(Gravity.CENTER);
    fb.addView(fbTitle, new LinearLayout.LayoutParams(-2, -2));

    TextView fbPick = new TextView(this);
    fbPick.setText("+ Widget Seç");
    fbPick.setTextColor(0xFFFFFFFF);
    fbPick.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 13f);
    fbPick.setTypeface(fbPick.getTypeface(), android.graphics.Typeface.BOLD);
    fbPick.setGravity(Gravity.CENTER);
    fbPick.setPadding(dp(16), dp(9), dp(16), dp(9));
    GradientDrawable fbg = new GradientDrawable();
    fbg.setColor(0xCC0369A1);
    fbg.setCornerRadius(dp(12));
    fbPick.setBackground(fbg);
    press(fbPick);
    fbPick.setOnClickListener(v -> { if (!isSwipeClickBlocked()) openPage2WidgetPicker(); });
    LinearLayout.LayoutParams fblp = new LinearLayout.LayoutParams(-2, -2);
    fblp.topMargin = dp(10);
    fb.addView(fbPick, fblp);

    widgetHostContainer.addView(fb, new FrameLayout.LayoutParams(-1, -1));
    panel.addView(widgetHostContainer, new LinearLayout.LayoutParams(-1, 0, 1f));

    TextView changeWidgetBtn = new TextView(this);
    changeWidgetBtn.setText("Widget Değiştir");
    changeWidgetBtn.setTextColor(0xFFE2E8F0);
    changeWidgetBtn.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 10.5f);
    changeWidgetBtn.setGravity(Gravity.CENTER);
    changeWidgetBtn.setPadding(dp(10), dp(4), dp(10), dp(4));
    changeWidgetBtn.setOnClickListener(v -> { if (!isSwipeClickBlocked()) openPage2WidgetPicker(); });
    LinearLayout.LayoutParams cwl = new LinearLayout.LayoutParams(-2, -2);
    cwl.topMargin = dp(4);
    panel.addView(changeWidgetBtn, cwl);

    mountSavedAppWidgetIfAny();
    radioPagePanelView = panel;
    if (false) {"""
        )
        src = src.replace(
            "    radioPagePanelView = panel;\n  }",
            "    }\n  }",
            1,
        )
        src = src.replace(
            "  void setRadioMode(boolean isRadio, boolean showToast) {\n    mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1400L;\n    animatePageTransition(isRadio);",
            "  void setRadioMode(boolean isRadio, boolean showToast) {\n    mediaSwipeSuppressClicksUntilMs = SystemClock.uptimeMillis() + 1400L;\n    if (isRadio) mountSavedAppWidgetIfAny();\n    animatePageTransition(isRadio);",
            1,
        )
        # Keep existing nav_block methods after this replacement
        extra_nav = """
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
  String resolveCurrentStreetOrDefault() {
    for (String fname : new String[]{"curStreet", "currentStreet", "lastStreet", "streetName"}) {
      try {
        java.lang.reflect.Field f = Home.class.getDeclaredField(fname);
        f.setAccessible(true);
        Object val = f.get(this);
        if (val != null && !val.toString().trim().isEmpty()) return val.toString().trim();
      } catch (Exception ignored) {}
    }
    return "Evim";
  }
  void saveHomeLocation(GeoPoint pt, String label) {
    if (pt == null) return;
    String clean = (label == null || label.trim().isEmpty()) ? "Evim" : label.trim();
    getSharedPreferences("home", MODE_PRIVATE).edit()
        .putBoolean("home_saved", true).putString("home_lat", String.valueOf(pt.getLatitude()))
        .putString("home_lon", String.valueOf(pt.getLongitude())).putString("home_label", clean).apply();
    Toast.makeText(this, "Evim kaydedildi: " + clean, Toast.LENGTH_SHORT).show();
  }
  void saveCurrentLocationAsHome() {
    GeoPoint pt = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (pt == null) { Toast.makeText(this, "Konum henüz alınamadı", Toast.LENGTH_SHORT).show(); return; }
    saveHomeLocation(pt, resolveCurrentStreetOrDefault());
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
    if (msg == null || msg.trim().isEmpty()) return;
    long now = SystemClock.uptimeMillis();
    if (!force && msg.equals(lastNavSpoken) && (now - lastNavVoiceMs) < 12000L) return;
    if (!force && (now - lastNavVoiceMs) < 3200L) return;
    lastNavSpoken = msg; lastNavVoiceMs = now;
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
    if ("depart".equals(t)) return "Yola çıkın" + r;
    if ("roundabout".equals(t) || "rotary".equals(t)) return "Kavşağa girin" + r;
    if (m.contains("sharp left")) return "Keskin sola dönün" + r;
    if (m.contains("slight left")) return "Hafif sola dönün" + r;
    if (m.contains("left")) return "Sola dönün" + r;
    if (m.contains("sharp right")) return "Keskin sağa dönün" + r;
    if (m.contains("slight right")) return "Hafif sağa dönün" + r;
    if (m.contains("right")) return "Sağa dönün" + r;
    if (m.contains("uturn")) return "U dönüşü yapın" + r;
    return "Düz devam edin" + r;
  }
  void ensureNavBanner() {
    if (navBannerTv != null || map == null || !(map.getParent() instanceof FrameLayout)) return;
    FrameLayout parent = (FrameLayout) map.getParent();
    navBannerTv = new TextView(this);
    navBannerTv.setTextColor(0xFFFFFFFF); navBannerTv.setTextSize(15);
    navBannerTv.setTypeface(navBannerTv.getTypeface(), android.graphics.Typeface.BOLD);
    navBannerTv.setPadding(dp(18), dp(12), dp(18), dp(12)); navBannerTv.setVisibility(View.GONE);
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xE60F172A); bg.setCornerRadius(dp(16)); bg.setStroke(dp(1), 0xFF38BDF8);
    navBannerTv.setBackground(bg); navBannerTv.setElevation(dp(8));
    FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-2, -2);
    lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL; lp.topMargin = dp(12);
    parent.addView(navBannerTv, lp);
    navBannerTv.setOnClickListener(v -> { if (!navSteps.isEmpty() && navStepIdx < navSteps.size()) speakNav(navSteps.get(navStepIdx).instruction, true); });
    navBannerTv.setOnLongClickListener(v -> { clearNavRoute(); Toast.makeText(this, "Rota kapatıldı", Toast.LENGTH_SHORT).show(); return true; });
  }
  void updateLiveNavGuidance() {
    if (navSteps.isEmpty() || navTargetPt == null) return;
    ensureNavBanner();
    GeoPoint cur = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (cur == null) return;
    while (navStepIdx < navSteps.size() - 1 && cur.distanceToAsDouble(navSteps.get(navStepIdx).loc) < 28.0) navStepIdx++;
    NavStep step = navSteps.get(Math.min(navStepIdx, navSteps.size() - 1));
    double distM = cur.distanceToAsDouble(step.loc);
    double remKm = cur.distanceToAsDouble(navTargetPt) / 1000.0;
    String distStr = distM >= 1000 ? String.format(java.util.Locale.getDefault(), "%.1f km", distM / 1000.0)
        : String.format(java.util.Locale.getDefault(), "%.0f m", Math.max(10.0, distM));
    if (navBannerTv != null) {
      navBannerTv.setVisibility(View.VISIBLE);
      navBannerTv.setText(String.format(java.util.Locale.getDefault(), "%s • %s sonra  |  Hedef: %.1f km", step.instruction, distStr, remKm));
    }
    if (distM < 130.0 && !step.announcedNear) {
      step.announcedNear = true;
      speakNav((distM > 25.0 ? (Math.round(distM / 10.0) * 10) + " metre sonra " : "") + step.instruction, false);
    }
    if (cur.distanceToAsDouble(navTargetPt) < 35.0) { speakNav("Hedefe ulaştınız", true); clearNavRoute(); }
  }
  void clearNavRoute() {
    navTargetPt = null; navTargetLabel = ""; navSteps.clear(); navStepIdx = 0;
    if (map != null && navRouteLine != null) { map.getOverlays().remove(navRouteLine); navRouteLine = null; map.invalidate(); }
    if (navBannerTv != null) navBannerTv.setVisibility(View.GONE);
  }
  void openExternalNav(String queryText, GeoPoint pt) {
    String uriStr = pt != null ? ("google.navigation:q=" + pt.getLatitude() + "," + pt.getLongitude())
        : ("geo:0,0?q=" + android.net.Uri.encode(queryText));
    start(Intent.createChooser(new Intent(Intent.ACTION_VIEW, android.net.Uri.parse(uriStr)), "Navigasyon Seç"));
  }
  void startVoicePlaceInput(final EditText targetEdit) {
    activeNavInput = targetEdit;
    try {
      Intent intent = new Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL, android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE, "tr-TR");
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_PROMPT, "Nereye gitmek istiyorsun?");
      startActivityForResult(intent, 9401);
    } catch (Exception e) { Toast.makeText(this, "Sesli arama bu cihazda bulunamadı", Toast.LENGTH_SHORT).show(); }
  }
  java.util.List<PlaceCandidate> searchPlacesNominatim(String query, GeoPoint refPt) {
    java.util.List<PlaceCandidate> out = new java.util.ArrayList<>();
    try {
      String bias = "";
      if (refPt != null) {
        double dLat = 0.75, dLon = 0.95;
        bias = String.format(java.util.Locale.US, "&viewbox=%.4f,%.4f,%.4f,%.4f",
            refPt.getLongitude() - dLon, refPt.getLatitude() + dLat, refPt.getLongitude() + dLon, refPt.getLatitude() - dLat);
      }
      String u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&addressdetails=1&accept-language=tr"
          + bias + "&q=" + java.net.URLEncoder.encode(query, "UTF-8");
      java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
      c.setRequestProperty("User-Agent", USER_AGENT); c.setConnectTimeout(7000); c.setReadTimeout(7000);
      String body;
      try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) { body = sc.hasNext() ? sc.next() : "[]"; }
      org.json.JSONArray arr = new org.json.JSONArray(body);
      for (int i = 0; i < arr.length(); i++) {
        JSONObject o = arr.getJSONObject(i);
        GeoPoint gp = new GeoPoint(o.getDouble("lat"), o.getDouble("lon"));
        String disp = o.optString("display_name", query);
        String[] parts = disp.split(",");
        String title = parts.length > 0 ? parts[0].trim() : query;
        StringBuilder sub = new StringBuilder();
        for (int p = 1; p < Math.min(parts.length, 4); p++) { if (sub.length() > 0) sub.append(", "); sub.append(parts[p].trim()); }
        String lowerAll = disp.toLowerCase(java.util.Locale.ROOT);
        double score = -(refPt != null ? (refPt.distanceToAsDouble(gp) / 1000.0) : 999.0);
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
      double distKm = 0, durMin = 0;
      try {
        String urlStr = String.format(java.util.Locale.US,
            "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true",
            fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
        java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
        conn.setRequestProperty("User-Agent", USER_AGENT); conn.setConnectTimeout(7500); conn.setReadTimeout(7500);
        String body;
        try (InputStream in = conn.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) { body = sc.hasNext() ? sc.next() : ""; }
        org.json.JSONArray routes = new JSONObject(body).optJSONArray("routes");
        if (routes != null && routes.length() > 0) {
          JSONObject r0 = routes.getJSONObject(0);
          distKm = r0.optDouble("distance", 0.0) / 1000.0; durMin = r0.optDouble("duration", 0.0) / 60.0;
          JSONObject geom = r0.optJSONObject("geometry");
          org.json.JSONArray coords = geom != null ? geom.optJSONArray("coordinates") : null;
          if (coords != null) for (int i = 0; i < coords.length(); i++) {
            org.json.JSONArray c = coords.getJSONArray(i); pts.add(new GeoPoint(c.getDouble(1), c.getDouble(0)));
          }
          org.json.JSONArray legs = r0.optJSONArray("legs");
          if (legs != null && legs.length() > 0) {
            org.json.JSONArray stArr = legs.getJSONObject(0).optJSONArray("steps");
            if (stArr != null) for (int s = 0; s < stArr.length(); s++) {
              JSONObject st = stArr.getJSONObject(s); JSONObject man = st.optJSONObject("maneuver");
              GeoPoint sPt = toPt;
              org.json.JSONArray locArr = man != null ? man.optJSONArray("location") : null;
              if (locArr != null && locArr.length() >= 2) sPt = new GeoPoint(locArr.getDouble(1), locArr.getDouble(0));
              steps.add(new NavStep(sPt, translateManeuverTr(man != null ? man.optString("type", "") : "", man != null ? man.optString("modifier", "") : "", st.optString("name", "")), st.optDouble("distance", 0.0)));
            }
          }
        }
      } catch (Exception ignored) {}
      final double fDist = distKm, fDur = durMin;
      ui.post(() -> {
        if (map == null) return;
        if (pts.isEmpty()) { Toast.makeText(this, "Rota alınamadı, harici navigasyona aktarılıyor...", Toast.LENGTH_SHORT).show(); openExternalNav(label, toPt); return; }
        navSteps.clear(); navSteps.addAll(steps); navStepIdx = 0; lastNavSpoken = "";
        if (navRouteLine != null) map.getOverlays().remove(navRouteLine);
        navRouteLine = new org.osmdroid.views.overlay.Polyline(); navRouteLine.setPoints(pts);
        navRouteLine.getOutlinePaint().setColor(0xFF38BDF8); navRouteLine.getOutlinePaint().setStrokeWidth(dp(7f));
        map.getOverlays().add(navRouteLine); following = false;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(60)); map.invalidate();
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
      labels[i] = String.format(java.util.Locale.getDefault(), "%s%s • %.0f km", c.title, c.subtitle.isEmpty() ? "" : (" (" + c.subtitle + ")"), c.pt.distanceToAsDouble(startPt) / 1000.0);
    }
    AlertDialog pickDlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Önerilen Yerler: " + rawQuery)
        .setItems(labels, (dlg, which) -> { PlaceCandidate chosen = items.get(which); navTargetPt = chosen.pt; navTargetLabel = chosen.title; fetchAndDrawOsrmRoute(startPt, chosen.pt, chosen.title); })
        .setPositiveButton("İlkini Evim Yap", (dlg, which) -> saveHomeLocation(items.get(0).pt, items.get(0).title))
        .setNeutralButton("Dış Navigasyon", (dlg, which) -> openExternalNav(rawQuery, null))
        .setNegativeButton(R.string.cancel, null).create();
    pickDlg.setOnDismissListener(x -> immersive()); pickDlg.show();
  }
  TextView makeNavChipBtn(String label, int bgColor, View.OnClickListener onClick) {
    TextView tv = new TextView(this); tv.setText(label); tv.setTextColor(0xFFFFFFFF); tv.setTextSize(15);
    tv.setTypeface(tv.getTypeface(), android.graphics.Typeface.BOLD); tv.setGravity(Gravity.CENTER);
    tv.setMinHeight(dp(54)); tv.setPadding(dp(14), dp(12), dp(14), dp(12));
    GradientDrawable bg = new GradientDrawable(); bg.setColor(bgColor); bg.setCornerRadius(dp(16));
    tv.setBackground(bg); press(tv); tv.setOnClickListener(onClick); return tv;
  }
  void openWhereToDialog() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    android.widget.ScrollView scroller = new android.widget.ScrollView(this); scroller.setFillViewport(true);
    LinearLayout box = new LinearLayout(this); box.setOrientation(LinearLayout.VERTICAL); box.setPadding(dp(22), dp(16), dp(22), dp(14));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));
    LinearLayout row = new LinearLayout(this); row.setOrientation(LinearLayout.HORIZONTAL); row.setGravity(Gravity.CENTER_VERTICAL);
    final EditText input = new EditText(this); input.setSingleLine(true); input.setTextSize(17); input.setMinHeight(dp(56));
    input.setPadding(dp(14), dp(10), dp(14), dp(10)); input.setHint("Yer ara veya adres gir..."); input.setText(sp.getString("last_nav_query", ""));
    row.addView(input, new LinearLayout.LayoutParams(0, -2, 1));
    TextView micBtn = makeNavChipBtn("🎤 Sesle", 0xFF1E293B, v -> startVoicePlaceInput(input));
    LinearLayout.LayoutParams micLp = new LinearLayout.LayoutParams(-2, dp(56)); micLp.leftMargin = dp(10);
    row.addView(micBtn, micLp); box.addView(row, new LinearLayout.LayoutParams(-1, -2));
    final AlertDialog[] dlgRef = new AlertDialog[1];
    GeoPoint savedHome = getSavedHomePoint();
    TextView goHomeBtn = makeNavChipBtn(savedHome != null ? ("🏠 Evim (" + getSavedHomeLabel() + ")") : "🏠 Evim (Kayıtlı Değil)",
        savedHome != null ? 0xFF0369A1 : 0xFF334155, v -> {
      GeoPoint hp = getSavedHomePoint();
      if (hp == null) { Toast.makeText(this, "Önce 'Burayı Evim Yap' veya 'Yazılanı Evim Yap' ile konum kaydet", Toast.LENGTH_LONG).show(); return; }
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      navTargetPt = hp; navTargetLabel = getSavedHomeLabel(); fetchAndDrawOsrmRoute(startPt, hp, navTargetLabel);
    });
    LinearLayout.LayoutParams ghLp = new LinearLayout.LayoutParams(-1, dp(56)); ghLp.topMargin = dp(12); box.addView(goHomeBtn, ghLp);
    LinearLayout homeSetRow = new LinearLayout(this); homeSetRow.setOrientation(LinearLayout.HORIZONTAL); homeSetRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams hsLp = new LinearLayout.LayoutParams(-1, -2); hsLp.topMargin = dp(10);
    homeSetRow.addView(makeNavChipBtn("📍 Burayı Evim Yap", 0xFF065F46, v -> { saveCurrentLocationAsHome(); goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")"); }), new LinearLayout.LayoutParams(0, dp(54), 1));
    TextView setQueryHomeBtn = makeNavChipBtn("⭐ Yazılanı Evim Yap", 0xFF7C2D12, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) { Toast.makeText(this, "Önce kutuya ev adresini yaz veya sesle söyle", Toast.LENGTH_SHORT).show(); return; }
      sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) { Toast.makeText(this, "Adres bulunamadı", Toast.LENGTH_SHORT).show(); return; }
          saveHomeLocation(cands.get(0).pt, cands.get(0).title); goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")");
        });
      }).start();
    });
    LinearLayout.LayoutParams sqLp = new LinearLayout.LayoutParams(0, dp(54), 1); sqLp.leftMargin = dp(10);
    homeSetRow.addView(setQueryHomeBtn, sqLp); box.addView(homeSetRow, hsLp);
    LinearLayout actionRow = new LinearLayout(this); actionRow.setOrientation(LinearLayout.HORIZONTAL); actionRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams arLp = new LinearLayout.LayoutParams(-1, -2); arLp.topMargin = dp(12);
    actionRow.addView(makeNavChipBtn("🔍 Ara / Öneriler", 0xFF2563EB, v -> {
      final String q = input.getText().toString().trim(); if (q.isEmpty()) return;
      if (dlgRef[0] != null) dlgRef[0].dismiss(); sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc) : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) { Toast.makeText(this, "İnternet yok veya yer bulunamadı; dış navigasyon açılıyor.", Toast.LENGTH_SHORT).show(); openExternalNav(q, null); return; }
          if (cands.size() == 1) { navTargetPt = cands.get(0).pt; navTargetLabel = cands.get(0).title; fetchAndDrawOsrmRoute(startPt, cands.get(0).pt, cands.get(0).title); }
          else showCandidatePicker(q, startPt, cands);
        });
      }).start();
    }), new LinearLayout.LayoutParams(0, dp(56), 1.25f));
    TextView extBtn = makeNavChipBtn("🧭 Dış Nav", 0xFF334155, v -> { String q = input.getText().toString().trim(); if (dlgRef[0] != null) dlgRef[0].dismiss(); sp.edit().putString("last_nav_query", q).apply(); openExternalNav(q, navTargetPt); });
    LinearLayout.LayoutParams extLp = new LinearLayout.LayoutParams(0, dp(56), 0.95f); extLp.leftMargin = dp(8);
    actionRow.addView(extBtn, extLp);
    TextView closeOrClearBtn = makeNavChipBtn(navRouteLine != null ? "🗑 Temizle" : "✕ Kapat", navRouteLine != null ? 0xFF991B1B : 0xFF475569, v -> { if (navRouteLine != null) clearNavRoute(); if (dlgRef[0] != null) dlgRef[0].dismiss(); });
    LinearLayout.LayoutParams clLp = new LinearLayout.LayoutParams(0, dp(56), 0.9f); clLp.leftMargin = dp(8);
    actionRow.addView(closeOrClearBtn, clLp);
    box.addView(actionRow, arLp);
    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle("Nereye Gitmek İstiyorsun?").setView(scroller).create();
    dlgRef[0] = dlg; dlg.setOnDismissListener(x -> immersive()); dlg.show();
    if (dlg.getWindow() != null) dlg.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
  }
"""
        last_brace = src.rfind("}")
        if last_brace != -1:
            src = src[:last_brace] + nav_block + extra_nav + "\n" + src[last_brace:]

    if "REQ_BIND_APPWIDGET" not in src and "protected void onDestroy()" in src:
        act_hooks = """
  @Override
  protected void onStart() {
    super.onStart();
    startAppWidgetHostListening();
  }

  @Override
  protected void onStop() {
    stopAppWidgetHostListening();
    super.onStop();
  }

  @Override
  protected void onActivityResult(int requestCode, int resultCode, Intent data) {
    super.onActivityResult(requestCode, resultCode, data);
    if (requestCode == REQ_BIND_APPWIDGET) {
      if (resultCode == RESULT_OK && pendingBindWidgetId != -1) {
        getSharedPreferences("home", MODE_PRIVATE).edit().putInt("page2_widget_id", pendingBindWidgetId).apply();
        pendingBindWidgetId = -1;
        pendingBindProvider = null;
        mountSavedAppWidgetIfAny();
        Toast.makeText(this, "Widget eklendi", Toast.LENGTH_SHORT).show();
      } else if (pendingBindWidgetId != -1) {
        try { if (appWidgetHost != null) appWidgetHost.deleteAppWidgetId(pendingBindWidgetId); } catch (Exception ignored) {}
        pendingBindWidgetId = -1;
        pendingBindProvider = null;
      }
      return;
    }
    if (requestCode == 9401 && resultCode == RESULT_OK && data != null) {
      java.util.ArrayList<String> res = data.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);
      if (res != null && !res.isEmpty()) {
        String spoken = res.get(0);
        if (activeNavInput != null) { activeNavInput.setText(spoken); activeNavInput.setSelection(spoken.length()); }
        getSharedPreferences("home", MODE_PRIVATE).edit().putString("last_nav_query", spoken).apply();
        GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
            : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : new GeoPoint(39.908, 30.004));
        new Thread(() -> {
          final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(spoken, startPt);
          ui.post(() -> {
            if (cands.isEmpty()) openExternalNav(spoken, null);
            else if (cands.size() == 1) { navTargetPt = cands.get(0).pt; navTargetLabel = cands.get(0).title; fetchAndDrawOsrmRoute(startPt, cands.get(0).pt, cands.get(0).title); }
            else showCandidatePicker(spoken, startPt, cands);
          });
        }).start();
      }
    }
  }
"""
        src = src.replace("protected void onDestroy()", act_hooks + "\n  @Override\n  protected void onDestroy()", 1)

    if "updateLiveNavGuidance();" not in src:
        lines = src.splitlines(keepends=True)
        out = []
        for line in lines:
            out.append(line)
            if "updateCarMotion(lastMps);" in line:
                indent = re.match(r"^[ \t]*", line).group(0)
                out.append(f"{indent}updateLiveNavGuidance();\n")
        src = "".join(out)

    new_lines = []
    for line in src.splitlines(keepends=True):
        if "go.setOnClickListener(" in line:
            indent = re.match(r"^[ \t]*", line).group(0)
            new_lines.append(f"{indent}go.setOnClickListener(v -> openWhereToDialog());\n")
        else:
            new_lines.append(line)
    return "".join(new_lines)
