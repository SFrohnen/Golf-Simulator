# R10 Private Range 0.73.0-alpha · Android 97

This update combines course lighting, weather effects and shot presentation. It includes the [landscape, grass and bunker changes](RELEASE-v0.72.0.md). **High** remains the default. Saved quality choices are preserved.

## On the course

Select **Hybrid scenery** and **3D course**. Try Trier 16 in early morning and at sunset. At Kikuoka 10, watch the highlights on the ponds. At Weiherhof, inspect the water in rain.

- The sky, trees, ground and water share one light direction for each of the five weather presets. Morning and evening light come from opposite sides. The presets are artistic estimates, independent of the current time or location.
- Tree shadows extend along the light direction. The nearby shadow map follows the camera at rest and snaps to a stable grid. Distance haze is stronger in morning valleys. Wet surfaces catch softer light. Raindrops disturb nearby ponds at Medium and High.
- These effects use the existing render passes. The app preserves the lower resolution budget during flight and the simpler Low and aerial views.

## Following a shot

The in-flight readout shows travel distance and height above the terrain. At first contact, watch for the landing surface, followed by carry and running distance. A brief ring shows where the ball landed. Water and bunker impacts have their own effects. Low skips the extra contact graphics.

Use **Broadcast** for the side view of the landing. The camera cuts ahead of contact, follows longer runs and settles beside the finish. The view slows around the first bounce and hides the next aiming guides until the landing view ends.

All positions and results come from the existing shot log and terrain. Ball physics, scoring, penalty rules, course data and the R10 connection are unchanged. The [six individual hole reviews](https://github.com/SFrohnen/Golf-Simulator/issues/1) remain separate.

## Reproducing the checks

- Run `node tests/lighting-shot.test.js` for the light directions, canopy coverage, shot timing, hazard entry and score isolation.
- Serve the built assets at localhost on port 3000 and run `node tests/conditions-browser.cjs` with Playwright. This exercises a simulated R10 shot at Trier 4, the broadcast view, a reload, a wet-green putt and scoring. The optional argument is an output prefix for screenshots.
- Run `node tests/visual-review.cjs` after preparing the offline assets to include ten new weather comparisons in the full review.

Browser tests cannot verify sustained Galaxy S23 performance or live Bluetooth communication with a physical R10.

## Installing a debug build

Save your records with **History → Export CSV** and the round's **Export scorecard CSV** before removing an older build. Debug signing keys can differ between builds. Removing the app clears its data, including unfinished rounds. The CSVs are records only and cannot restore a saved round.
