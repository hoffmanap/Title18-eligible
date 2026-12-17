#!/bin/bash
S="https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/USA_Structures_View/FeatureServer/0/query"
mkdir -p spages; last=0; i=0
while true; do
  curl -s -m 120 "$S" --data-urlencode "where=OBJECTID>$last" --data-urlencode "geometry=-106.70,31.60,-106.10,32.05" --data-urlencode "geometryType=esriGeometryEnvelope" --data-urlencode "inSR=4326" --data-urlencode "spatialRel=esriSpatialRelIntersects" --data-urlencode "outFields=OBJECTID,BUILD_ID,OCC_CLS,PRIM_OCC,SEC_OCC,OUTBLDG,HEIGHT,SQFEET,LONGITUDE,LATITUDE,PROP_CNTY" --data-urlencode "returnGeometry=false" --data-urlencode "orderByFields=OBJECTID" --data-urlencode "resultRecordCount=2000" --data-urlencode "f=json" -o spages/p$i.json
  n=$(python3 -c "import json;d=json.load(open('spages/p$i.json'));fs=d.get('features',[]);print(len(fs),fs[-1]['attributes']['OBJECTID'] if fs else 0)" 2>/dev/null || echo "0 0")
  set -- $n; echo "page $i: $1 rows, last $2"
  [ "$1" -lt 1 ] && break
  last=$2; i=$((i+1))
done
