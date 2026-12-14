# Private Range 0.75.0-alpha · Android 100

## Broadcast view

Choose **3D course** and **View → Broadcast**. The first view shows launch, then a moving camera follows the ball from behind. Longer shots get a wider sweep. The view switches to the landing side before contact, follows the run and moves closer during the finish. Short chips get tighter framing.

The new graphic shows the selected club, launch speed in m/s, spin in rpm when available, bounce, rollout and final distance to the pin or penalty. Clean view hides the graphic. Replay keeps its own presentation state. The close putting camera from 0.73.1 and the course scenery from 0.74 remain in place. High remains the default.

## Sound and commentary

In **Immersive** or **Tournament** presentation, listen for gusts in leaves, morning birds and rain. Music and an internet connection are unnecessary. Commentary lowers the ambient and spectator mix while the voices are playing. Effects stay audible. The 318 existing offline recordings supply the voices. New distance and outcome details appear as text. Use **Text only** for captions without voices.

The ball makes distinct sounds on turf, greens, trees, water and sand. A ball that bounces on land and rolls into water makes a splash at the bank. Replay repeats the impacts without recording another shot. Score feedback also covers virtual putts.

## Verification

Run the [previous release checks](RELEASE-v0.74.0.md#checks) and the new camera and contact checks with the following commands. The browser test needs Playwright, Chromium and the built speech pack.

```sh
node tests/broadcast.test.js
node tests/offline-audio-browser.cjs
```

The shot model, course mapping, scoring and native R10 communication remain unchanged. Live Bluetooth and sustained phone performance need a physical device.

## Installation

Export history and scorecards before removing any earlier debug build. Android requires a fresh installation when the signing certificate changes. Uninstalling clears saved rounds. CSV files are records and cannot restore a round.
