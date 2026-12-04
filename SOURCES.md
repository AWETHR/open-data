# Sources

Every file the scene table was built from. Re-running `scripts/build_scene_table.py` with the same files and `params/scene_params.json` gives the same table.

Table built: 2026-12-04T07:41:24+00:00 · table SHA-256: see the release that ships it.

## OpenStreetMap extract

| Item | Value |
|---|---|
| File | `south-korea-latest.osm.pbf` |
| From | Geofabrik, https://download.geofabrik.de/asia/south-korea.html |
| Data as of (replication timestamp) | 2026-12-03T23:00:51Z |
| Downloaded | 2026-12-04 |
| SHA-256 | `4aa08d73c5287e3c85c27f1c5e767766439a5f33f1eddd6cdbb119a642b29025` |

Column meaning: Item = what is described, Value = its value.

© OpenStreetMap contributors — data available under the Open Database License (ODbL 1.0): https://www.openstreetmap.org/copyright

## Elevation (only for the "mountain" class)

Copernicus DEM GLO-90 (COP-DEM-GLO-90-F, "Full, Free & Open" licence), 32 tiles from the AWS Open Data bucket `s3://copernicus-dem-90m`, downloaded 2026-12-04.

| File | SHA-256 |
|---|---|
| `Copernicus_DSM_COG_30_N33_00_E126_00_DEM.tif` | `1c3f6d441d95c1f5219ce90f4db53bd442d0040bb0caa0cccdcf1ca6a58866f0` |
| `Copernicus_DSM_COG_30_N33_00_E128_00_DEM.tif` | `405bc43d9245f214abc6eea9110df13ad21fb772ae60cfdd144a4c701c2b55b2` |
| `Copernicus_DSM_COG_30_N33_00_E129_00_DEM.tif` | `534fa72ab0319d92137dc53c549073e09bf57590128863824d26784c279c294a` |
| `Copernicus_DSM_COG_30_N33_00_E130_00_DEM.tif` | `0bc788f86a2a1295022975701a265e31d8b1336e9c653e398707e008b1b0df7a` |
| `Copernicus_DSM_COG_30_N34_00_E125_00_DEM.tif` | `1fc23ba2cc5e27ddd219bb656aec58160dcc20a1dcd7ec5a2f4b294a57949265` |
| `Copernicus_DSM_COG_30_N34_00_E126_00_DEM.tif` | `9af26f27afd5c4a92d48afe974e69d9be38390254f7dd2468a5021d7b058aac8` |
| `Copernicus_DSM_COG_30_N34_00_E127_00_DEM.tif` | `1f02a9cefabb8e82f2e33841743ea023a735db7f3414c14e10b0cb6dce80adfa` |
| `Copernicus_DSM_COG_30_N34_00_E128_00_DEM.tif` | `f65f18c2aae84458ae44e88dd55621df7058f1fb17f7c46f95d029d56d071ee1` |
| `Copernicus_DSM_COG_30_N34_00_E129_00_DEM.tif` | `3c511930e181059fa6b2c341dc0d4f8a8431614913be2d486bd4809295b7c564` |
| `Copernicus_DSM_COG_30_N34_00_E130_00_DEM.tif` | `8fb75d78d47035273429885812983e8557410741c517ed4c365ea35c6d178ed3` |
| `Copernicus_DSM_COG_30_N35_00_E125_00_DEM.tif` | `009ccca85bb5161dd619d9c05dacdf9d5d82aff52f9156ea1206b69bea361cc2` |
| `Copernicus_DSM_COG_30_N35_00_E126_00_DEM.tif` | `c95bf8ae91ccaa8f5597f6d8f27595747b05617e8f6284ee32ea3eb9ca312909` |
| `Copernicus_DSM_COG_30_N35_00_E127_00_DEM.tif` | `7c8487534fe18714a4c24f82cbf7b0939f6ed2cf168ca47857acb1f1805fdb89` |
| `Copernicus_DSM_COG_30_N35_00_E128_00_DEM.tif` | `7066a6d38159e9aa75f20caf65d882de80b0c342d91e150d1514474b99b19922` |
| `Copernicus_DSM_COG_30_N35_00_E129_00_DEM.tif` | `c2bb67c6437d94ee28a76b1d41bebce2c3631d0e7994ba86a6257189cbbe2e9b` |
| `Copernicus_DSM_COG_30_N36_00_E125_00_DEM.tif` | `dae61a781133d70eda25e80b821c2b738f23255492baaae5a911441911b331d3` |
| `Copernicus_DSM_COG_30_N36_00_E126_00_DEM.tif` | `e30325c6c1fc8dbf45671e70b844d42bebac646de97b0cca94b3d33f56c04e66` |
| `Copernicus_DSM_COG_30_N36_00_E127_00_DEM.tif` | `31ccc3553c4b3ec409f497b76af8e05a4e45943eab1a6aae352ac3bbc72dc3bf` |
| `Copernicus_DSM_COG_30_N36_00_E128_00_DEM.tif` | `e66cb3f5e016a1fb675d0805231806499b9be9e5bf69117b27252a08a16772b2` |
| `Copernicus_DSM_COG_30_N36_00_E129_00_DEM.tif` | `a349b888604e12a3a5c95cbfe38a4c1399d90f0914755b8b1583eeecb5a7e325` |
| `Copernicus_DSM_COG_30_N37_00_E124_00_DEM.tif` | `b63c33b4b12900c79d3952278e5adfdf7a285940360cee74626bab3483730649` |
| `Copernicus_DSM_COG_30_N37_00_E125_00_DEM.tif` | `dfc43c2df6ca218126f99db718a2334ed660dfd2842b28cbcfdfdd4362914381` |
| `Copernicus_DSM_COG_30_N37_00_E126_00_DEM.tif` | `544705f0e609c3561a69fc2b90152e6ba22126ea093bcae19881be9037cf9a13` |
| `Copernicus_DSM_COG_30_N37_00_E127_00_DEM.tif` | `55faa2ebc45737c045ac97af48da925805faf4589131ba3844693f9e74d1bc3d` |
| `Copernicus_DSM_COG_30_N37_00_E128_00_DEM.tif` | `67162f4e6fac7c6c07f3b94811127a69a1f4145799bab0e3d871ad1e9e220453` |
| `Copernicus_DSM_COG_30_N37_00_E129_00_DEM.tif` | `9df257776e66811b5fe78ef1e9f476757d390b1c764597a6b8b74df6cac54024` |
| `Copernicus_DSM_COG_30_N37_00_E130_00_DEM.tif` | `59f825f4a3aec51c926875d7c2de683d151cd6b2565736be9f734a8dc60bf5aa` |
| `Copernicus_DSM_COG_30_N38_00_E124_00_DEM.tif` | `24b49f530032c5bc025593606cbf57b12d70db5fed06046e892a08d320bdb021` |
| `Copernicus_DSM_COG_30_N38_00_E125_00_DEM.tif` | `1fa3cff3981bb64e0f783354782a905c8c4c11bb407b03ff3da025c5cf4d3af6` |
| `Copernicus_DSM_COG_30_N38_00_E126_00_DEM.tif` | `d1dafecae8ece159e9a4d6e42d7dacb9249b72d3ccb8d9b6e9ab4db80e2b5df1` |
| `Copernicus_DSM_COG_30_N38_00_E127_00_DEM.tif` | `0d215afb90ae80c728b6ca42e3cd4c455d0dd4413941373d1b283a7717e22e43` |
| `Copernicus_DSM_COG_30_N38_00_E128_00_DEM.tif` | `cc7e5600272c03833a9d67611f15c618f725a175a2c7da6f0db2c5c6529f42b9` |

Column meaning: File = tile file name, SHA-256 = checksum of the downloaded file.

Notice: produced using Copernicus WorldDEM™-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM™-90.
