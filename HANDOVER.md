# Private Range engineering handover

## Start here

The working branch is `codex/precision-golf` in SFrohnen/Golf-Simulator. The Android workflow expands **r10-source.zip** into **r10-build**. Extract a fresh copy for each change. Editing the legacy root app alone has no effect on the APK. The workflow also copies character inputs from the repository’s characters directory. Keep both the repository and the archive when transferring the project.

Read [0.85 changes](RELEASE-v0.85.0.md) and [0.84 ground cover rules](RELEASE-v0.84.0.md) first. Check the latest Actions run at the commit you intend to use. A commit alone does not establish that an APK passed signing.

## How a shot reaches the screen

1. Under app/src/main/java/com/privategolf/r10range, MainActivity.java owns the WebView, permissions and Bluetooth connection. R10Protocol.java handles the monitor protocol. The local page calls the R10Native bridge. Native code sends status via window.nativeEvent and shot JSON via window.receiveR10Shot. Keep the privileged page local. SwingVideo.java associates camera takes with accepted shots and GolfAnnouncements.java handles spoken distances.
2. In app/src/main/assets/index.html, receiveShot dispatches course shots to courseUI.capture. Range and practice use GolfFlight.simulate in flight.js, record model output and update the live display. Carry is simulated. Never add a mandatory golfer animation before live flight. The character swing belongs in replay.
3. course-ui.js coordinates round state and controls. course.js handles lie priority, travel, rollout and rulings. course3d.js converts flight samples to a tee-relative scene and manages cameras and landing effects. Keep the result of a shot independent of graphics quality.
4. Dense high grass and thickets consume a shot plus one penalty with replay from the previous spot. Flying over them is safe. For unexpected losses inspect the final coordinates, ground path and course.js lie before editing scenery. Compare both Weiherhof B3 origins using tests/wild-cover.test.js.
5. The WebView persists history and preferences in localStorage. Range history keeps the latest 1,000 entries. Preserve existing keys and migrations. Test upgrades over a matching signed installation. Clearing storage or uninstalling risks deleting local data.

## Source map

Paths below are relative to app/src/main/assets. Start at the HTML script tags for dependency order. Several modules register globals, so isolated Node runs may take a fallback path.

| Area | Entry points and responsibility |
| --- | --- |
| Navigation and controls | index.html boots the app. play.js, precision.js and game-hud.js handle presentation and inputs alongside play.css, precision.css, clubhouse.css and game-hud.css. course-map.js handles overhead views and green-view.js supports putting. |
| Practice and records | practice.js manages drills. history-import.js reads history. club-analytics.js, coach.js and round-stats.js derive summaries. caddie.js supports on-course guidance. |
| Rounds and events | career.js, tour-play.js and tour-extras.js handle progression and event presentation. tour-audio.js schedules audio. stadium.js and venues.js supply event scenery. Check collision logic separately before changing geometry. |
| Course inputs | course-packs.js supplies routes and holes. course-world-data.js supplies shared terrain and features. aerial.js, canopy.js, vegetation.js and landscape.js support imagery and scenery. Review course-data-license.txt and asset licences before changing sources. |
| Rendering | course-world.js builds tiled terrain and static geometry. range3d.js supplies geometry utilities and range rendering. three-scene.js adapts geometry and shaders to Three.js. real-scene.js supports asset rendering. players.js consumes players-blender.js. venues.js consumes venue-models.js. |
| Offline bundles | npm run build:three runs asset checks and fetchers then tools/build-three.mjs. Follow the workflow for commentary generation. Keep generated caches, node_modules, APKs and local credentials outside the source archive. |

## Changing the 0.85 visuals

