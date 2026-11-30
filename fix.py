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


def insert_into_home_class(src: str, block: str) -> str:
    idx = find_home_class_closing_brace(src)
    if idx != -1:
        return src[:idx] + "\n" + block + "\n" + src[idx:]
    return src + "\n" + block


def to_android_xml_text(val: str) -> str:
    cleaned = val.replace("\\", "")
    escaped = escape(cleaned, entities={"'": "\\'", '"': '\\"'})
    return escaped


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


def _make_3d_sphere(size: int, cx: float, cy: float, radius: float, c_hi, c_mid, c_lo) -> "Image.Image":
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = layer.load()
    r2 = radius * radius
    light_x = cx - radius * 0.34
    light_y = cy - radius * 0.38
    for y in range(max(0, int(cy - radius - 2)), min(size, int(cy + radius + 3))):
        dy = y - cy
        for x in range(max(0, int(cx - radius - 2)), min(size, int(cx + radius + 3))):
            dx = x - cx
            d2 = dx * dx + dy * dy
            if d2 <= r2:
                dist = math.sqrt(d2) / max(1.0, radius)
                ldx = (x - light_x) / max(1.0, radius * 1.45)
                ldy = (y - light_y) / max(1.0, radius * 1.45)
                t = max(0.0, min(1.0, (math.sqrt(ldx * ldx + ldy * ldy) * 0.72 + dist * 0.28)))
                if t < 0.5:
                    k = t / 0.5
                    r = int(c_hi[0] + (c_mid[0] - c_hi[0]) * k)
                    g = int(c_hi[1] + (c_mid[1] - c_hi[1]) * k)
                    b = int(c_hi[2] + (c_mid[2] - c_hi[2]) * k)
                else:
                    k = (t - 0.5) / 0.5
                    r = int(c_mid[0] + (c_lo[0] - c_mid[0]) * k)
                    g = int(c_mid[1] + (c_lo[1] - c_mid[1]) * k)
                    b = int(c_mid[2] + (c_lo[2] - c_mid[2]) * k)
                edge_aa = 1.0
                if radius - math.sqrt(d2) < 1.5:
                    edge_aa = max(0.0, (radius - math.sqrt(d2)) / 1.5)
                px[x, y] = (r, g, b, int(255 * edge_aa))
    return layer


def _render_3d_weather_icon(kind: str, out_path: Path):
    if Image is None or ImageDraw is None:
        return
    S = 256
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.ellipse((44, 184, 212, 226), fill=(10, 15, 30, 110))
    if ImageFilter:
        shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, shadow)

    if kind == "sun":
        rays = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        rdraw = ImageDraw.Draw(rays)
        cx, cy = 128.0, 122.0
        for i in range(12):
            ang = i * (2.0 * math.pi / 12.0)
            x1 = cx + math.cos(ang) * 74.0
            y1 = cy + math.sin(ang) * 74.0
            x2 = cx + math.cos(ang) * 98.0
            y2 = cy + math.sin(ang) * 98.0
            rdraw.line((x1, y1, x2, y2), fill=(255, 214, 70, 235), width=11)
        if ImageFilter:
            rays = rays.filter(ImageFilter.GaussianBlur(1.5))
        img = Image.alpha_composite(img, rays)
        sun_ball = _make_3d_sphere(S, cx, cy, 62.0, (255, 250, 195), (251, 191, 36), (234, 88, 12))
        img = Image.alpha_composite(img, sun_ball)
    else:
        dark_cloud = kind in ("rain", "storm")
        if dark_cloud:
            c_hi, c_mid, c_lo = (148, 163, 184), (71, 85, 105), (30, 41, 59)
        elif kind == "fog":
            c_hi, c_mid, c_lo = (241, 245, 249), (186, 198, 212), (130, 145, 165)
        else:
            c_hi, c_mid, c_lo = (255, 255, 255), (226, 236, 248), (168, 184, 206)

        if kind == "snow":
            sun_peek = _make_3d_sphere(S, 168.0, 84.0, 34.0, (255, 245, 175), (250, 204, 21), (234, 88, 12))
            img = Image.alpha_composite(img, sun_peek)

        parts = [
            _make_3d_sphere(S, 92.0, 118.0, 42.0, c_hi, c_mid, c_lo),
            _make_3d_sphere(S, 164.0, 120.0, 40.0, c_hi, c_mid, c_lo),
            _make_3d_sphere(S, 130.0, 94.0, 52.0, c_hi, c_mid, c_lo),
        ]
        for p in parts:
            img = Image.alpha_composite(img, p)

        base_bar = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bdraw = ImageDraw.Draw(base_bar)
        bdraw.rounded_rectangle((78, 108, 178, 156), radius=24, fill=c_mid)
        hi_bar = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        hdraw = ImageDraw.Draw(hi_bar)
        hdraw.rounded_rectangle((84, 112, 172, 128), radius=8, fill=(c_hi[0], c_hi[1], c_hi[2], 140))
        if ImageFilter:
            hi_bar = hi_bar.filter(ImageFilter.GaussianBlur(2))
        img = Image.alpha_composite(img, base_bar)
        img = Image.alpha_composite(img, hi_bar)

        if kind in ("rain", "storm"):
            for rx, ry in ((92.0, 178.0), (128.0, 186.0), (164.0, 178.0)):
                drop = _make_3d_sphere(S, rx, ry, 14.0, (186, 230, 253), (56, 189, 248), (2, 132, 199))
                img = Image.alpha_composite(img, drop)
        if kind == "storm":
            bolt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            ldraw = ImageDraw.Draw(bolt)
            ldraw.polygon([(134, 142), (112, 182), (130, 182), (118, 216), (152, 172), (133, 172)],
                          fill=(250, 204, 21, 255))
            img = Image.alpha_composite(img, bolt)
        elif kind == "snow":
            for sx, sy in ((98.0, 182.0), (130.0, 190.0), (162.0, 180.0)):
                flake = _make_3d_sphere(S, sx, sy, 10.0, (255, 255, 255), (224, 242, 254), (147, 197, 253))
                img = Image.alpha_composite(img, flake)
        elif kind == "fog":
            fog_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            fdraw = ImageDraw.Draw(fog_layer)
            fdraw.rounded_rectangle((66, 164, 190, 178), radius=7, fill=(241, 245, 249, 210))
            fdraw.rounded_rectangle((78, 186, 178, 198), radius=6, fill=(203, 213, 225, 190))
            if ImageFilter:
                fog_layer = fog_layer.filter(ImageFilter.GaussianBlur(1.5))
            img = Image.alpha_composite(img, fog_layer)

    out_path.write_bytes(b"")
    img.save(out_path, "PNG")


