# Belgesel harita plakalari
1. `python karo.py` : acik yukseklik karolari (AWS terrarium) -> .npy  (bolgeler dosyanin sonundaki listede)
2. `census/` : US Census cb_2023_us_county_500k, TIGER2023 ROADS (36047, 36061, 36081) ve AREAWATER; `lakes/` : Natural Earth ne_10m_lakes
3. `python boya.py <ad> <abarti>` : dunya 14, atlantik 9, avrupa 5, deu 4, dogu 4, nyc 3, ny2 3, brooklyn 3
4. `PLAKA=<klasor> python konular/hasidik/story.py kare 10 20` / `video 0 303 cikti.mp4`; ses: `python konular/hasidik/ses.py`
Plaka bolgeleri (ad, z, lon0, lon1, ust enlem, alt enlem): dunya 4 -180 180 78 -58; avrupa 7 -12 45 62 40; atlantik 5 -100 60 70 20;
nyc 10 -75.2 -73 41.8 40.2; brooklyn 13 -74.12 -73.80 40.83 40.54; ny2 11 -74.9 -73.3 41.55 40.35; deu 9 18.2 34.5 56.3 46.2; dogu 8 -80 -69 44 38.6
5. Doygun gorunum (Iran videosu): `python karo.py orta,7,20,70,46,8 iran,8,33,65,41,21 hurmuz,10,53.4,59,28.6,24.4`, sonra `python zengin.py orta:7 iran:4.5 hurmuz:2.4 dunya:16`; story.py icinde `B.RICH[0] = True`
