"""엽서 바탕의 풍경 종류 표 (D-157 보충 324) — 기상청 약 1 km 칸마다 장소 종류 하나.

공개할 수 있게 쓴 스크립트다 (ODbL 4.6 — 만든 방법 · 변수 · 추출 날짜를 함께 낸다). 사용자 자료 · 비밀값 · 개인 경로가 없다.

    python build_scene_table.py --pbf south-korea-latest.osm.pbf --dem-dir dem/ --out out/

자료 (받는 것은 한 번 — 근거는 이 폴더의 README):
  - OpenStreetMap: Geofabrik 의 South Korea 추출본 (.osm.pbf, ODbL 1.0) — 도시 · 강가(물가) · 바닷가 · 공원 · 숲 · 들
  - Copernicus WorldDEM-90 (GLO-90, Full Free & Open 라이선스) — 산 (칸 안의 높이 차 · 높이)

칸: 기상청 단기예보 5 km 칸 (람베르트 정각원추, nx 1~149 · ny 1~253)을 가로 · 세로 다섯으로 나눈 약 1 km 칸.
    칸 이름 "nx-ny-x-y" (x · y 0~4, 서쪽 · 남쪽부터) — 앱 (KmaGrid.FromWgs84Fine · WindTile)과 같은 계산.
    위치는 WGS84 → 옛 도쿄 측지계로 바꾼 뒤 투영한다 (기상청 표가 그 기준).

결과 (out/):
  - scene_table.bin: 칸마다 1 바이트 (아래 CLASSES 의 번호). 차례 = ((ny-1) * 149 + (nx-1)) * 25 + y * 5 + x
  - scene_table.json: 만든 날 · 추출본 날짜 · SHA-256 · 변수 · 종류마다 칸 수
  - scene_map.png: 한국 전체의 종류 그림 (칸 하나 = 점 하나) — 사람이 보는 판

판정 (칸 안의 몫 — 200 m 점 25 개로 잰다. 섞였거나 모자라면 기본):
  차례대로 처음 맞는 것: 바닷가 → 강가(물가) → 공원 → 도시 → 산 → 숲 → 들 → 기본. 값은 PARAMS.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import sys

import numpy as np

CLASSES = ["default", "city", "riverside", "seaside", "park", "forest", "mountain", "field"]
C = {name: i for i, name in enumerate(CLASSES)}

NX, NY, SUB = 149, 253, 5          # 기상청 칸 · 칸 안의 나눔 (약 1 km)
PIX = 5                             # 1 km 칸 안의 점 (가로 · 세로) → 약 200 m 점
W, H = NX * SUB * PIX, NY * SUB * PIX

PARAMS = {
    "coast_buffer_m": 150,          # 바닷가선 둘레 (이 안의 점이 바닷가 점)
    "seaside_share": 0.08,          # 바닷가 점 몫이 이만큼 넘으면 바닷가
    "water_buffer_m": 0,            # 물 (강 넓이 · 큰 호수) 모양의 둘레 — 선으로만 그린 냇물은 쓰지 않는다 (작은 내까지 모두 강가가 됨)
    "lake_min_km2": 0.1,            # 호수 · 저수지가 물가가 되는 가장 작은 넓이 (작은 연못 · 못은 뺀다)
    "riverside_share": 0.15,        # 물 (강 · 큰 호수) 점 몫
    "park_share": 0.30,             # 공원 점 몫
    "city_share": 0.25,             # 건물 · 시가지 땅쓰임 점 몫
    "building_pixel_share": 0.05,   # 200 m 점 안의 건물 넓이 몫이 이만큼이면 건물 점
    "mountain_relief_m": 200,       # 칸 안의 높이 차
    "mountain_mean_m": 250,         # 칸의 평균 높이
    "mountain_forest_share": 0.3,   # 산으로 볼 때 숲 몫 (높이 차가 크고 숲이 이만큼)
    "mountain_high_m": 800,         # 이만큼 높은 칸은 높이 차가 작아도 산 (한라산처럼 넓게 솟은 산 — PD 1170)
    "covered_km": 3,                # 높이만으로 산을 정하는 곳: OSM 자료가 있는 칸에서 이만큼 안
    "forest_share": 0.5,
    "field_share": 0.4,
}

# 기상청 람베르트 (KmaGrid.cs 와 같은 값)
RE_KM, GRID_KM, SLAT1, SLAT2, OLON, OLAT = 6371.00877, 5.0, 30.0, 60.0, 126.0, 38.0
XO, YO = 210 / GRID_KM, 675 / GRID_KM
DEG = math.pi / 180.0
_re = RE_KM / GRID_KM
_sn = math.log(math.cos(SLAT1 * DEG) / math.cos(SLAT2 * DEG)) / math.log(
    math.tan(math.pi * 0.25 + SLAT2 * DEG * 0.5) / math.tan(math.pi * 0.25 + SLAT1 * DEG * 0.5))
_sf = math.pow(math.tan(math.pi * 0.25 + SLAT1 * DEG * 0.5), _sn) * math.cos(SLAT1 * DEG) / _sn
_ro = _re * _sf / math.pow(math.tan(math.pi * 0.25 + OLAT * DEG * 0.5), _sn)


def wgs84_to_tokyo(lat, lon):
    """WGS84 → 옛 도쿄 측지계 (지구 중심 좌표 평행 이동 — KmaGrid.Wgs84ToTokyo 와 같다)"""
    def to_xyz(la, lo, a, f):
        e2 = f * (2 - f)
        la, lo = la * DEG, lo * DEG
        n = a / np.sqrt(1 - e2 * np.sin(la) ** 2)
        return n * np.cos(la) * np.cos(lo), n * np.cos(la) * np.sin(lo), n * (1 - e2) * np.sin(la)

    x, y, z = to_xyz(np.asarray(lat, float), np.asarray(lon, float), 6378137.0, 1 / 298.257223563)
    x, y, z = x + 147.0, y - 506.0, z - 687.0
    a, f = 6377397.155, 1 / 299.1528128
    e2 = f * (2 - f)
    lo = np.arctan2(y, x)
    p = np.sqrt(x * x + y * y)
    la = np.arctan2(z, p * (1 - e2))
    for _ in range(6):
        n = a / np.sqrt(1 - e2 * np.sin(la) ** 2)
        la = np.arctan2(z + e2 * n * np.sin(la), p)
    return la / DEG, lo / DEG


def to_pixels(lon, lat):
    """WGS84 경도 · 위도 → 표 점의 자리 (열, 행 — 행은 북쪽이 0)"""
    tla, tlo = wgs84_to_tokyo(lat, lon)
    ra = _re * _sf / np.power(np.tan(math.pi * 0.25 + tla * DEG * 0.5), _sn)
    theta = (tlo - OLON) * DEG * _sn
    gx = ra * np.sin(theta) + XO + 1.5          # 칸 번호 = floor(gx)
    gy = _ro - ra * np.cos(theta) + YO + 1.5
    col = (gx - 1.0) * SUB * PIX
    row = H - (gy - 1.0) * SUB * PIX            # 남쪽이 아래
    return col, row


def metres_to_pixels(m):
    return m / 1000.0 * PIX                     # 1 km = PIX 점 (근사)


def log(msg):
    print(datetime.datetime.now().strftime("%H:%M:%S"), msg, flush=True)


# ---------- OpenStreetMap 읽기 ----------

def read_osm(pbf, cache):
    """필요한 모양만 골라 점 자리로 바꿔 둔다 (cache 에 저장 — 다시 돌릴 때 건너뜀)"""
    if os.path.exists(cache):
        log("OSM: 저장해 둔 것 " + cache)
        return dict(np.load(cache, allow_pickle=True))
    import osmium
    import shapely.wkb
    from shapely.ops import transform

    def proj(x, y, z=None):
        c, r = to_pixels(np.asarray(x), np.asarray(y))
        return c, r

    bld = np.zeros((H, W), np.float32)   # 건물 넓이 (점마다 — 건물은 수가 많아 모양을 두지 않고 가운데 점에 넓이만 더한다)
    groups = {k: [] for k in ("urban", "park", "forest", "field", "water", "lake", "beach", "river_line", "coast_line")}
    wkbf = osmium.geom.WKBFactory()

    def area_km2(geom_px):
        km = 1.0 / PIX
        return geom_px.area * km * km

    class Handler(osmium.SimpleHandler):
        def area(self, a):
            t = a.tags
            kind = None
            if "building" in t:
                try:
                    g = transform(proj, shapely.wkb.loads(wkbf.create_multipolygon(a), hex=True))
                except Exception:
                    return
                c = g.centroid
                ci, ri = int(c.x), int(c.y)
                if 0 <= ci < W and 0 <= ri < H:
                    bld[ri, ci] += g.area
                return
            if t.get("landuse") in ("residential", "commercial", "retail", "industrial"):
                kind = "urban"
            elif t.get("leisure") in ("park", "garden"):
                kind = "park"
            elif t.get("landuse") == "forest" or t.get("natural") == "wood":
                kind = "forest"
            elif t.get("landuse") in ("farmland", "meadow", "orchard", "vineyard") or t.get("crop") == "rice":
                kind = "field"
            elif t.get("natural") == "water" or t.get("waterway") == "riverbank" or t.get("landuse") == "reservoir":
                w = t.get("water")
                kind = "water" if (w in ("river", "canal", "oxbow") or t.get("waterway") == "riverbank") else (
                    "lake" if w in (None, "lake", "reservoir", "lagoon") or t.get("landuse") == "reservoir" else None)
            elif t.get("natural") == "beach":
                kind = "beach"
            if kind is None:
                return
            try:
                g = transform(proj, shapely.wkb.loads(wkbf.create_multipolygon(a), hex=True))
            except Exception:
                return
            if kind == "lake":
                if area_km2(g) < PARAMS["lake_min_km2"]:
                    return
                kind = "water"
            groups[kind].append(g.wkb)

        def way(self, w):
            t = w.tags
            kind = "river_line" if t.get("waterway") == "river" else ("coast_line" if t.get("natural") == "coastline" else None)
            if kind is None:
                return
            try:
                g = transform(proj, shapely.wkb.loads(wkbf.create_linestring(w), hex=True))
            except Exception:
                return
            groups[kind].append(g.wkb)

    log("OSM: 읽는 중 (몇 분)")
    Handler().apply_file(pbf, locations=True, idx="flex_mem")
    out = {k: np.array(v, dtype=object) for k, v in groups.items()}
    out["building_area"] = bld
    np.savez(cache, **out)
    log("OSM: " + ", ".join("%s %d" % (k, len(v)) for k, v in out.items()))
    return out


def rasterize(wkbs, buffer_px=0.0):
    from rasterio.features import rasterize as rz
    import shapely.wkb
    shapes = []
    for b in wkbs:
        g = shapely.wkb.loads(bytes(b))
        if buffer_px > 0:
            g = g.buffer(buffer_px)
        shapes.append((g, 1))
    if not shapes:
        return np.zeros((H, W), np.uint8)
    return rz(shapes, out_shape=(H, W), fill=0, dtype="uint8", all_touched=buffer_px > 0)


def share(mask):
    """점 몫 → 1 km 칸마다의 몫 (행: 북쪽부터 · 열: 서쪽부터 · 칸 크기 PIX)"""
    m = mask.reshape(H // PIX, PIX, W // PIX, PIX).astype(np.float32)
    return m.mean(axis=(1, 3))


# ---------- 높이 ----------

def dem_stats(dem_dir, cache):
    """1 km 칸마다 높이의 평균 · 높이 차 (칸 안의 점 높이로)"""
    if os.path.exists(cache):
        log("DEM: 저장해 둔 것 " + cache)
        d = np.load(cache)
        return d["mean"], d["relief"]
    import rasterio
    rows, cols = H // PIX, W // PIX
    # 칸 하나에 점 4 x 4 개 (약 250 m) 의 위도 · 경도를 뒤 투영 대신 바둑판으로 찾는다: 높이 칸마다 점을 앞 투영해 1 km 칸에 모은다
    total = np.zeros((rows, cols), np.float64)
    count = np.zeros((rows, cols), np.int64)
    hi = np.full((rows, cols), -1e9)
    lo = np.full((rows, cols), 1e9)
    for name in sorted(os.listdir(dem_dir)):
        if not name.endswith(".tif"):
            continue
        with rasterio.open(os.path.join(dem_dir, name)) as src:
            z = src.read(1).astype(np.float32)
            step = 3                                     # 90 m 점을 셋씩 건너 (약 270 m)
            z = z[::step, ::step]
            hh, ww = z.shape
            jj, ii = np.meshgrid(np.arange(ww) * step + 0.5 * step, np.arange(hh) * step + 0.5 * step)
            lon, lat = src.transform * (jj, ii)
        col, row = to_pixels(lon.ravel(), lat.ravel())
        c = np.floor(col / PIX).astype(np.int64)
        r = np.floor(row / PIX).astype(np.int64)
        v = z.ravel()
        ok = (c >= 0) & (c < cols) & (r >= 0) & (r < rows) & (v > -100)
        c, r, v = c[ok], r[ok], v[ok]
        np.add.at(total, (r, c), v)
        np.add.at(count, (r, c), 1)
        np.maximum.at(hi, (r, c), v)
        np.minimum.at(lo, (r, c), v)
        log("DEM: " + name)
    mean = np.where(count > 0, total / np.maximum(count, 1), 0.0)
    relief = np.where(count > 0, hi - lo, 0.0)
    np.savez(cache, mean=mean, relief=relief)
    return mean, relief


# ---------- 판정 ----------

def spread(mask, n):
    """참인 칸에서 가로 · 세로 n 칸 안을 모두 참으로 (네모 넓히기)"""
    out = mask.copy()
    for axis in (0, 1):
        src = out.copy()
        for k in range(1, n + 1):
            out |= np.roll(src, k, axis) | np.roll(src, -k, axis)
    return out


def classify(osm, mean, relief):
    p = PARAMS
    log("점 그리기: 바닷가")
    sea = np.maximum(rasterize(osm["coast_line"], metres_to_pixels(p["coast_buffer_m"])), rasterize(osm["beach"]))
    log("점 그리기: 물가")
    water = rasterize(osm["water"], metres_to_pixels(p["water_buffer_m"]))
    log("점 그리기: 공원 · 도시 · 숲 · 들")
    park = rasterize(osm["park"])
    built = (osm["building_area"] >= PARAMS["building_pixel_share"]).astype(np.uint8)   # 점 넓이 (1) 에 대한 건물 넓이 몫
    city = np.maximum(built, rasterize(osm["urban"]))
    forest = rasterize(osm["forest"])
    field = rasterize(osm["field"])
    s = {k: share(v) for k, v in (("sea", sea), ("water", water), ("park", park), ("city", city), ("forest", forest), ("field", field))}
    out = np.full(s["sea"].shape, C["default"], np.uint8)
    todo = np.ones(out.shape, bool)

    def take(cond, cls):
        nonlocal todo
        hit = todo & cond
        out[hit] = C[cls]
        todo &= ~hit

    take(s["sea"] >= p["seaside_share"], "seaside")
    take(s["water"] >= p["riverside_share"], "riverside")
    take(s["park"] >= p["park_share"], "park")
    take(s["city"] >= p["city_share"], "city")
    # 높이만으로 산이 되는 것은 추출본 자료가 닿는 곳 (OSM 무엇이든 있는 칸에서 covered_km 안)만 — 추출본 밖 (북한 · 일본 섬)은 기본
    any_osm = (s["sea"] + s["water"] + s["park"] + s["city"] + s["forest"] + s["field"]) > 0
    covered = spread(any_osm, p["covered_km"])
    steep = (relief >= p["mountain_relief_m"]) & ((s["forest"] >= p["mountain_forest_share"]) | (mean >= p["mountain_mean_m"]))
    take((steep & (covered | (s["forest"] >= p["mountain_forest_share"]))) | ((mean >= p["mountain_high_m"]) & covered), "mountain")
    take(s["forest"] >= p["forest_share"], "forest")
    take(s["field"] >= p["field_share"], "field")
    return out   # 행: 북쪽부터 (1 km 칸), 열: 서쪽부터


def to_table(grid):
    """그림 차례 (북쪽부터) → 표 차례 ((ny-1) * 149 + (nx-1)) * 25 + y * 5 + x"""
    rows = grid.shape[0]
    table = np.zeros(NX * NY * SUB * SUB, np.uint8)
    for r in range(rows):
        gy_cell = rows - 1 - r                   # 남쪽부터의 1 km 줄
        ny, y = gy_cell // SUB + 1, gy_cell % SUB
        line = grid[r]
        for nx in range(1, NX + 1):
            base = ((ny - 1) * NX + (nx - 1)) * SUB * SUB + y * SUB
            table[base:base + SUB] = line[(nx - 1) * SUB:nx * SUB]
    return table


COLORS = {
    "default": (236, 232, 222), "city": (150, 150, 160), "riverside": (90, 160, 220), "seaside": (40, 90, 170),
    "park": (150, 210, 110), "forest": (40, 120, 60), "mountain": (140, 100, 70), "field": (225, 200, 110),
}


def save_map(grid, path):
    from PIL import Image
    rgb = np.zeros(grid.shape + (3,), np.uint8)
    for name, i in C.items():
        rgb[grid == i] = COLORS[name]
    Image.fromarray(rgb).save(path)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def pbf_timestamp(pbf):
    try:
        import osmium
        return osmium.io.Reader(pbf, osmium.osm.osm_entity_bits.NOTHING).header().get("osmosis_replication_timestamp")
    except Exception:
        return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--pbf", required=True)
    ap.add_argument("--dem-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    osm = read_osm(a.pbf, os.path.join(a.out, "cache_osm.npz"))
    mean, relief = dem_stats(a.dem_dir, os.path.join(a.out, "cache_dem.npz"))
    grid = classify(osm, mean, relief)
    np.save(os.path.join(a.out, "cache_grid.npy"), grid)
    table = to_table(grid)
    table_path = os.path.join(a.out, "scene_table.bin")
    table.tofile(table_path)
    save_map(grid, os.path.join(a.out, "scene_map.png"))
    counts = {name: int((table == i).sum()) for name, i in C.items()}
    meta = {
        "classes": CLASSES,
        "index": "((ny-1)*149 + (nx-1))*25 + y*5 + x  (x, y 0..4 from west, south)",
        "params": PARAMS,
        "made": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "osm_extract": {"file": os.path.basename(a.pbf), "sha256": sha256(a.pbf), "replication_timestamp": pbf_timestamp(a.pbf)},
        "dem": {"source": "Copernicus WorldDEM-90 (GLO-90)", "tiles": sorted(n for n in os.listdir(a.dem_dir) if n.endswith(".tif"))},
        "table_sha256": sha256(table_path),
        "counts": counts,
        "credits": [
            "© OpenStreetMap contributors (ODbL) — https://www.openstreetmap.org/copyright",
            "produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved",
        ],
    }
    with open(os.path.join(a.out, "scene_table.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    log("끝: " + json.dumps(counts))


if __name__ == "__main__":
    sys.exit(main())
