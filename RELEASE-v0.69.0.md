# R10 Private Range 0.69.0-alpha · Android 93

## Try it on a Galaxy S23

Start a Demo round on Trier, Hole 1. In **View**, select **3D course**, **Hybrid scenery** and **High**. Select **Broadcast** for a tee, chase and landing sequence. **Minimal HUD** hides the inset map, title, extra tips and tournament commentary. The shot controls, connection status, wind, lie and score stay accessible. Tap the same button to restore the full display. This preference survives a restart.

High is the default on every device, including the Galaxy S23. Existing saved choices take priority. If the phone gets warm or flight playback stutters, switch to Medium or Low. Low retains ground shading and skips detailed limbs, grass clusters and spray. The 3D framebuffer has a ceiling of about 2.07 million pixels at rest and 1.15 million in motion, with the existing adaptive scale applied to motion. Text and touch input keep their own resolution. Actual frame rate, battery use and outdoor thermal behavior require a physical device.

## Scenery and replay

- Nearby trees combine textured foliage, tapered branches and seeded leaf clusters. Distant trees share a lighter mesh. Overhead views retain solid 3D crowns. Vegetation uses the existing mapped positions and stays offline.
- A per-hole texture adds shade under trees and projects soft shadows with the sun angle. Rough, mown grass, sand and paths have separate surface treatments.
- Downhill views use local camera clearance to keep nearby turf visible. The sky now filters continuously across the panorama seam.
- Simple four-corner buildings gain pitched roofs. Tee markers have beveled edges and a contrasting stripe.
- Broadcast is available in normal rounds. Bunker and water contact can show a brief spray during playback. These effects use the existing shot timeline.
- Garmin input, course survey data, scoring and collision calculations are unchanged. The replay and foliage enhancements are visual approximations.

The Android workflow builds from r10-source.zip. The browser preview supports Demo. Live BLE requires the Android app and a paired Approach R10. Export your history before replacing a debug build. Different signing certificates can prevent an in-place update and uninstalling removes local app data.
