# R10 Private Range 0.70.0-alpha · Android 94

## Play a putt on the green

In **Play a round**, select **Demo** or **Live R10**. Under **Putting**, choose **Play your putts · virtual**. Use **3D course** with **Hybrid scenery**. **High** remains the default. A previously saved graphics setting still takes priority.

When you reach the green, tap **Play putt**. Drag across the green to set the starting line, or use the **Line** slider. The dashed line shows your aim. Arrows point downhill. Tap **Slope grid** to hide them. The slope readout is an estimate based on the game's rolling model and elevation data. It cannot resolve every contour of a real green.

**Flat pace** is how far the ball would travel on a dry, level green. Add pace going uphill. Tap **Putt** once to commit the stroke. The camera follows the ball along the simulated path. **Top view** keeps the same aim and pace. **Back** closes the controls without scoring a stroke. The overhead view remains available on 2D and fallback renderers.

Live shots still come from the R10. Putting in this mode uses touch controls. Automatic and manual putt scoring remain available.

## Course visuals

- The green has a mown fringe. The flag moves with the selected wind above a striped flagstick and a 108 mm cup.
- Shoreline depth, filtered ripples and reflections give ponds more texture. High and Medium add bent reeds at mapped banks. The shoreline graphics use the existing hazard boundary.
- Tree shade blends into the rough. The hard boundaries of woodland polygons no longer determine the ground colour.
- The course maps, collision rules, ball physics, R10 input and scoring are unchanged.

## Before installing

Android debug builds may have different signing certificates. Export your shot history and round scorecards before replacing the app. Uninstalling clears local data. CSV exports are records and cannot restore a saved round.

The Android workflow builds from r10-source.zip. The browser demo supports simulated shots. A paired R10 needs Android. Frame rate, battery use and outdoor performance on a Galaxy S23 need testing on the phone.