def sync_3d_weather_assets():
    if Image is None:
        return
    res_dirs = [p for p in ROOT.rglob("res") if p.is_dir() and "build" not in p.parts]
    drawable_dirs = [p for p in ROOT.rglob("drawable*") if p.is_dir() and "build" not in p.parts]
    if not drawable_dirs and res_dirs:
        dd = res_dirs[0] / "drawable"
        dd.mkdir(parents=True, exist_ok=True)
        drawable_dirs = [dd]
    icon_map = {
        "weather_3d_sun.png": "sun",
        "weather_3d_cloud.png": "cloud",
        "weather_3d_rain.png": "rain",
        "weather_3d_storm.png": "storm",
        "weather_3d_snow.png": "snow",
        "weather_3d_fog.png": "fog",
    }
    for dd in drawable_dirs:
        for fname, kind in icon_map.items():
            _render_3d_weather_icon(kind, dd / fname)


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


def replace_status_tile_block(src: str) -> str:
    lines = src.splitlines(keepends=True)
    out = []
    in_build_status = False
    brace_depth = 0
    replaced = False

    for line in lines:
        if not in_build_status and re.search(r"\bvoid\s+buildStatus\s*\(\s*\)\s*\{", line):
            in_build_status = True
            brace_depth = line.count("{") - line.count("}")
            out.append(line)
            continue

        if in_build_status and not replaced:
            stripped = line.strip()
            if "statusTile(" in stripped and ("\"--°\"" in stripped or ", 2)" in stripped):
                out.append("    buildQuickPlusTile();\n")
                brace_depth += line.count("{") - line.count("}")
                if brace_depth <= 0:
                    in_build_status = False
                continue
            if stripped.startswith("t.setOnClickListener("):
                replaced = True
                out.append("    if (wSub != null) wSub.setText(R.string.weather_searching);\n")
                brace_depth += line.count("{") - line.count("}")
                if brace_depth <= 0:
                    in_build_status = False
                continue

        out.append(line)
        if in_build_status:
            brace_depth += line.count("{") - line.count("}")
            if brace_depth <= 0:
                in_build_status = False

    return "".join(out)


def fix_status_sublabels_layout(src: str) -> str:
    lines = src.splitlines(keepends=True)
    out = []
    for line in lines:
        out.append(line)
        if re.search(r"\b(wifiSub|btSub)\b", line) and "setText" in line:
            var_name = None
            for cand in ("wifiSub", "btSub"):
                if cand in line:
                    var_name = cand
                    break
            if var_name:
                indent = re.match(r"^[ \t]*", line).group(0)
                out.append(
                    f"{indent}if ({var_name} != null) {{ "
                    f"{var_name}.setSingleLine(false); "
                    f"{var_name}.setMaxLines(2); "
                    f"{var_name}.setEllipsize(android.text.TextUtils.TruncateAt.END); "
                    f"{var_name}.setVisibility(View.VISIBLE); }}\n"
                )
    return "".join(out)


def inject_weather_fx_hooks(src: str) -> str:
    hook_helper = """
  android.graphics.drawable.Drawable resolve3dWeatherDrawable(String s) {
    String low = s == null ? "" : s.toLowerCase(java.util.Locale.ROOT);
    if (low.contains("kar") || low.contains("snow")) {
      return createWeatherBadgeDrawable("snow");
    } else if (low.contains("fırtına") || low.contains("thunder")) {
      return createWeatherBadgeDrawable("storm");
    } else if (low.contains("yağmur") || low.contains("sağanak") || low.contains("çise") || low.contains("rain") || low.contains("drizzle") || low.contains("shower")) {
      return createWeatherBadgeDrawable("rain");
    } else if (low.contains("sis") || low.contains("fog") || low.contains("mist")) {
      return createWeatherBadgeDrawable("fog");
    } else if (low.contains("bulut") || low.contains("kapalı") || low.contains("cloud") || low.contains("overcast")) {
      return createWeatherBadgeDrawable("cloud");
    }
    return createWeatherBadgeDrawable("sun");
  }

  android.graphics.drawable.Drawable createWeatherBadgeDrawable(final String s) {
    return new android.graphics.drawable.Drawable() {
      final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
      @Override public void draw(Canvas c) {
        android.graphics.Rect b = getBounds();
        float w = b.width(), h = b.height();
        if (w <= 0 || h <= 0) return;
        float cx = b.left + w * 0.56f, cy = b.top + h * 0.44f;
        float r = Math.min(w, h) * 0.28f;
        int hr = java.util.Calendar.getInstance().get(java.util.Calendar.HOUR_OF_DAY);
        boolean isNight = (hr >= 18 || hr < 6);
        boolean isRain = s.contains("yağmur") || s.contains("sağanak") || s.contains("çise") || s.contains("fırtına") || s.contains("rain") || s.contains("drizzle") || s.contains("shower") || s.contains("thunder");
        boolean isSnow = s.contains("kar") || s.contains("snow");
        boolean isFog = s.contains("sis") || s.contains("fog") || s.contains("mist");
        boolean isCloud = s.contains("bulut") || s.contains("kapalı") || s.contains("cloud") || s.contains("overcast");

        p.setStyle(Paint.Style.FILL);
        p.setColor(isNight ? 0xFF0F172A : (isRain ? 0xFF1E293B : 0xFF1D3F72));
        android.graphics.RectF box = new android.graphics.RectF(b.left + dp(2), b.top + dp(2), b.right - dp(2), b.bottom - dp(2));
        c.drawRoundRect(box, dp(14), dp(14), p);

        if (!isRain && !isSnow && !isFog && !isCloud) {
          p.setColor(isNight ? 0xFFFEF08A : 0xFFFFDB58);
          c.drawCircle(cx + r * 0.22f, cy - r * 0.12f, r * 0.68f, p);
        } else if (isCloud && !isRain && !isSnow && !isFog) {
          p.setColor(isNight ? 0xFFFEF08A : 0xFFFFDB58);
          c.drawCircle(b.left + w * 0.68f, b.top + h * 0.34f, r * 0.48f, p);
        }

        if (!isFog || isCloud || isRain || isSnow) {
          float ccx = b.left + w * 0.46f, ccy = b.top + h * 0.50f;
          p.setColor(isRain ? 0xFF94A3B8 : 0xFFFFFFFF);
          c.drawCircle(ccx - r * 0.45f, ccy + r * 0.05f, r * 0.46f, p);
          c.drawCircle(ccx + r * 0.45f, ccy + r * 0.08f, r * 0.42f, p);
          c.drawCircle(ccx, ccy - r * 0.14f, r * 0.58f, p);
          c.drawRoundRect(new android.graphics.RectF(ccx - r * 0.72f, ccy - r * 0.05f, ccx + r * 0.72f, ccy + r * 0.45f), r * 0.25f, r * 0.25f, p);
        }

        if (isRain) {
          p.setColor(0xFF38BDF8);
          p.setStrokeWidth(dp(2.8f));
          p.setStrokeCap(Paint.Cap.ROUND);
          float ry0 = b.top + h * 0.62f, ry1 = b.top + h * 0.84f;
          for (int k = -1; k <= 1; k++) {
            float rx = b.left + w * 0.46f + k * dp(9);
            c.drawLine(rx, ry0, rx - dp(3), ry1, p);
          }
        } else if (isSnow) {
          p.setColor(0xFFFFFFFF);
          float sy = b.top + h * 0.75f;
          for (int k = -1; k <= 1; k++) {
            float sx = b.left + w * 0.46f + k * dp(9);
            c.drawCircle(sx, sy, dp(3.0f), p);
          }
        }
      }
      @Override public void setAlpha(int a) { p.setAlpha(a); }
      @Override public void setColorFilter(android.graphics.ColorFilter cf) { p.setColorFilter(cf); }
      @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
    };
  }

  void syncWeatherIconKind(String s) {
    if (winterIconView != null) {
      winterIconView.setBackground(null);
      winterIconView.setPadding(0, 0, 0, 0);
      winterIconView.setImageDrawable(resolve3dWeatherDrawable(s));
      winterIconView.invalidate();
    }
  }

  void syncWeatherFxFromLabel(CharSequence label) {
    String s = label == null ? "" : label.toString().toLowerCase(java.util.Locale.ROOT);
    syncWeatherIconKind(s);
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
    roadView.bringToFront();
    if (carImg != null) carImg.bringToFront();
  }
"""
    src = re.sub(
        r"\n  android\.graphics\.drawable\.Drawable resolve3dWeatherDrawable\(String s\) \{[\s\S]*?\n  \}\n",
        "\n",
        src,
        count=1,
    )
    src = re.sub(
        r"\n  android\.graphics\.drawable\.Drawable createWeatherBadgeDrawable\(final String s\) \{[\s\S]*?\n    \};\n  \}\n",
        "\n",
        src,
        count=1,
    )
    src = re.sub(
        r"\n  void syncWeatherIconKind\(String s\) \{[\s\S]*?\n  \}\n",
        "\n",
        src,
        count=1,
    )
    src = re.sub(
        r"\n  void syncWeatherFxFromLabel\(CharSequence label\) \{[\s\S]*?\n  \}\n",
        "\n",
        src,
        count=1,
    )
    src = insert_into_home_class(src, hook_helper)

    if "syncWeatherFxFromLabel(" not in src:
        lines = src.splitlines(keepends=True)
        out = []
        for line in lines:
            out.append(line)
            if "wSub.setText(" in line or "wSub.append(" in line:
                indent = re.match(r"^[ \t]*", line).group(0)
                out.append(f"{indent}syncWeatherFxFromLabel(wSub != null ? wSub.getText() : null);\n")
        src = "".join(out)
    return src


