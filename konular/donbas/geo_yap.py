import shapefile, json, sys
from shapely.geometry import shape, Polygon, mapping
from shapely.ops import unary_union
from pyproj import Geod
R=shapefile.Reader("a1/ne_10m_admin_1_states_provinces",encoding="utf-8"); F=[f[0] for f in R.fields[1:]]; ua=[];ru=[];d={}
for s in R.iterShapeRecords():
    r=dict(zip(F,s.record))
    if r["adm0_a3"] not in("UKR","RUS"): continue
    g=shape(s.shape.__geo_interface__).buffer(0); n=(r["name"] or "")+"|"+(r["name_en"] or ""); cr=any(k in n for k in("Crimea","Krym","Sevastopol"))
    if cr: print(r["adm0_a3"],n)
    (ua if r["adm0_a3"]=="UKR" or cr else ru).append(g)
    if r["adm0_a3"]=="UKR" and ("Donets" in n or "Luhans" in n or "Lugans" in n): print(n); d["Donetsk" if "Donets" in n else "Luhansk"]=g
area=lambda g:abs(Geod(ellps="WGS84").geometry_area_perimeter(g)[0])/1e6
L=[(38.10,49.40),(38.03,49.15),(37.99,49.02),(38.01,48.92),(38.00,48.83),(37.93,48.72),(37.86,48.63),(37.77,48.58),(37.70,48.53),(37.62,48.47),(37.50,48.43),(37.33,48.40),(37.20,48.39),(37.08,48.36),(36.95,48.32),(36.80,48.26),(36.5,48.2)]
K=d["Donetsk"].intersection(Polygon(L+[(36.2,48.2),(36.2,49.6),(38.1,49.6)])).buffer(0)
if K.geom_type!="Polygon": K=max(K.geoms,key=lambda q:q.area)
print("Donetsk",area(d["Donetsk"]),"Luhansk",area(d["Luhansk"]),"kalan",area(K),"pay",area(K)/area(d["Donetsk"]),"Donbas payi",area(K)/(area(d["Donetsk"])+area(d["Luhansk"])))
from shapely.geometry import box
U=unary_union([g.buffer(.002) for g in ua]).buffer(-.002); RU=unary_union([g.buffer(.002) for g in ru]).buffer(-.002).intersection(box(18,38,62,66))
o={"Ukraine":U.simplify(.004),"Russia":RU.simplify(.01),"Donetsk":d["Donetsk"].simplify(.002),"Luhansk":d["Luhansk"].simplify(.002),"Left":K.simplify(.001)}
o["Taken"]=unary_union([d["Donetsk"],d["Luhansk"]]).difference(K.buffer(.0005)).buffer(0).simplify(.002); o["Donbas"]=unary_union([d["Donetsk"].buffer(.002),d["Luhansk"].buffer(.002)]).buffer(-.002).simplify(.002)
from shapely import set_precision
json.dump({k:mapping(set_precision(v,1e-4)) for k,v in o.items()},open("/home/user/kamu-iletisim/konular/donbas/geo.json","w")); json.dump(L,open("line.json","w"))
print(o["Taken"].geom_type,U.bounds)
