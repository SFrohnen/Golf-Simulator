# R10 Private Range 0.72.0-alpha · Android 96

## What to look for

This build includes the [new regional landscape and woodland](RELEASE-v0.71.0.md). You can go directly from 0.70 to this build. **High** remains the default. The app preserves any saved quality choice.

Select **3D course** with **Hybrid scenery**. Try the view from Trier 16 for the horizon, then inspect the bunkers on the first holes at Trier, Kikuoka and Weiherhof A/B. Lower the inspection camera to see the grass against the sand.

- The renderer concentrates grass in front of the camera at rest. Short grass uses individual bent blades. The rough adds intersecting layers of finer grass, with movement in the wind and clear space around a stationary ball.
- The exposed edges of the sand mesh support a small bank of soil and grass. The renderer samples both sides of each edge to avoid internal seams and adjacent greens, paths and ponds.
- Sand has one continuous base colour, with natural variations and shallow curved rake marks that fade with distance.
- High draws up to 2,200 grass clumps and 900 short bank segments. Medium uses limits of 900 and 400. Low and aerial views skip both. No grass meshes are rebuilt during a shot.

## Scope and testing

These changes affect the view. Terrain heights for play, surface boundaries, tree collisions, ball flight, scoring and the R10 connection are unchanged. Regional scenery and grass details are estimates. Individual hole corrections are tracked separately in [course review #1](https://github.com/SFrohnen/Golf-Simulator/issues/1).

The visual review includes five additional close-ups. After preparing the JavaScript assets and Playwright, run `node tests/visual-review.cjs` to capture them with the rest of the views. Run `node tests/turf.test.js` to check the ground contacts and budgets. Browser tests cannot measure sustained Galaxy S23 performance or validate a physical R10 connection.

## Before replacing a debug build

Save your records with **History → Export CSV** and the round's **Export scorecard CSV** before removing an older build. Debug signing keys can differ between builds. If Android rejects the update because of a signature conflict, uninstalling the old build clears all local data, including unfinished rounds. The CSVs are records only and cannot restore a saved round.
