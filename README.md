# AWETHR open data — postcard scene table

This repository shows how the AWETHR app derives the **postcard scene class** (city · riverside · seaside · park · forest · mountain · field · default) for each ~1 km grid cell, and, later, the nearby-landmark cells. It is published to meet the OpenStreetMap licence (ODbL 1.0, section 4.6).

AWETHR 앱이 바람 엽서 바탕의 풍경 종류를 약 1 km 칸마다 어떻게 정하는지 보여 주는 저장소예요. OpenStreetMap 사용 조건 (ODbL 4.6)에 따라 공개해요.

## What is here

| Path | Contents |
|---|---|
| `scripts/` | The program that builds the scene table from the sources below *(added when the table is built)* |
| `params/` | Tag rules, thresholds and the grid definition used *(added with the script)* |
| `SOURCES.md` | Extract name, download date and SHA-256 of every source file *(added with the script)* |

Column meaning: Path = folder or file in this repository, Contents = what it holds.

No app code, no user data and no secrets are kept here.

## Sources and credits

- © OpenStreetMap contributors — data available under the Open Database License (ODbL 1.0): https://www.openstreetmap.org/copyright
  - Korea extract from Geofabrik (https://download.geofabrik.de/), and OSM water polygons (https://osmdata.openstreetmap.de/).
- Elevation for the "mountain" class: *(DEM source and its credit line are added when chosen)*

## Licence

- The derived scene table, if published here, is made available under the **Open Database License (ODbL 1.0)**.
- The scripts in this repository: *(licence to be chosen when the script is added)*
