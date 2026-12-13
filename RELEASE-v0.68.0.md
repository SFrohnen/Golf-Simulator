# R10 Private Range 0.68.0-alpha · Android 92

This update builds on the 0.67.0 source archive in commit 7be2f44. It uses the existing Android workflow and application ID. Back up session data before testing a debug build on a phone. Runs signed with different debug certificates cannot update one another in place.

## Try a round

1. Open **Play a round**, choose Trier, Kikuoka or a Weiherhof layout, and select **Demo**. For the new green controls, choose **Play your putts · virtual** under Putting. Keep Auto or manual entry to use the previous scoring options.
2. On the tee, **Shape** opens the shot planner. Power scales the chosen swing speed, curve changes the spin axis, and launch changes loft. The estimate uses the selected weather, target direction, altitude and terrain. Hit shot plays those inputs. The separate **Demo shot** button still produces a randomized swing. **Camera** opens inspection, slope, zoom and map controls.
3. On a green, choose **Play putt**. Set a line relative to the cup and a pace in metres of dry, level rollout. Arrows point downhill where the elevation grid resolves slope. Set extra pace uphill or in rain. A fast putt can cross the cup. A miss can leave the green. Water and simulator OB add a penalty and replay from the previous spot. At ten virtual putts the player picks up.
4. For a live session, pair the Garmin Approach R10 as usual and select **Live R10**. The planner is unavailable. Measured launches follow the existing flight and collision path. Virtual putting is a touch control even in live rounds. It updates scores without creating radar shots. Shots received while putting do not advance the hole.

## Rendering and limits

Hybrid uses offline Poly Haven sky photography, distance haze, two-sided canopy lighting, turf detail and mowing bands. Mapped courses gain tee markers, revised tee framing, a closer chase camera and a short projected trail and live distance and height above the launch point. The sky has a procedural fallback. The sky ridges and tee markers are visual details only. Mapped geometry, the aerodynamic calibration and the Bluetooth protocol are unchanged. Terrain, green break, tree shapes, collision heights and carry remain estimates. Flat courses have no measured break. This is a mobile WebGL renderer with approximate scenery.

## Verification

Run the existing workflow against the branch with the new archive. For a local renderer build, extract r10-source.zip, install the package dependencies and run `npm run build:three`. For focused tests run `node tests/precision.test.js`, `node tests/course.test.js` and `node tests/ui-smoke.test.js`. For a browser check, serve the built assets using `python3 -m http.server 3000 --bind 127.0.0.1 --directory app/src/main/assets`, install Playwright Chromium, and run `node tests/precision-browser.cjs` in another terminal. For the complete Android build the workflow additionally generates and verifies the 318 embedded speech files. Browser previews lack native Bluetooth, Android services and the generated commentary pack.

Before relying on a device, test the R10 handshake, live launch direction and spin conventions, a full hole with virtual putting, session resume and sustained frame rate on the target Android hardware. No physical radar, phone GPU or reference launch monitor was used for this release.
