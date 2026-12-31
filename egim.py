import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from shapely.geometry import LineString

_xs = [d["x"] for _, d in G.nodes(data=True)]
_ys = [d["y"] for _, d in G.nodes(data=True)]
_x0, _y1 = min(_xs) - 500, max(_ys) + 500
_z = np.full((int((_y1 - min(_ys) + 500) / 30) + 1, int((max(_xs) + 500 - _x0) / 30) + 1), np.nan, dtype="float32")
with rasterio.open(r"01_ALTLIK_VERILER\DEM\karabuk_dem.tif") as _r:
    reproject(rasterio.band(_r, 1), _z, dst_crs="EPSG:32636", dst_nodata=np.nan,
              dst_transform=from_origin(_x0, _y1, 30, 30), resampling=Resampling.bilinear)

for _u, _v, _d in G.edges(data=True):
    _g = _d.get("geometry") or LineString([(G.nodes[_u]["x"], G.nodes[_u]["y"]),
                                           (G.nodes[_v]["x"], G.nodes[_v]["y"])])
    _m = np.linspace(0, _g.length, max(2, int(_g.length // 60) + 1))
    _p = [_g.interpolate(a) for a in _m]
    _h = np.array([_z[int((_y1 - q.y) / 30), int((q.x - _x0) / 30)] for q in _p])
    _e = np.clip(np.nan_to_num(np.diff(_h) / np.maximum(np.diff(_m), 1) * 100), -20, 20)
    _f = np.where(_e > 0, np.maximum(0.5, 1 - 0.03 * _e), np.where(_e < -8, 0.9, 1.0))
    _d["travel_time"] *= float(np.mean(1 / _f))
print("EGIM EKLENDI")
