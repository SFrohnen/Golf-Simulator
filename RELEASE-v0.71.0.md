# R10 Private Range 0.71.0-alpha · Android 95

## Regional landscape

Select a bundled venue and use **3D course** with **Hybrid scenery**. Try the downhill tee at Trier 16 and the view across the valley from Weiherhof A/B 1. **High** remains the default. The app preserves any saved quality choice.

- The horizon follows a regional elevation model around Trier, Kikuoka and all three Weiherhof layouts. The B/C layout has a separate local origin. The app aligns it with the same regional tile as A/B and A/C.
- Tree groups fill mapped woods and continue beyond the course according to satellite tree cover. Nearby broadleaf crowns vary in shape. Overhead views show the tops of the trees.
- The additional scenery uses two batched meshes. High allows up to 3,600 extra tree positions, Medium 1,940 and Low 760. The 3D renderer loads the regional data offline.
- The existing local terrain, playable boundaries, tree collision estimates, shot model, scoring and R10 connection are unchanged. Individual tree positions and shapes are approximations. The open course review remains separate.

## Sources

The 32 m scenery grid uses a resampled elevation surface and tree cover fractions. The project keeps the detailed 5 m terrain for play. See [data credits and source tiles](app/src/main/assets/course-data-license.txt). To regenerate the three regional tiles, place the two referenced GeoTIFFs in a directory as dem.tif and worldcover.tif and run `python3 tools/prepare-landscape.py DIRECTORY` with NumPy and Rasterio installed. The script checks source hashes.

## Installing a debug build

Export your history and any scorecards you need before replacing the app. Debug builds can have different signing certificates. Uninstalling clears local data, including saved rounds. The CSV files are records and cannot restore a saved round.
