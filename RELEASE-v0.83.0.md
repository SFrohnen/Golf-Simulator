# Private Range 0.83.0-alpha

Android version 109. Install over the matching signed release to retain local rounds, sessions and preferences. High remains the initial graphics setting.

## Playing a round
- Resume a saved round from the clubhouse or select a course and set up play.
- Tap visible ground to aim. Drag the distance label to fine-tune your target or double-tap it to scout. Tap the ball to return. Use Map for blind shots and doglegs.
- Pin aims at the flag. The curved arrow undoes an aim change within the current turn. It never removes a recorded shot.
- Use the club selector at lower left. The upper right menu contains scorecard, camera, shot history, settings and Save & exit. Tap the connection indicator for R10 controls.
- Live shots use the existing simulator timing. No golfer animation delays the ball launch. Practice accepts matching shots automatically during an active challenge.
- Tap the result or swipe it up for launch metrics and replay. Shot details remain available from the menu. Dispersion shows up to 30 matching shots from the current session, starting with the second shot for that club and source.

## Driving range
Tap a suggested distance, swipe the distance left or right to step through presets, or tap the number for exact entry from 1 to 400 metres. Hold plus or minus for continuous adjustment.

## Outdoor use
Enable Outdoor mode for larger controls and more contrast. Optional spoken distances and results use an installed English offline Android voice. Turn sound on for announcements. Recorded commentary remains separate.

## Browser check
After preparing the offline assets, serve app/src/main/assets on localhost port 3833 and run node tests/play-browser.cjs and node tests/play-portrait.cjs with Playwright and Chromium installed. Set PLAY_URL to change the address. Set SNAP=1 to write review images to the current directory.
