# Data pipeline (reference)

These are the scripts that produced `parcels.json`. They are provided for transparency and reuse, not as a one-command build: paths are hardcoded to the working folder they were written in, so edit them before running.

Order:

1. `fetch_parcels.sh`: parcel attributes from the City of El Paso ArcGIS REST service (`Parcels_Uncached`).
2. `fetch_geo.sh`: zoning polygons and parcel polygons from the same server.
3. `join_zoning.py`: joins each parcel's representative point to the city zoning polygons.
4. `fetch_struct.sh`, `fetch_sgeo.sh`, `fetch_sgeo2.sh`: FEMA USA Structures building points and outlines for the El Paso area.
5. `build_data2.py`: joins building outlines to parcels by area of overlap, so a building that spans several lots is counted for each lot it touches.
6. `build_epcad.py`: adds assessor ground-floor, upper-floor, basement and mezzanine areas and story counts from the EPCAD improvements export (not included; it is about 140 MB).
7. `mix_epcad.py`: builds the per-building-part use mix and adds the EPCAD property ID.
8. `cons_epcad.py`: adds the construction class (third letter of the assessor class code) and exterior-wall codes.

The city GIS server rejects some scripted clients; the fetch scripts use `curl` with paging on `OBJECTID`.
