#!/usr/bin/env python3
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = None
    ImageDraw = None
    ImageFilter = None

ROOT = Path(".")

TR_STRINGS = {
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
    "too_big_for_osm": "OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "area_osm_limit": "OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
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
    "Too big for the OpenStreetMap servers (they allow 250 detailed tiles per download). Zoom in, lower the detail or set your own map server in Settings.": "OpenStreetMap sunucuları için çok büyük (indirme başına en fazla 250 detaylı karoya izin verilir). Yakınlaştırın, detayı düşürün veya Ayarlar'dan kendi harita sunucunuzu ayarlayın.",
    "Search": "Ara",
    "Download": "İndir",
}

MARKER_START = "/* __FIX_PY_BLOCK_START__"
MARKER_END = "/* __FIX_PY_BLOCK_END__"


def find_home_class_closing_brace(src: str) -> int:
    m = re.search(r"\bclass\s+Home\b[^{]*\{", src)
    if not m:
        return src.rfind("}")
    depth = 0
    in_str = False
    str_ch = ""
    in_line_comment = False
    in_block_comment = False
    escaped = False

    for i in range(m.start(), len(src)):
        ch = src[i]
        nxt = src[i + 1] if i + 1 < len(src) else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
            continue

        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == str_ch:
                in_str = False
            continue

        if ch == "/" and nxt == "/":
            in_line_comment = True
            continue
        if ch == "/" and nxt == "*":
            in_block_comment = True
            continue
        if ch in ('"', "'"):
            in_str = True
            str_ch = ch
            escaped = False
            continue

        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i

    return src.rfind("}")


def replace_or_insert_block(src: str, tag: str, block: str) -> str:
    start_tok = f"{MARKER_START} {tag} */"
    end_tok = f"{MARKER_END} {tag} */"
    wrapped = f"\n{start_tok}\n{block.strip()}\n{end_tok}\n"
    s_idx = src.find(start_tok)
    e_idx = src.find(end_tok)
    if s_idx != -1 and e_idx != -1 and e_idx >= s_idx:
        end_pos = e_idx + len(end_tok)
        return src[:s_idx] + wrapped.strip() + src[end_pos:]
    idx = find_home_class_closing_brace(src)
    if idx != -1:
        return src[:idx] + wrapped + src[idx:]
    return src + wrapped


def to_android_xml_text(val: str) -> str:
    cleaned = val.replace("\\", "")
    return escape(cleaned, entities={"'": "\\'", '"': '\\"'})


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


