# Diagnosing Private Range

Read [HANDOVER.md](../HANDOVER.md) for the architecture and release process. The locations below refer to the extracted 0.85 archive at `6594046`. JavaScript lives under app/src/main/assets. Java lives under app/src/main/java/com/privategolf/r10range. Search by function name as line numbers move.

## A shot is late, missing or counted twice

Trace a single shot ID through the following checkpoints. Keep personal sessions, GPS coordinates, videos and device logs out of commits.

| Checkpoint | Expected behaviour | Where to test |
| --- | --- | --- |
| R10Protocol.java, notification → dispatch → decodeApplication → decodeReport (line 194) | Radar phases can arrive without a shot. The decoder remembers recent report IDs for 60 seconds. Spin axis is inverted once to make a positive value curve right in the UI. | bash tests/run-tests.sh |
| MainActivity.java, liveShot (113) | Sends source R10, shotId, practice, ballSpeed in m/s, launch and direction in degrees, spin in rpm, spinAxis and spinSource. Club metrics are optional. A second filter remembers a composite key for positive IDs for 120 seconds across reconnects. | Log a disconnect/reconnect on the device. Confirm one accepted shot. |
| index.html, receiveShot | Routes by active tab. Check which tab was open when the monitor delivered the report. Range and practice persist history separately from the active course round. | tests/practice.test.js and tests/history-import.test.js |
| course-ui.js, capture (193) | Round, review, browsing, replay, busy state, club selection and turn state can block input. Accepted shots use wind, simulate flight, call shoot, then start presentation. | tests/play-browser.cjs and tests/precision-browser.cjs |

Measure monitor processing time, receipt in Java, JavaScript dispatch and first visible ball frame separately. Use elapsed times within each clock domain. Do not subtract a WebView performance timestamp directly from a Java wall clock timestamp. There is no physical latency measurement in this release.

## The wrong lie or penalty is shown

1. In course-ui.js inspect commitAim (301), then capture. Inspect the active team and player before the shot. Use course3d.js groundPick (254) to trace a tap from camera space. For automatic targeting inspect course.js defaultAim (276).
2. In flight.js simulate converts launch inputs to a flight result and samples. In course.js landing (35) maps downrange and offline distances along and across the chosen aim. Compare from, aim, carryPos or intendedPos, and final pos in the recorded entry. The final position can differ substantially from carry.
3. In course.js shoot (161), traceFlight handles impacts. An impact carries a continuation. Ordinary shots take groundRun and carry a groundPath. Tournament stands come from stadium.js standFor. The decorative buildings in venues.js have no corresponding shot collider. A visible object alone cannot block a shot.
4. Inspect lie (20) and penaltyLie. Check mapped surfaces first, then course-world.js coverAt (35). Cover values 1, 2 and 3 mean long rough, high grass and bushes. Only the latter two cause a lost ball. The round log stores the entry before choose applies the selected ball. Solo teams immediately choose index zero. For scramble, inspect every candidate before assuming a penalty was applied.
5. Check course-ui.js save (48), including manualAim and the r10-course-round-v1 key. Test resume before changing a storage format. Use a disposable profile for destructive migration tests.

Run the relevant Node tests from extracted source. Use flight, tree-flight, course-rollout, wild-cover, venues, course and course3d with the pattern `node tests/NAME.test.js`. For a mismatch visible only on the map inspect course-map.js and drawCover first.

## A course needs a correction

* Record layout ID, loop, hole, selected tee, camera, quality and local coordinates. The three Weiherhof layouts share holes but can use different origins. course-world.js attach (63) restricts features to the route bounds plus 320 m. A visible faraway feature can fall outside that ruling area.
* Inspect tools/prepare_course_packs.py for route inputs, tools/prepare-course-world.py for geometry, tools/import_highres_dem.py for elevation and tools/import_lidar_trees.py for trees. Treat historical scripts as individual tools. Running all of them in sequence can overwrite later hand corrections.
* tools/map_wild_cover.py reads the licensed imagery and writes course-world-data.js. It needs NumPy, Pillow and SciPy. In a disposable extraction, run `mkdir -p masks && COVER_OUT=masks python3 tools/map_wild_cover.py`. Review the masks before accepting changes. Each coverRuns group contains row, start column, length and class in a one-metre grid. Colour and texture cannot establish actual grass height or ball recovery rates.
* Use a fresh page after data edits. Terrain and attached holes use caches. Run tests/official-data-merge.test.js, tests/official-terrain-merge.test.js, tests/holes76.test.js and tests/wild-cover.test.js. Check all layouts with VenueKit preloaded as shown in the handover.

## Reproduce the visual review

Run the following from r10-build after the offline assets and Playwright dependency are ready. The script uses the local app renderer and fixed cameras. Choose an empty output directory.

```sh
GITHUB_SHA=$(git rev-parse HEAD) R10_CHROMIUM=/usr/bin/chromium \
  R10_VISUAL_OUT=../course-review node ../maintenance/course-views.cjs
```

Open the output index.html. Inspect report.json for errors, the renderer and asset readiness. Compare matching PNG names from separate checkouts. Preserve each version’s generated assets. The views cover Kikuoka 1, 4, 9 and 10, Weiherhof 1, B3 and 18, Trier 16 and 18, including a tournament view. Use a physical phone for thermal stability, input latency and frame pacing.

For a floating ball, compare terrainMesh, gridHeight and visualHeight with alignBunkerBed (course3d.js line 39). For a missing window, inspect the glass quads in VenueKit.draw and the facadeWindows diagnostic. For missing distant trees, compare the static triangle count with woodlandInfill. The shader and Three.js conversion live in three-scene.js. Run tests/course-finish.test.js, tests/visual-realism-v066.test.js and tests/three-scene.test.js before shipping.

## Compare an aerial with game rulings

From the repository root, export the current archive to a separate directory. This is a review tool outside the APK. It reads only the packaged course modules, imagery and attribution. No Android build is needed.

```sh
python3 maintenance/course-review.py course-review
python3 -m http.server 3834 --bind 127.0.0.1 --directory course-review
# In a second terminal from the repository root
cd r10-build
R10_CHROMIUM=/usr/bin/chromium node ../maintenance/check-course-review.cjs http://127.0.0.1:3834/
```

Open http://127.0.0.1:3834/ in a browser. The optional test uses Playwright from the extracted source after npm install. Keep the exported data outside commits. Regenerate after repacking. To inspect the current signed release, use the matching Git revision.

Select a hole or use the seven shortcuts. T and P mark tee and pin. The dashed line follows the stored route. Tap the image to get the course engine’s ground ruling. Zoom around that point or hide the overlay to inspect the original imagery. The two B3 layouts offer examples for fairway, long rough, high grass and bushes. Switch layouts to inspect the same position in both coordinate systems. This tool cannot predict a complete shot or verify real grass height. A tree footprint can return OB even when a shot in flight could clear the canopy.

The 0.85 review confirmed the earlier A6/A7 fairway, B7 opening, Kikuoka 4 and 9 tree, and Trier 18 clearance checks. The aerials are from different years. Collect current on-course evidence before moving these features again.