def inject_trip_reset_hooks(src: str) -> str:
    if "confirmResetTripStats(" in src:
        return src

    reset_helper = """
  void confirmResetTripStats() {
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(R.string.vehicle_data)
        .setMessage("Yolculuk, sürüş ve en yüksek hız verileri sıfırlansın mı?")
        .setPositiveButton(R.string.save, (dlg, which) -> {
          try {
            java.lang.reflect.Field fTrip = Home.class.getDeclaredField("tripDist");
            fTrip.setAccessible(true);
            if (fTrip.getType() == double.class) fTrip.setDouble(this, 0.0);
            else if (fTrip.getType() == float.class) fTrip.setFloat(this, 0f);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Field fTripM = Home.class.getDeclaredField("tripMeters");
            fTripM.setAccessible(true);
            if (fTripM.getType() == double.class) fTripM.setDouble(this, 0.0);
            else if (fTripM.getType() == float.class) fTripM.setFloat(this, 0f);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Field fMax = Home.class.getDeclaredField("maxSpeedMps");
            fMax.setAccessible(true);
            if (fMax.getType() == float.class) fMax.setFloat(this, 0f);
            else if (fMax.getType() == double.class) fMax.setDouble(this, 0.0);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Field fTop = Home.class.getDeclaredField("topSpeedMps");
            fTop.setAccessible(true);
            if (fTop.getType() == float.class) fTop.setFloat(this, 0f);
            else if (fTop.getType() == double.class) fTop.setDouble(this, 0.0);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Field fStart = Home.class.getDeclaredField("tripStartMs");
            fStart.setAccessible(true);
            if (fStart.getType() == long.class) fStart.setLong(this, System.currentTimeMillis());
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Field fDrive = Home.class.getDeclaredField("driveMs");
            fDrive.setAccessible(true);
            if (fDrive.getType() == long.class) fDrive.setLong(this, 0L);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Field fMove = Home.class.getDeclaredField("movingMs");
            fMove.setAccessible(true);
            if (fMove.getType() == long.class) fMove.setLong(this, 0L);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Method mShow = Home.class.getDeclaredMethod("showTrip");
            mShow.setAccessible(true);
            mShow.invoke(this);
          } catch (Exception ignored) {}
          try {
            java.lang.reflect.Method mSpd = Home.class.getDeclaredMethod("showSpeed");
            mSpd.setAccessible(true);
            mSpd.invoke(this);
          } catch (Exception ignored) {}
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();
  }

  View buildResetTripBtn() {
    TextView btn = new TextView(this);
    btn.setText("↺ Sıfırla");
    btn.setTextColor(0xFFFFFFFF);
    btn.setTextSize(14);
    btn.setTypeface(btn.getTypeface(), android.graphics.Typeface.BOLD);
    btn.setGravity(Gravity.CENTER);
    btn.setMinHeight(dp(48));
    btn.setPadding(dp(14), dp(8), dp(14), dp(8));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0x88334155);
    bg.setCornerRadius(dp(14));
    btn.setBackground(bg);
    press(btn);
    btn.setOnClickListener(v -> confirmResetTripStats());
    return btn;
  }

  void bindTripRowReset(View child) {
    if (child == null) return;
    child.setOnLongClickListener(v -> { confirmResetTripStats(); return true; });
    if (child.getParent() instanceof android.view.ViewGroup) {
      android.view.ViewGroup row = (android.view.ViewGroup) child.getParent();
      row.setOnLongClickListener(v -> { confirmResetTripStats(); return true; });
      for (int i = 0; i < row.getChildCount(); i++) {
        if ("reset_trip_btn".equals(row.getChildAt(i).getTag())) return;
      }
      View b = buildResetTripBtn();
      b.setTag("reset_trip_btn");
      if (row instanceof LinearLayout) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-2, -2);
        lp.leftMargin = dp(8);
        row.addView(b, lp);
      } else {
        row.addView(b);
      }
    }
  }
"""
    src = insert_into_home_class(src, reset_helper)

    lines = src.splitlines(keepends=True)
    out = []
    attached = False
    for line in lines:
        out.append(line)
        if not attached and "addView(" in line and any(k in line for k in ("top_speed", "trip", "driving", "total", "stat", "km", "min")):
            m = re.match(r"^([ \t]*)([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*addView\s*\(\s*([^,;\)]+)", line)
            if m:
                indent, _parent, child_expr = m.group(1), m.group(2), m.group(3).strip()
                out.append(f"{indent}bindTripRowReset({child_expr});\n")
                attached = True
    return "".join(out)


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

  GeoPoint getSavedHomePoint() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    if (!sp.getBoolean("home_saved", false)) return null;
    try {
      double lat = Double.parseDouble(sp.getString("home_lat", "0"));
      double lon = Double.parseDouble(sp.getString("home_lon", "0"));
      if (Math.abs(lat) < 0.0001 && Math.abs(lon) < 0.0001) return null;
      return new GeoPoint(lat, lon);
    } catch (Exception ignored) {
      return null;
    }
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
        if (val != null && !val.toString().trim().isEmpty()) {
          return val.toString().trim();
        }
      } catch (Exception ignored) {}
    }
    return "Evim";
  }

  void saveHomeLocation(GeoPoint pt, String label) {
    if (pt == null) return;
    String clean = (label == null || label.trim().isEmpty()) ? "Evim" : label.trim();
    getSharedPreferences("home", MODE_PRIVATE).edit()
        .putBoolean("home_saved", true)
        .putString("home_lat", String.valueOf(pt.getLatitude()))
        .putString("home_lon", String.valueOf(pt.getLongitude()))
        .putString("home_label", clean)
        .apply();
    Toast.makeText(this, "Evim kaydedildi: " + clean, Toast.LENGTH_SHORT).show();
  }

  void saveCurrentLocationAsHome() {
    GeoPoint pt = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (pt == null) {
      Toast.makeText(this, "Konum henüz alınamadı", Toast.LENGTH_SHORT).show();
      return;
    }
    String street = resolveCurrentStreetOrDefault();
    saveHomeLocation(pt, street);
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
    lastNavSpoken = msg;
    lastNavVoiceMs = now;
    ensureNavTts();
    if (navTts != null && navTtsReady) {
      try {
        navTts.speak(msg, android.speech.tts.TextToSpeech.QUEUE_FLUSH, null, "nav_step");
      } catch (Exception ignored) {}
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
    navBannerTv.setTextColor(0xFFFFFFFF);
    navBannerTv.setTextSize(16);
    navBannerTv.setTypeface(navBannerTv.getTypeface(), android.graphics.Typeface.BOLD);
    navBannerTv.setPadding(dp(20), dp(12), dp(20), dp(12));
    navBannerTv.setVisibility(View.GONE);
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xE60F172A);
    bg.setCornerRadius(dp(16));
    bg.setStroke(dp(1), 0xFF38BDF8);
    navBannerTv.setBackground(bg);
    navBannerTv.setElevation(dp(8));
    FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-2, -2);
    lp.gravity = Gravity.TOP | Gravity.CENTER_HORIZONTAL;
    lp.topMargin = dp(12);
    parent.addView(navBannerTv, lp);
    navBannerTv.setOnClickListener(v -> {
      if (!navSteps.isEmpty() && navStepIdx < navSteps.size()) {
        speakNav(navSteps.get(navStepIdx).instruction, true);
      }
    });
    navBannerTv.setOnLongClickListener(v -> {
      clearNavRoute();
      Toast.makeText(this, "Rota kapatıldı", Toast.LENGTH_SHORT).show();
      return true;
    });
  }

  void updateLiveNavGuidance() {
    if (navSteps.isEmpty() || navTargetPt == null) return;
    ensureNavBanner();
    GeoPoint cur = lastLoc != null ? new GeoPoint(lastLoc)
        : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : null);
    if (cur == null) return;
    while (navStepIdx < navSteps.size() - 1) {
      double d = cur.distanceToAsDouble(navSteps.get(navStepIdx).loc);
      if (d < 28.0) {
        navStepIdx++;
      } else {
        break;
      }
    }
    NavStep step = navSteps.get(Math.min(navStepIdx, navSteps.size() - 1));
    double distM = cur.distanceToAsDouble(step.loc);
    double remKm = cur.distanceToAsDouble(navTargetPt) / 1000.0;
    String distStr = distM >= 1000 ? String.format(java.util.Locale.getDefault(), "%.1f km", distM / 1000.0)
        : String.format(java.util.Locale.getDefault(), "%.0f m", Math.max(10.0, distM));
    if (navBannerTv != null) {
      navBannerTv.setVisibility(View.VISIBLE);
      navBannerTv.setText(String.format(java.util.Locale.getDefault(),
          "%s • %s sonra  |  Hedef: %.1f km", step.instruction, distStr, remKm));
    }
    if (distM < 130.0 && !step.announcedNear) {
      step.announcedNear = true;
      String spoken = (distM > 25.0 ? (Math.round(distM / 10.0) * 10) + " metre sonra " : "") + step.instruction;
      speakNav(spoken, false);
    }
    if (cur.distanceToAsDouble(navTargetPt) < 35.0) {
      speakNav("Hedefe ulaştınız", true);
      clearNavRoute();
    }
  }

  void clearNavRoute() {
    navTargetPt = null;
    navTargetLabel = "";
    navSteps.clear();
    navStepIdx = 0;
    if (map != null && navRouteLine != null) {
      map.getOverlays().remove(navRouteLine);
      navRouteLine = null;
      map.invalidate();
    }
    if (navBannerTv != null) {
      navBannerTv.setVisibility(View.GONE);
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
    start(Intent.createChooser(base, "Navigasyon Seç"));
  }

  void startVoicePlaceInput(final EditText targetEdit) {
    activeNavInput = targetEdit;
    try {
      Intent intent = new Intent(android.speech.RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE_MODEL,
          android.speech.RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_LANGUAGE, "tr-TR");
      intent.putExtra(android.speech.RecognizerIntent.EXTRA_PROMPT, "Nereye gitmek istiyorsun?");
      startActivityForResult(intent, 9401);
    } catch (Exception e) {
      Toast.makeText(this, "Sesli arama bu cihazda bulunamadı", Toast.LENGTH_SHORT).show();
    }
  }

  java.util.List<PlaceCandidate> searchPlacesNominatim(String query, GeoPoint refPt) {
    java.util.List<PlaceCandidate> out = new java.util.ArrayList<>();
    try {
      String bias = "";
      if (refPt != null) {
        double dLat = 0.75, dLon = 0.95;
        bias = String.format(java.util.Locale.US, "&viewbox=%.4f,%.4f,%.4f,%.4f",
            refPt.getLongitude() - dLon, refPt.getLatitude() + dLat,
            refPt.getLongitude() + dLon, refPt.getLatitude() - dLat);
      }
      String u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&addressdetails=1&accept-language=tr"
          + bias + "&q=" + java.net.URLEncoder.encode(query, "UTF-8");
      java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection();
      c.setRequestProperty("User-Agent", USER_AGENT);
      c.setConnectTimeout(7000);
      c.setReadTimeout(7000);
      String body;
      try (InputStream in = c.getInputStream(); Scanner sc = new Scanner(in, "UTF-8").useDelimiter("\\\\A")) {
        body = sc.hasNext() ? sc.next() : "[]";
      }
      org.json.JSONArray arr = new org.json.JSONArray(body);
      for (int i = 0; i < arr.length(); i++) {
        JSONObject o = arr.getJSONObject(i);
        double lat = o.getDouble("lat");
        double lon = o.getDouble("lon");
        GeoPoint gp = new GeoPoint(lat, lon);
        String disp = o.optString("display_name", query);
        String[] parts = disp.split(",");
        String title = parts.length > 0 ? parts[0].trim() : query;
        StringBuilder sub = new StringBuilder();
        for (int p = 1; p < Math.min(parts.length, 4); p++) {
          if (sub.length() > 0) sub.append(", ");
          sub.append(parts[p].trim());
        }
        String lowerAll = disp.toLowerCase(java.util.Locale.ROOT);
        double distKm = refPt != null ? (refPt.distanceToAsDouble(gp) / 1000.0) : 999.0;
        double score = -distKm;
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
      double distKm = 0;
      double durMin = 0;
      try {
        String urlStr = String.format(java.util.Locale.US,
            "https://router.project-osrm.org/route/v1/driving/%.6f,%.6f;%.6f,%.6f?overview=full&geometries=geojson&steps=true",
            fromPt.getLongitude(), fromPt.getLatitude(), toPt.getLongitude(), toPt.getLatitude());
        java.net.HttpURLConnection conn = (java.net.HttpURLConnection) new java.net.URL(urlStr).openConnection();
        conn.setRequestProperty("User-Agent", USER_AGENT);
        conn.setConnectTimeout(7500);
        conn.setReadTimeout(7500);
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
          org.json.JSONArray legs = r0.optJSONArray("legs");
          if (legs != null && legs.length() > 0) {
            org.json.JSONArray stArr = legs.getJSONObject(0).optJSONArray("steps");
            if (stArr != null) {
              for (int s = 0; s < stArr.length(); s++) {
                JSONObject st = stArr.getJSONObject(s);
                JSONObject man = st.optJSONObject("maneuver");
                String mType = man != null ? man.optString("type", "") : "";
                String mMod = man != null ? man.optString("modifier", "") : "";
                String road = st.optString("name", "");
                double sDist = st.optDouble("distance", 0.0);
                GeoPoint sPt = toPt;
                org.json.JSONArray locArr = man != null ? man.optJSONArray("location") : null;
                if (locArr != null && locArr.length() >= 2) {
                  sPt = new GeoPoint(locArr.getDouble(1), locArr.getDouble(0));
                }
                steps.add(new NavStep(sPt, translateManeuverTr(mType, mMod, road), sDist));
              }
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
        navSteps.clear();
        navSteps.addAll(steps);
        navStepIdx = 0;
        lastNavSpoken = "";
        if (navRouteLine != null) map.getOverlays().remove(navRouteLine);
        navRouteLine = new org.osmdroid.views.overlay.Polyline();
        navRouteLine.setPoints(pts);
        navRouteLine.getOutlinePaint().setColor(0xFF38BDF8);
        navRouteLine.getOutlinePaint().setStrokeWidth(dp(7f));
        map.getOverlays().add(navRouteLine);
        following = false;
        map.zoomToBoundingBox(org.osmdroid.util.BoundingBox.fromGeoPoints(pts), true, dp(60));
        map.invalidate();
        updateLiveNavGuidance();
        String firstInst = !navSteps.isEmpty() ? navSteps.get(0).instruction : "";
        speakNav(label + " rotası hazır. " + firstInst, true);
        Toast.makeText(this,
            String.format(java.util.Locale.getDefault(), "%s • %.1f km • %.0f dk", label, fDist, fDur),
            Toast.LENGTH_LONG).show();
      });
    }).start();
  }

  void showCandidatePicker(final String rawQuery, final GeoPoint startPt, final java.util.List<PlaceCandidate> items) {
    String[] labels = new String[items.size()];
    for (int i = 0; i < items.size(); i++) {
      PlaceCandidate c = items.get(i);
      double km = c.pt.distanceToAsDouble(startPt) / 1000.0;
      String extra = c.subtitle.isEmpty() ? "" : (" (" + c.subtitle + ")");
      labels[i] = String.format(java.util.Locale.getDefault(), "%s%s • %.0f km", c.title, extra, km);
    }
    AlertDialog pickDlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Önerilen Yerler: " + rawQuery)
        .setItems(labels, (dlg, which) -> {
          PlaceCandidate chosen = items.get(which);
          navTargetPt = chosen.pt;
          navTargetLabel = chosen.title;
          fetchAndDrawOsrmRoute(startPt, chosen.pt, chosen.title);
        })
        .setPositiveButton("İlkini Evim Yap", (dlg, which) -> {
          PlaceCandidate first = items.get(0);
          saveHomeLocation(first.pt, first.title);
        })
        .setNeutralButton("Dış Navigasyon", (dlg, which) -> openExternalNav(rawQuery, null))
        .setNegativeButton(R.string.cancel, null)
        .create();
    pickDlg.setOnDismissListener(x -> immersive());
    pickDlg.show();
    if (pickDlg.getWindow() != null) {
      int w = (int) (getResources().getDisplayMetrics().widthPixels * 0.72f);
      pickDlg.getWindow().setLayout(w, android.view.WindowManager.LayoutParams.WRAP_CONTENT);
    }
    if (pickDlg.getListView() != null) {
      pickDlg.getListView().setDividerHeight(dp(10));
      pickDlg.getListView().setPadding(dp(14), dp(10), dp(14), dp(10));
    }
  }

  TextView makeNavChipBtn(String label, int bgColor, View.OnClickListener onClick) {
    TextView tv = new TextView(this);
    tv.setText(label);
    tv.setTextColor(0xFFFFFFFF);
    tv.setTextSize(17);
    tv.setTypeface(tv.getTypeface(), android.graphics.Typeface.BOLD);
    tv.setGravity(Gravity.CENTER);
    tv.setMinHeight(dp(64));
    tv.setPadding(dp(16), dp(14), dp(16), dp(14));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(bgColor);
    bg.setCornerRadius(dp(18));
    tv.setBackground(bg);
    press(tv);
    tv.setOnClickListener(onClick);
    return tv;
  }

  void openWhereToDialog() {
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    android.widget.ScrollView scroller = new android.widget.ScrollView(this);
    scroller.setFillViewport(true);

    LinearLayout box = new LinearLayout(this);
    box.setOrientation(LinearLayout.VERTICAL);
    box.setPadding(dp(26), dp(20), dp(26), dp(18));
    scroller.addView(box, new android.widget.FrameLayout.LayoutParams(-1, -2));

    LinearLayout row = new LinearLayout(this);
    row.setOrientation(LinearLayout.HORIZONTAL);
    row.setGravity(Gravity.CENTER_VERTICAL);
    final EditText input = new EditText(this);
    input.setSingleLine(true);
    input.setTextSize(20);
    input.setMinHeight(dp(66));
    input.setPadding(dp(16), dp(12), dp(16), dp(12));
    input.setHint("Yer ara veya adres gir...");
    input.setText(sp.getString("last_nav_query", ""));
    row.addView(input, new LinearLayout.LayoutParams(0, -2, 1));

    TextView micBtn = makeNavChipBtn("🎤 Sesle", 0xFF1E293B, v -> startVoicePlaceInput(input));
    LinearLayout.LayoutParams micLp = new LinearLayout.LayoutParams(-2, dp(66));
    micLp.leftMargin = dp(12);
    row.addView(micBtn, micLp);
    box.addView(row, new LinearLayout.LayoutParams(-1, -2));

    final AlertDialog[] dlgRef = new AlertDialog[1];

    GeoPoint savedHome = getSavedHomePoint();
    String homeBtnTitle = savedHome != null ? ("🏠 Evim (" + getSavedHomeLabel() + ")") : "🏠 Evim (Kayıtlı Değil)";
    TextView goHomeBtn = makeNavChipBtn(homeBtnTitle, savedHome != null ? 0xFF0369A1 : 0xFF334155, v -> {
      GeoPoint hp = getSavedHomePoint();
      if (hp == null) {
        Toast.makeText(this, "Önce 'Burayı Evim Yap' veya 'Yazılanı Evim Yap' ile konum kaydet", Toast.LENGTH_LONG).show();
        return;
      }
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
          : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      navTargetPt = hp;
      navTargetLabel = getSavedHomeLabel();
      fetchAndDrawOsrmRoute(startPt, hp, navTargetLabel);
    });
    LinearLayout.LayoutParams ghLp = new LinearLayout.LayoutParams(-1, dp(66));
    ghLp.topMargin = dp(14);
    box.addView(goHomeBtn, ghLp);

    LinearLayout homeSetRow = new LinearLayout(this);
    homeSetRow.setOrientation(LinearLayout.HORIZONTAL);
    homeSetRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams hsLp = new LinearLayout.LayoutParams(-1, -2);
    hsLp.topMargin = dp(12);

    TextView setHereHomeBtn = makeNavChipBtn("📍 Burayı Evim Yap", 0xFF065F46, v -> {
      saveCurrentLocationAsHome();
      goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")");
    });
    homeSetRow.addView(setHereHomeBtn, new LinearLayout.LayoutParams(0, dp(64), 1));

    TextView setQueryHomeBtn = makeNavChipBtn("⭐ Yazılanı Evim Yap", 0xFF7C2D12, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) {
        Toast.makeText(this, "Önce kutuya ev adresini yaz veya sesle söyle", Toast.LENGTH_SHORT).show();
        return;
      }
      sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
          : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) {
            Toast.makeText(this, "Adres bulunamadı", Toast.LENGTH_SHORT).show();
            return;
          }
          PlaceCandidate first = cands.get(0);
          saveHomeLocation(first.pt, first.title);
          goHomeBtn.setText("🏠 Evim (" + getSavedHomeLabel() + ")");
        });
      }).start();
    });
    LinearLayout.LayoutParams sqLp = new LinearLayout.LayoutParams(0, dp(64), 1);
    sqLp.leftMargin = dp(12);
    homeSetRow.addView(setQueryHomeBtn, sqLp);
    box.addView(homeSetRow, hsLp);

    LinearLayout actionRow = new LinearLayout(this);
    actionRow.setOrientation(LinearLayout.HORIZONTAL);
    actionRow.setGravity(Gravity.CENTER_VERTICAL);
    LinearLayout.LayoutParams arLp = new LinearLayout.LayoutParams(-1, -2);
    arLp.topMargin = dp(14);

    TextView searchBtn = makeNavChipBtn("🔍 Ara / Öneriler", 0xFF2563EB, v -> {
      final String q = input.getText().toString().trim();
      if (q.isEmpty()) return;
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      sp.edit().putString("last_nav_query", q).apply();
      final GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
          : new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude());
      new Thread(() -> {
        final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(q, startPt);
        ui.post(() -> {
          if (cands.isEmpty()) {
            Toast.makeText(this, "İnternet yok veya yer bulunamadı; dış navigasyon açılıyor.", Toast.LENGTH_SHORT).show();
            openExternalNav(q, null);
            return;
          }
          if (cands.size() == 1) {
            PlaceCandidate only = cands.get(0);
            navTargetPt = only.pt;
            navTargetLabel = only.title;
            fetchAndDrawOsrmRoute(startPt, only.pt, only.title);
          } else {
            showCandidatePicker(q, startPt, cands);
          }
        });
      }).start();
    });
    actionRow.addView(searchBtn, new LinearLayout.LayoutParams(0, dp(66), 1.25f));

    TextView extBtn = makeNavChipBtn("🧭 Dış Nav", 0xFF334155, v -> {
      String q = input.getText().toString().trim();
      if (dlgRef[0] != null) dlgRef[0].dismiss();
      sp.edit().putString("last_nav_query", q).apply();
      openExternalNav(q, navTargetPt);
    });
    LinearLayout.LayoutParams extLp = new LinearLayout.LayoutParams(0, dp(66), 0.95f);
    extLp.leftMargin = dp(10);
    actionRow.addView(extBtn, extLp);

    TextView closeOrClearBtn = makeNavChipBtn(
        navRouteLine != null ? "🗑 Temizle" : "✕ Kapat",
        navRouteLine != null ? 0xFF991B1B : 0xFF475569,
        v -> {
          if (navRouteLine != null) clearNavRoute();
          if (dlgRef[0] != null) dlgRef[0].dismiss();
        });
    LinearLayout.LayoutParams clLp = new LinearLayout.LayoutParams(0, dp(66), 0.9f);
    clLp.leftMargin = dp(10);
    actionRow.addView(closeOrClearBtn, clLp);

    box.addView(actionRow, arLp);

    AlertDialog dlg = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle("Nereye Gitmek İstiyorsun?")
        .setView(scroller)
        .create();
    dlgRef[0] = dlg;
    dlg.setOnDismissListener(x -> immersive());
    dlg.show();
    if (dlg.getWindow() != null) {
      int w = (int) (getResources().getDisplayMetrics().widthPixels * 0.76f);
      dlg.getWindow().setLayout(w, android.view.WindowManager.LayoutParams.WRAP_CONTENT);
      dlg.getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
    }
  }
