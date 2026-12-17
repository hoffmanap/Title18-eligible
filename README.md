# Title 18 eligibility screen

An interactive parcel map that shows where El Paso's adopted Title 18 middle housing building code amendments can be used.

- Code amendments, explained: https://hoffmanap.github.io/Title18/
- This tool, once GitHub Pages is on for this repo: https://hoffmanap.github.io/Title18-eligible/

The amendments were adopted by City Council on December 8, 2026 and take effect 30 days later. Their rationale is Texas SB 840, which authorizes residential conversions to multifamily and mixed use. This tool answers a practical question: which parcels and buildings qualify?

## What it does

**Adopted code view.** Screens about 42,000 parcels in the apartment (A) and commercial (C) districts, the special purpose districts and the mixed-use districts.

- *New construction:* zoning is the only test.
- *Adaptive reuse:* zoning plus the building's stories, height, floor plate and total area against the code limits. It also estimates the remaining room for an addition and the Group B Occupancy square footage allowed.

**Downtown scenario.** Sliders for stories, height, floor plate, total area and the nonresidential share let you test what a downtown-specific amendment would need to allow. The map shows which buildings are eligible under the adopted code, which only under your scenario, and which still are not. A table shows which limit blocks the most buildings.

**Analysis.** A written analysis of what blocks downtown buildings, with charts and a recommended set of downtown standards. Every figure is computed from the same data as the map.

**Construction type filter.** Limits eligibility by the assessor's construction class: steel or concrete, metal, masonry, wood frame, or not rated. Presets: Any, No wood frame, and Steel/concrete/metal only. The filter works in both the adopted-code view and the Downtown scenario, shows up as a test in each parcel's results, and is included in the CSV export.

**Search.** Find a property by address, parcel ID or EPCAD ID.

**Basemap.** Light gray (default, best for reading the data), dimmed aerial imagery with street labels, a street map, or none.

## Code limits used

| Limit | Value |
| --- | --- |
| Total stories, basement included | 3 |
| Height | 35 ft |
| Maximum floor plate | 3,000 sq ft |
| Maximum total building area | 8,000 sq ft |
| Group B Occupancy | Up to 35% of total building area |

Zoning allows three or more units in all A and C districts and in the special purpose districts. The tool also includes the mixed-use districts named in the city's SB 840 information sheet. Special contract zones (SCZ) are in the data but off by default.

All limits can be changed in the interface.

## Data

| Layer | Source | Used for |
| --- | --- | --- |
| Zoning | City of El Paso GIS | District for each parcel |
| Parcels | City of El Paso GIS | Lot size, address, outlines |
| Improvements | El Paso Central Appraisal District (EPCAD) 2027 improvement export | Ground-floor, upper-floor, basement and mezzanine areas, story count, year built, use class by building part |
| Building outlines and roof height | FEMA USA Structures | Footprints and heights where no assessor record exists |
| Basemap | Esri World Imagery, reference layers and World Street Map | Map background |

`parcels.json` holds one parcel per line. Each row is an array:

`[parcelId, zoneIndex, assessorStateCode, lotSqFt, yearBuilt, address, lon, lat, floorPlateSqFt, heightM, useClass, otherBuildingsSqFt, buildingCount, useMix, ring, parcelsSpanned, grossSqFt, stories, sizeSource, epcadId, constructionClass, exteriorWallCodes]`

- `useClass`: 1 single-family, 2 multifamily, 3 office and services (Group B Occupancy type), 4 retail, 5 other nonresidential, 6 unclassified.
- `useMix`: area by use class for the parcel, such as `2:5400;4:1800`.
- `sizeSource`: 1 when size comes from the assessor, 0 when it is estimated from the building outline.

- `constructionClass`: the third letter of the assessor's class code for the largest building. A steel frame, B concrete or structural, C masonry, D wood frame, S metal. R residential class (houses carry no construction class), H manufactured home, U none on file.
- `exteriorWallCodes`: the assessor's raw exterior-wall codes for that building. They are not decoded.

See [pipeline/](pipeline/) for how it was built.

## How eligibility is computed

1. Zoning decides whether a parcel is in a screened district.
2. For buildings, stories, floor plate and gross area come from the assessor where available. Otherwise gross area is the building outline times stories estimated from roof height divided by an assumed story height.
3. A building is eligible if it is within the limit on stories, height, floor plate and total area.
4. Remaining addition room is the lesser of the total-area limit and `stories × floor plate`, minus what is built. It is capped by an assumed lot coverage (60% by default).
5. The Group B Occupancy cap is shown as square feet: 35% of total area now and at build-out.

## Limitations

- Building outlines predate some recent construction. Parcels the assessor shows as improved but with no size are labeled "Improved, size unknown". Parcels with no building found are labeled as vacant, but that count is an upper bound.
- The nonresidential share inside a building is approximate. Upper floors carry no use code in the assessor data, so they take the building's dominant class. Permit or certificate-of-occupancy records would be needed for the real split.
- Construction class is the assessor's, not a code-based construction type. Masonry means masonry walls: many older masonry buildings have wood floors and roofs and are not noncombustible. Steel, concrete and metal classes are normally noncombustible but should be confirmed from plans. Houses and small residential buildings have no class and show as not rated. Only the largest building on a parcel is tested.
- Basements are not visible in the outline data.
- Not modeled: setbacks, parking, historic and conditional overlays, deed restrictions, the SB 840 exclusions near heavy industrial uses, and structural or fire-rating condition of existing walls.
- Parcels in other districts are not in the dataset, so a search for them returns no match.
- This is a screening tool. It is not a determination of eligibility. Confirm with the City of El Paso Planning and Inspections.

## Run locally

```
python3 -m http.server 8000
```

Open http://localhost:8000. The page loads Leaflet from a CDN and map tiles from Esri, so it needs internet access.

## Publish with GitHub Pages

In the repository: Settings, Pages, Source "Deploy from a branch", branch `main`, folder `/ (root)`.

## Credits

Zoning and parcels: City of El Paso GIS. Improvements: El Paso Central Appraisal District. Building outlines: FEMA USA Structures. Imagery and labels: Esri, Maxar, Earthstar Geographics. Mapping: Leaflet.
