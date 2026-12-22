"""Louisiana kiyisi: Census 1:500k eyalet sinirlari (cb_2023_us_state_500k) eksi buyuk goller (OSM / Nominatim).
    python hazirla.py <kaynak klasoru>  ->  kiyi.geojson (yama icin kara), louisiana.geojson"""
import json, os, sys
import shapefile
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
from shapely import set_precision
src, here = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
BOX = (-92.6, 28.4, -87.4, 31.4)
st = {s.record["STUSPS"]: shape(s.shape.__geo_interface__).buffer(0) for s in shapefile.Reader(os.path.join(src, "st.zip")).shapeRecords()}
ids = {304641, 1622492, 313087, 312472, 313088}
lakes = [shape(f["geometry"]).buffer(0) for n in os.listdir(src) if n.endswith(".json") and n[0] == "L"
         for f in json.load(open(os.path.join(src, n)))["features"] if f["properties"]["osm_id"] in ids and f["geometry"]["type"] != "Point"]
lakes = unary_union(lakes)
def save(g, name):
    g = set_precision(g.simplify(0.0006), 1e-5); json.dump(mapping(g), open(os.path.join(here, name), "w")); print(name, g.geom_type, os.path.getsize(os.path.join(here, name)) // 1024, "KB")
save(unary_union([st[k] for k in ("LA", "MS", "AL", "FL")]).intersection(box(*BOX)).difference(lakes), "kiyi.geojson")
save(st["LA"].difference(lakes), "louisiana.geojson")