* **Buildings** — Edit tools/venues/build.py in extracted source. From that directory’s project root run `blender -b --factory-startup --python-exit-code 1 -P tools/venues/build.py`. Review character-build/Venues.blend and app/src/main/assets/venue-models.js. Mirror the script and blend into the repository venues directory. Regeneration overwrites manual edits to the blend. The separate character generator runs in CI.
* **Placement** — VenueKit.site uses the building index in each pinned world. The design table stores mesh, horizontal offsets in metres, rotation in radians and two scale factors. Recheck order after any footprint import. Preserve the first mesh part used for bounds and the −1000 mm foundation marker. A grid of 55 terrain samples sets a level floor 8 cm above the highest sample and a base 1.6 m below the lowest. Inspect downhill walls for gaps and excessive exposure. Missing plans fall back to generic geometry.
* **Bunkers** — terrainMesh locks vertices shared with other materials. It assigns depth to interior sand according to distance from the edge and local variation. gridHeight retains the original mesh height. visualHeight includes the depression. alignBunkerBed in course3d.js blends endpoints over at most 0.22 seconds. Preserve measured flight and scoring. Course coordinates are horizontal pairs, while mesh vertices use the middle component for elevation. Avoid mixing absolute elevation with height relative to the tee.
* **Performance** — High is the default quality. The scenery preset is a separate preference. Check all quality levels with venues loaded. The 48,000 triangle check applies to static ground geometry only. Full frames include dynamic objects and additional passes. Browser timings on software rendering cannot predict S23 frame rates.

## Reproduce and ship

From a clean checkout with Python 3, Node 22, JDK 17, Gradle 8.9 and Android SDK 35, follow .github/workflows/android-apk.yml for exact dependencies, generated assets, browser setup and signing. On Linux the following gives a focused development loop. Use an empty directory for extraction.

```sh
unzip r10-source.zip -d r10-build
cd r10-build
npm install --no-audit --no-fund
npm run build:three
bash tests/run-tests.sh
node tests/release-identity.test.js
node tests/course-finish.test.js
node --require ./app/src/main/assets/venues.js tests/course-world.test.js
node tests/wild-cover.test.js
python3 -m http.server 3833 --bind 127.0.0.1 --directory app/src/main/assets
```

In a second terminal inside r10-build, run `node tests/play-browser.cjs` with /usr/bin/chromium installed. Use `PLAY_URL=http://127.0.0.1:3833/ node tests/cover-browser.cjs` for the dense-cover warning. That test injects a result. The Node test exercises scoring. Use the complete Actions workflow for terrain dependencies, Blender, commentary, WebGL and Android checks. Local `gradle assembleRelease` produces an unsigned build.

1. For a new release update package.json, app/build.gradle versionName and versionCode, and the index.html label. Leave updateProbe alone. Add release notes and run the identity test.
2. From repository root run `python3 repack.py r10-build candidate.zip RELEASE-vNEXT.md` replacing the last argument with each actual new relative file path. Omit it for edits to existing files. The helper uses the previous archive as a manifest and preserves four CI bundle inputs. Review intentional deletions or changes to those inputs separately. Inspect the printed changes before replacing r10-source.zip with candidate.zip. Mirror handover, release notes and editable venue files at root.
3. Commit reviewed files, push the branch, then dispatch `gh workflow run android-apk.yml --ref codex/precision-golf`. Verify the head SHA and both build and sign results. For signing see signing/README.md. Keep the original key in GitHub Secrets and its secure backup. Never commit or share the private key.
4. Download the R10-Private-Range-APK artifact, unzip it and run `sha256sum -c apk-sha256.txt` and `apksigner verify --verbose --print-certs Private-Range.apk`. Compare the **public key** SHA-256 with signing/public-key.sha256. The certificate digest is a different value. Check package com.privategolf.r10range and version using aapt2 dump badging. Stop on mismatch.

## Next device session

* Update over the previous signed APK. Confirm preferences, history, round resume, tap-to-aim and High on a fresh profile.
* Pair the R10, hit one range and one round shot, check for one result each and no added animation delay. Try replay, background/resume and reconnect. Verify with a physical device before making performance claims.
* Review 0.85 viewpoints, inspect Kikuoka under load and watch for clipping at bunker edges. The all-hole run reached 47,980 of 48,000 static triangles at Kikuoka. Recheck before adding geometry.
* Field reports to recheck against current maps include Weiherhof A/B 6, 7 and 16, Kikuoka 4 and 9 and the right side of Trier 18. Check earlier corrections before duplicating work. Tournament trophy sequences remain future work.
