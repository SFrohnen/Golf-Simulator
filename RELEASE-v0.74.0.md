# Private Range 0.74.0-alpha · Android 99

This release combines the planned vegetation, shoreline, turf, light and scenery updates. It includes the [short putt fix](RELEASE-v0.73.1.md). High remains the default. Existing graphics preferences are preserved.

## What to look for

- **Trier 16 in early morning.** Look across the valley for different foreground crowns and layered mist on distant ridges. Nearby trees have varied colours, crown widths and lean. Close High views add forked branches. Smaller leaf groups respond to gusts.
- **Weiherhof 9 in rain.** Look at the dark wet soil, silt, small stones among reeds and reflected sky at the waterline. The edge follows the existing mapped hazard. Splash effects may straddle the bank.
- **Kikuoka 10 at sunset.** Look for calmer reflections between gusts, the warm sky opposite the sun, and cooler cloud shadows over the turf.
- **Weiherhof 1 near the bunker.** The transitions from short grass to rough and the rim of the sand use a varying width, with darker soil along the lip.

The extra branch geometry and bank stones use existing batches. Low and aerial views skip the extra near detail. Distant field patterns and tree shapes are visual approximations. The course maps, collision rules, shot model, scoring and Bluetooth code are unchanged. The six [individual hole reports](https://github.com/SFrohnen/Golf-Simulator/issues/1) remain on the backlog.

## Checks

Run `node tests/scenery.test.js` for repeatability, geometry limits and placement. The Three.js suite includes these checks. Follow the [packaged game tests](RELEASE-v0.73.1.md#verification) for the 25 simulated rounds, or run `node tests/conditions-browser.cjs` with the built assets served at localhost on port 3000 for a broadcast shot and virtual putt. Browser tests cannot measure sustained performance on a physical S23 or verify a live R10 connection.

## Install

Extract the Android ZIP and open app-debug.apk. Debug certificates can change. If Android requires removal of an older build, first finish any active round, use **History → Export CSV** and **Export scorecard CSV** for records you want to keep. Uninstalling clears saved rounds. CSV files cannot restore an active game.