"""
        src = insert_into_home_class(src, nav_block)

    if "9401" not in src and "protected void onDestroy()" in src:
        act_hooks = """
  @Override
  protected void onActivityResult(int requestCode, int resultCode, Intent data) {
    super.onActivityResult(requestCode, resultCode, data);
    if (requestCode == 9401 && resultCode == RESULT_OK && data != null) {
      java.util.ArrayList<String> res = data.getStringArrayListExtra(android.speech.RecognizerIntent.EXTRA_RESULTS);
      if (res != null && !res.isEmpty()) {
        String spoken = res.get(0);
        if (activeNavInput != null) {
          activeNavInput.setText(spoken);
          activeNavInput.setSelection(spoken.length());
        }
        getSharedPreferences("home", MODE_PRIVATE).edit().putString("last_nav_query", spoken).apply();
        GeoPoint startPt = lastLoc != null ? new GeoPoint(lastLoc)
            : (map != null ? new GeoPoint(map.getMapCenter().getLatitude(), map.getMapCenter().getLongitude()) : new GeoPoint(39.908, 30.004));
        new Thread(() -> {
          final java.util.List<PlaceCandidate> cands = searchPlacesNominatim(spoken, startPt);
          ui.post(() -> {
            if (cands.isEmpty()) {
              openExternalNav(spoken, null);
            } else if (cands.size() == 1) {
              PlaceCandidate only = cands.get(0);
              navTargetPt = only.pt;
              navTargetLabel = only.title;
              fetchAndDrawOsrmRoute(startPt, only.pt, only.title);
            } else {
              showCandidatePicker(spoken, startPt, cands);
            }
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


def patch_home_java():
    home_files = [p for p in ROOT.rglob("Home.java") if "build" not in p.parts]
    for hf in home_files:
        src = hf.read_text(encoding="utf-8", errors="ignore")

        road_motion = """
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
    final float[] px = new float[60];
    final float[] py = new float[60];
    final float[] pSpeed = new float[60];
    final float[] pSize = new float[60];
    final float[] pPhase = new float[60];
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

      rainPaint.setColor(0xE07DD3FC);
      rainPaint.setStyle(Paint.Style.STROKE);
      rainPaint.setStrokeCap(Paint.Cap.ROUND);

      snowPaint.setColor(0xF0FFFFFF);
      snowPaint.setStyle(Paint.Style.FILL);

      fogPaint.setStyle(Paint.Style.FILL);

      for (int i = 0; i < px.length; i++) {
        px[i] = rng.nextFloat();
        py[i] = rng.nextFloat();
        pSpeed[i] = 0.75f + rng.nextFloat() * 0.85f;
        pSize[i] = 0.75f + rng.nextFloat() * 0.75f;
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
      postInvalidateOnAnimation();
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
        rainPaint.setStrokeWidth(dp(2.4f));
        float tilt = dp(5.5f) + Math.min(dp(6f), speedMps * 0.35f);
        int count = 46;
        for (int i = 0; i < count; i++) {
          float x = px[i] * w;
          float y = py[i] * h;
          float len = dp(18f) * pSize[i];
          cv.drawLine(x, y, x - tilt, y + len, rainPaint);
          py[i] += dt * (1.15f + pSpeed[i] * 0.95f);
          px[i] -= dt * (0.06f + speedMps * 0.004f);
          if (py[i] > 1.05f) {
            py[i] = -0.05f;
            px[i] = rng.nextFloat();
          }
          if (px[i] < -0.05f) px[i] = 1.05f;
        }
      } else if (weatherMode == FX_SNOW) {
        int count = 34;
        for (int i = 0; i < count; i++) {
          pPhase[i] += dt * (1.8f + pSpeed[i]);
          float sway = (float) Math.sin(pPhase[i]) * dp(9f);
          float x = px[i] * w + sway;
          float y = py[i] * h;
          cv.drawCircle(x, y, dp(2.8f) * pSize[i], snowPaint);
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
        if "class RoadMotionView" not in src:
            src = insert_into_home_class(src, road_motion)
        else:
            src = re.sub(
                r"\n  class RoadMotionView extends View \{[\s\S]*?\n  \}\n",
                "\n" + road_motion.split("  class RoadMotionView extends View {")[1][:-2] + "\n",
                src,
                count=1,
            )

        if "stage.addView(roadView" not in src:
            src = re.sub(
                r"([ \t]*)stage\.addView\(\s*carImg\b([^\n]*\);)",
                r"\1stage.addView(carImg\2\n\1carImg.setTranslationY(dp(44));\n\1roadView = new RoadMotionView(this);\n\1stage.addView(roadView, new FrameLayout.LayoutParams(-1, -1));",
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

        winter_widget_method = """
  ImageView winterIconView;

  View buildWinterWidget() {
    LinearLayout card = new LinearLayout(this);
    card.setOrientation(LinearLayout.HORIZONTAL);
    card.setGravity(Gravity.CENTER_VERTICAL);
    card.setPadding(dp(14), dp(10), dp(18), dp(10));
    GradientDrawable bg = new GradientDrawable();
    bg.setColor(0xFF831843);
    bg.setCornerRadius(dp(22));
    card.setBackground(bg);

    winterIconView = new ImageView(this);
    winterIconView.setScaleType(ImageView.ScaleType.FIT_XY);
    winterIconView.setImageDrawable(resolve3dWeatherDrawable(""));
    card.addView(winterIconView, new LinearLayout.LayoutParams(dp(84), dp(74)));

    LinearLayout texts = new LinearLayout(this);
    texts.setOrientation(LinearLayout.VERTICAL);
    texts.setPadding(dp(12), 0, dp(8), 0);
    wSub = text(20, TXT, "sans-serif-black");
    wSub.setText(R.string.weather_searching);
    texts.addView(wSub);
    TextView winterSub = text(14, 0xFFFBBF24, "sans-serif-medium");
    winterSub.setText("Kış Lastiği Uyarısı • 15 Kasım - 15 Nisan arası kış lastiği zorunludur");
    texts.addView(winterSub);
    card.addView(texts, new LinearLayout.LayoutParams(0, -2, 1));

    wVal = text(30, TXT, "sans-serif-black");
    wVal.setText("--°");
    card.addView(wVal, new LinearLayout.LayoutParams(-2, -2));

    card.setOnClickListener(v -> {
      lastWeatherAt = 0;
      maybeWeather();
    });
    return card;
  }
"""
        if "View buildWinterWidget()" not in src:
            src = insert_into_home_class(src, winter_widget_method)
            src = src.replace(
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(170)));",
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(136)));\n    LinearLayout.LayoutParams wlp = new LinearLayout.LayoutParams(-1, dp(138));\n    wlp.topMargin = dp(10);\n    right.addView(buildWinterWidget(), wlp);",
                1,
            )
        else:
            src = re.sub(
                r"right\.addView\(quick,\s*new LinearLayout\.LayoutParams\(-1,\s*dp\(\d+\)\)\);",
                "right.addView(quick, new LinearLayout.LayoutParams(-1, dp(136)));",
                src,
            )
            src = re.sub(
                r"new LinearLayout\.LayoutParams\(-1,\s*dp\((84|118|130|136)\)\)",
                "new LinearLayout.LayoutParams(-1, dp(138))",
                src,
            )

        plus_tile_helper = """
  ImageView quickPlusIv;

  void refreshQuickPlus() {
    if (quickPlusIv == null) return;
    android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
    String pkg = sp.getString("quick_app_pkg", null);
    String act = sp.getString("quick_app_act", null);
    Intent i = pkg != null ? launchIntent(pkg, act) : null;
    if (i != null) {
      try {
        quickPlusIv.setPadding(dp(10), dp(10), dp(10), dp(10));
        Drawable appIc = getPackageManager().getApplicationIcon(pkg);
        quickPlusIv.setImageDrawable(appIc);
        return;
      } catch (Exception ignored) {}
    }
    quickPlusIv.setPadding(dp(14), dp(14), dp(14), dp(14));
    quickPlusIv.setImageDrawable(new Plus());
  }

  void pickQuickApp() {
    PackageManager pm = getPackageManager();
    List<ResolveInfo> all = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
    final List<ResolveInfo> apps = new ArrayList<>();
    for (ResolveInfo r : all) if (!r.activityInfo.packageName.equals(getPackageName())) apps.add(r);
    final List<String> names = new ArrayList<>();
    for (ResolveInfo r : apps) names.add(String.valueOf(r.loadLabel(pm)));
    final List<Integer> idx = new ArrayList<>();
    for (int i = 0; i < apps.size(); i++) idx.add(i);
    Collections.sort(idx, (a, b) -> names.get(a).compareToIgnoreCase(names.get(b)));
    String[] labels = new String[idx.size()];
    for (int i = 0; i < idx.size(); i++) labels[i] = names.get(idx.get(i));
    AlertDialog d = new AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
        .setTitle(R.string.choose_shortcut_app)
        .setItems(labels, (dlg, which) -> {
          ResolveInfo r = apps.get(idx.get(which));
          getSharedPreferences("home", MODE_PRIVATE).edit()
              .putString("quick_app_pkg", r.activityInfo.packageName)
              .putString("quick_app_act", r.activityInfo.name).apply();
          refreshQuickPlus();
          open(r.activityInfo.packageName, r.activityInfo.name);
        })
        .setNegativeButton(R.string.cancel, null)
        .create();
    d.setOnDismissListener(x -> immersive());
    d.show();
  }

  View buildQuickPlusTile() {
    LinearLayout q = new LinearLayout(this);
    q.setOrientation(LinearLayout.VERTICAL);
    q.setGravity(Gravity.CENTER);
    q.setPadding(dp(6), dp(4), dp(6), dp(6));
    quickPlusIv = new ImageView(this);
    quickPlusIv.setBackground(circleBg(0x33FFFFFF));
    quickPlusIv.setElevation(dp(6));
    refreshQuickPlus();
    q.addView(quickPlusIv, new LinearLayout.LayoutParams(dp(54), dp(54)));
    press(q);
    q.setOnClickListener(v -> {
      android.content.SharedPreferences sp = getSharedPreferences("home", MODE_PRIVATE);
      String pkg = sp.getString("quick_app_pkg", null);
      String act = sp.getString("quick_app_act", null);
      if (pkg == null || !open(pkg, act)) pickQuickApp();
    });
    q.setOnLongClickListener(v -> { pickQuickApp(); return true; });
    quick.addView(q, new LinearLayout.LayoutParams(0, -1, 1));
    return q;
  }
"""
        if "View buildQuickPlusTile()" not in src:
            src = insert_into_home_class(src, plus_tile_helper)
            src = replace_status_tile_block(src)

        src = fix_status_sublabels_layout(src)
        src = inject_weather_fx_hooks(src)
        src = inject_trip_reset_hooks(src)
        src = inject_hybrid_nav(src)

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
                new_txt = re.sub(rf"\bgetString\(\s*R\.string\.{re.escape(k)}\s*\)", f'"{escaped}"', new_txt)
                new_txt = re.sub(rf"\bR\.string\.{re.escape(k)}\b", f'"{escaped}"', new_txt)
        for eng, tr in PHRASE_REPLACEMENTS.items():
            eng_esc = re.escape(eng).replace(r"\ ", r"\s+")
            tr_esc = tr.replace("\\", "\\\\").replace('"', '\\"')
            new_txt = re.sub(rf'"{eng_esc}"', f'"{tr_esc}"', new_txt)
        if new_txt != txt:
            path.write_text(new_txt, encoding="utf-8")


def main():
    sync_3d_weather_assets()
    sync_car_assets()
    present_keys = patch_strings_xml()
    patch_home_java()
    patch_map_limits()
    patch_remaining_strings(present_keys)


if __name__ == "__main__":
    main()
