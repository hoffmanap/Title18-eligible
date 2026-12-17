#!/bin/bash
# usage: fetch_geo.sh URL WHERE FIELDS OUTDIR PAGESIZE OFFSET_PARAM
U="$1"; W="$2"; F="$3"; D="$4"; P="$5"; OFF="$6"
mkdir -p $D; last=0; i=0
while true; do
  curl -s -m 240 "$U" --data-urlencode "where=($W) AND OBJECTID>$last" --data-urlencode "outFields=$F" --data-urlencode "returnGeometry=true" --data-urlencode "outSR=4326" --data-urlencode "maxAllowableOffset=$OFF" --data-urlencode "geometryPrecision=6" --data-urlencode "orderByFields=OBJECTID" --data-urlencode "resultRecordCount=$P" --data-urlencode "f=json" -o $D/p$i.json
  n=$(python3 -c "import json;d=json.load(open('$D/p$i.json'));fs=d.get('features',[]);print(len(fs),fs[-1]['attributes']['OBJECTID'] if fs else 0)" 2>/dev/null || echo "0 0")
  set -- $n; echo "$D page $i: $1 rows, last $2"
  [ "$1" -lt 1 ] && break
  last=$2; i=$((i+1))
done
