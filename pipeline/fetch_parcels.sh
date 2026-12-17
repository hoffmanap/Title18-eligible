#!/bin/bash
U="https://gis.elpasotexas.gov/arcgis/rest/services/CachedServices/Parcels_Uncached/MapServer/0/query"
F="OBJECTID,PIDN,PROP_ID,STATE_CD,ZONING,YR_BLT,LAND_ACRES,SITUS_NUM,SITUS_STRE,SITUS_DIR,SITUS_UNIT,SITUS_ZIP,CITY,CITY_OWNED,X022_IMP_V,X022_LAND_"
mkdir -p pages; last=0; i=0
while true; do
  curl -s -m 180 "$U" --data-urlencode "where=OBJECTID>$last" --data-urlencode "outFields=$F" --data-urlencode "returnGeometry=false" --data-urlencode "orderByFields=OBJECTID" --data-urlencode "resultRecordCount=10000" --data-urlencode "f=json" -o pages/p$i.json
  n=$(python3 -c "import json;d=json.load(open('pages/p$i.json'));fs=d.get('features',[]);print(len(fs),fs[-1]['attributes']['OBJECTID'] if fs else 0)")
  set -- $n; echo "page $i: $1 rows, last $2"
  [ "$1" -lt 1 ] && break
  last=$2; i=$((i+1))
done