def inject_weather_and_car_fx(src: str) -> str:
    fx_block = """
  RoadMotionView roadView;
  ImageView winterIconView;
  boolean carMoving;

  void updateCarMotion(float mps) {
    boolean moving = mps > 0.6f;
    if (roadView != null) {
      roadView.setSpeedMps(moving ? mps : 0f);
      roadView.setHeadlightGlow(moving);
    }
    if (carImg != null) {
      carImg.bringToFront();
    }
    if (moving != carMoving) {
      carMoving = moving;
      if (carImg != null && !new File(getFilesDir(), CAR_PHOTO).isFile()) {
        int resId = getResources().getIdentifier(moving ? "car_on" : "car_off", "drawable", getPackageName());
        carImg.setImageResource(resId != 0 ? resId : R.drawable.car_generic);
        carImg.bringToFront();
      }
    }
  }

  android.graphics.drawable.Drawable createWeatherBadgeDrawable(final String s) {
    return new android.graphics.drawable.Drawable() {
      final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
      @Override public void draw(Canvas c) {
        android.graphics.Rect b = getBounds();
        float w = b.width(), h = b.height();
        if (w <= 0 || h <= 0) return;
        float cx = b.left + w * 0.50f, cy = b.top + h * 0.44f;
        float r = Math.min(w, h) * 0.27f;
        int hr = java.util.Calendar.getInstance().get(java.util.Calendar.HOUR_OF_DAY);
        boolean isNight = (hr >= 18 || hr < 6);
        boolean isRain = s.contains("rain") || s.contains("storm") || s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına");
        boolean isSnow = s.contains("snow") || s.contains("kar");
        boolean isFog = s.contains("fog") || s.contains("sis");
        boolean isCloud = s.contains("cloud") || s.contains("bulut") || s.contains("kapalı");

        p.setStyle(Paint.Style.FILL);
        p.setColor(isNight ? 0xFF0F172A : (isRain ? 0xFF1E293B : 0xFF1D3F72));
        android.graphics.RectF box = new android.graphics.RectF(b.left + dp(2), b.top + dp(2), b.right - dp(2), b.bottom - dp(2));
        c.drawRoundRect(box, dp(14), dp(14), p);

        if (!isRain && !isSnow && !isFog && !isCloud) {
          p.setColor(isNight ? 0xFFFEF08A : 0xFFFFDB58);
          c.drawCircle(cx, cy, r * 0.72f, p);
        } else if (isCloud && !isRain && !isSnow && !isFog) {
          p.setColor(isNight ? 0xFFFEF08A : 0xFFFFDB58);
          c.drawCircle(b.left + w * 0.68f, b.top + h * 0.34f, r * 0.46f, p);
        }

        if (!isFog || isCloud || isRain || isSnow) {
          float ccx = b.left + w * 0.50f, ccy = b.top + h * 0.46f;
          p.setColor(isRain ? 0xFF94A3B8 : 0xFFFFFFFF);
          c.drawCircle(ccx - r * 0.48f, ccy + r * 0.06f, r * 0.46f, p);
          c.drawCircle(ccx + r * 0.48f, ccy + r * 0.08f, r * 0.42f, p);
          c.drawCircle(ccx, ccy - r * 0.16f, r * 0.58f, p);
          c.drawRoundRect(new android.graphics.RectF(ccx - r * 0.74f, ccy - r * 0.04f, ccx + r * 0.74f, ccy + r * 0.44f), r * 0.25f, r * 0.25f, p);
        }

        if (isRain) {
          p.setColor(0xFF38BDF8);
          p.setStrokeWidth(dp(3.0f));
          p.setStrokeCap(Paint.Cap.ROUND);
          float ry0 = b.top + h * 0.62f, ry1 = b.top + h * 0.85f;
          for (int k = -1; k <= 1; k++) {
            float rx = b.left + w * 0.50f + k * dp(10);
            c.drawLine(rx, ry0, rx - dp(3.5f), ry1, p);
          }
        } else if (isSnow) {
          p.setColor(0xFFFFFFFF);
          float sy = b.top + h * 0.75f;
          for (int k = -1; k <= 1; k++) {
            float sx = b.left + w * 0.50f + k * dp(10);
            c.drawCircle(sx, sy, dp(3.2f), p);
          }
        }
      }
      @Override public void setAlpha(int a) { p.setAlpha(a); }
      @Override public void setColorFilter(android.graphics.ColorFilter cf) { p.setColorFilter(cf); }
      @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
    };
  }

  void syncWeatherFxFromLabel(CharSequence label) {
    String s = label == null ? "" : label.toString().toLowerCase(java.util.Locale.ROOT);
    if (winterIconView != null) {
      winterIconView.setBackground(null);
      winterIconView.setPadding(0, 0, 0, 0);
      winterIconView.setImageDrawable(createWeatherBadgeDrawable(s));
      winterIconView.invalidate();
    }
    if (roadView == null) return;
    int mode = RoadMotionView.FX_NONE;
    if (s.contains("kar") || s.contains("snow")) {
      mode = RoadMotionView.FX_SNOW;
    } else if (s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına") || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder")) {
      mode = RoadMotionView.FX_RAIN;
    } else if (s.contains("sis") || s.contains("fog") || s.contains("mist")) {
      mode = RoadMotionView.FX_FOG;
    }
    roadView.setWeatherMode(mode);
    roadView.invalidate();
    if (carImg != null) {
      carImg.bringToFront();
      carImg.invalidate();
    }
  }

  class RoadMotionView extends View {
    static final int FX_NONE = 0;
    static final int FX_RAIN = 1;
    static final int FX_SNOW = 2;
    static final int FX_FOG = 3;

    final Paint roadFill = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint groundShadow = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint beamPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint edgeLine = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint centerDash = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint rainPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint snowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Paint fogPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    final Path roadPath = new Path();
    final android.graphics.RectF shadowRect = new android.graphics.RectF();
    final java.util.Random rng = new java.util.Random(42L);
    final float[] px = new float[64];
    final float[] py = new float[64];
    final float[] pSpeed = new float[64];
    final float[] pSize = new float[64];
    final float[] pPhase = new float[64];
    float phase = 0f, speedMps = 0f;
    int weatherMode = FX_NONE;
    boolean headlightGlow = false;
    long lastFrame = 0L;

    RoadMotionView(Context c) {
      super(c);
      roadFill.setColor(0x58050914);
      groundShadow.setColor(0xBC02040A);
      edgeLine.setColor(0xF5FFFFFF);
      edgeLine.setStyle(Paint.Style.STROKE);
      edgeLine.setStrokeCap(Paint.Cap.ROUND);
      centerDash.setColor(0xFCFFFFFF);
      centerDash.setStyle(Paint.Style.STROKE);
      centerDash.setStrokeCap(Paint.Cap.ROUND);

      rainPaint.setColor(0xF07DD3FC);
      rainPaint.setStyle(Paint.Style.STROKE);
      rainPaint.setStrokeCap(Paint.Cap.ROUND);

      snowPaint.setColor(0xF5FFFFFF);
      snowPaint.setStyle(Paint.Style.FILL);

      fogPaint.setStyle(Paint.Style.FILL);

      for (int i = 0; i < px.length; i++) {
        px[i] = rng.nextFloat();
        py[i] = rng.nextFloat();
        pSpeed[i] = 0.8f + rng.nextFloat() * 0.85f;
        pSize[i] = 0.8f + rng.nextFloat() * 0.7f;
        pPhase[i] = rng.nextFloat() * 6.2831853f;
      }
    }

    void setSpeedMps(float mps) {
      speedMps = mps;
      if (mps > 0.6f || weatherMode != FX_NONE) {
        lastFrame = SystemClock.uptimeMillis();
        postInvalidateOnAnimation();
      }
    }

    void setHeadlightGlow(boolean active) {
      if (headlightGlow != active) {
        headlightGlow = active;
        postInvalidateOnAnimation();
      }
    }

    void setWeatherMode(int mode) {
      weatherMode = mode;
      lastFrame = SystemClock.uptimeMillis();
      invalidate();
      if (mode != FX_NONE) {
        postInvalidateOnAnimation();
      }
    }

    @Override protected void onDraw(Canvas cv) {
      float w = getWidth(), h = getHeight();
      if (w <= 0 || h <= 0) return;
      float cx = w * 0.5f;
      float topY = 0f;
      float botY = h * 0.99f;
      float topHalf = w * 0.12f;
      float botHalf = w * 0.49f;

      shadowRect.set(cx - w * 0.16f, 0f, cx + w * 0.16f, dp(12f));
      cv.drawOval(shadowRect, groundShadow);

      roadPath.reset();
      roadPath.moveTo(cx - topHalf, topY);
      roadPath.lineTo(cx + topHalf, topY);
      roadPath.lineTo(cx + botHalf, botY);
      roadPath.lineTo(cx - botHalf, botY);
      roadPath.close();
      cv.drawPath(roadPath, roadFill);

      if (headlightGlow || speedMps > 0.6f) {
        float beamTop = dp(2f);
        float beamBot = h * 0.74f;
        float beamRadius = w * 0.36f;
        android.graphics.RadialGradient rg = new android.graphics.RadialGradient(
            cx, beamTop + (beamBot - beamTop) * 0.22f, beamRadius,
            new int[]{0x70FFF3C4, 0x34E0F2FE, 0x00000000},
            new float[]{0f, 0.55f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        beamPaint.setShader(rg);
        cv.save();
        cv.clipPath(roadPath);
        cv.drawRect(cx - beamRadius, beamTop, cx + beamRadius, beamBot, beamPaint);
        cv.restore();
      }

      edgeLine.setStrokeWidth(dp(3.5f));
      cv.drawLine(cx - topHalf, topY, cx - botHalf, botY, edgeLine);
      cv.drawLine(cx + topHalf, topY, cx + botHalf, botY, edgeLine);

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

      long now = SystemClock.uptimeMillis();
      float dt = lastFrame > 0L ? Math.min(0.05f, (now - lastFrame) / 1000f) : 0.016f;
      lastFrame = now;

      if (weatherMode == FX_FOG) {
        android.graphics.LinearGradient lg = new android.graphics.LinearGradient(
            0f, 0f, 0f, h,
            new int[]{0x38CBD5E1, 0x2294A3B8, 0x42CBD5E1},
            new float[]{0f, 0.55f, 1f},
            android.graphics.Shader.TileMode.CLAMP
        );
        fogPaint.setShader(lg);
        cv.drawRect(0f, 0f, w, h, fogPaint);
      } else if (weatherMode == FX_RAIN) {
        rainPaint.setStrokeWidth(dp(2.6f));
        float tilt = dp(6.0f) + Math.min(dp(6f), speedMps * 0.35f);
        int count = 52;
        for (int i = 0; i < count; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          float len = dp(20f) * pSize[i];
          cv.drawLine(x, y, x - tilt, y + len, rainPaint);
          py[i] += dt * (1.25f + pSpeed[i] * 0.95f);
          px[i] -= dt * (0.06f + speedMps * 0.004f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
          if (px[i] < -0.05f) px[i] = 1.05f;
        }
      } else if (weatherMode == FX_SNOW) {
        int count = 38;
        for (int i = 0; i < count; i++) {
          pPhase[i] += dt * (1.8f + pSpeed[i]);
          float sway = (float) Math.sin(pPhase[i]) * dp(9f);
          float x = px[i] * w + sway;
          float y = py[i] * h;
          cv.drawCircle(x, y, dp(3.0f) * pSize[i], snowPaint);
          py[i] += dt * (0.28f + pSpeed[i] * 0.24f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
        }
      }

      boolean animating = false;
      if (speedMps > 0.6f) {
        phase = (phase + speedMps * 0.24f * dt) % 1.0f;
        animating = true;
      }
      if (weatherMode == FX_RAIN || weatherMode == FX_SNOW) {
        animating = true;
      }
      if (animating) {
        postInvalidateOnAnimation();
      }
    }
  }
"""
    src = replace_or_insert_block(src, "ROAD_AND_WEATHER_FX", fx_block)

    if "stage.addView(roadView" not in src:
        src = re.sub(
            r"([ \t]*)stage\.addView\(\s*carImg\b([^\n]*\);)",
            r"\1roadView = new RoadMotionView(this);\n\1stage.addView(roadView, new FrameLayout.LayoutParams(-1, -1));\n\1stage.addView(carImg\2\n\1carImg.setTranslationY(dp(44));\n\1carImg.bringToFront();",
            src,
            count=1,
        )

    if "updateCarMotion(lastMps);" not in src:
        src = re.sub(
            r"(void\s+showSpeed\s*\(\s*\)\s*\{[\s\S]*?)(setIfChanged\(\s*speedNum\s*,[^;]+;\s*\n)(\s*\})",
            r"\1\2    updateCarMotion(lastMps);\n\3",
            src,
            count=1,
        )

    if "syncWeatherFxFromLabel(" not in src:
        lines = src.splitlines(keepends=True)
        out = []
        for line in lines:
            out.append(line)
            if "wSub.setText(" in line:
                indent = re.match(r"^[ \t]*", line).group(0)
                out.append(f"{indent}syncWeatherFxFromLabel(wSub != null ? wSub.getText() : null);\n")
        src = "".join(out)

    return src


def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts]
    for hf in home_files:
        src = hf.read_text(encoding="utf-8", errors="ignore")
        src = inject_weather_and_car_fx(src)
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
                new_txt = re.sub(rf"\bgetString\(\s*R\.string\.{re.escape(k)}\s*\)", f'"{escaped}"', new_txt)
                new_txt = re.sub(rf"\bR\.string\.{re.escape(k)}\b", f'"{escaped}"', new_txt)
        for eng, tr in PHRASE_REPLACEMENTS.items():
            eng_esc = re.escape(eng).replace(r"\ ", r"\s+")
            tr_esc = tr.replace("\\", "\\\\").replace('"', '\\"')
            new_txt = re.sub(rf'"{eng_esc}"', f'"{tr_esc}"', new_txt)
        if new_txt != txt:
            path.write_text(new_txt, encoding="utf-8")


def main():
    sync_car_assets()
    present_keys = patch_strings_xml()
    patch_home_java()
    patch_remaining_strings(present_keys)


if __name__ == "__main__":
    main()
