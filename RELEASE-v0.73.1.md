# R10 Private Range 0.73.1-alpha · Android 98

Includes the [lighting, weather and broadcast changes in 0.73.0](RELEASE-v0.73.0.md). High remains the default. The virtual putting camera can now render ground as close as 25 cm. This prevents a blank strip at the bottom of short putts. Normal course and aerial cameras keep their existing depth settings.

## Verification

Extract the assets folder from each trusted APK with unzip. From the extracted source directory, run the following checks with Node 22. The browser test uses the project’s Playwright dependency and Chromium.

```sh
node tests/rounds.cjs current/assets previous/assets
npm ci
npx playwright install chromium
node tests/hazards.cjs current/assets screenshots
```

The first command compares seeded rounds across the five layouts and five weather settings. Omit the previous directory to check only the current build. The second test plays through water, sand, slow motion, a reload and a 60 cm putt at Kikuoka 10 using simulated inputs. Inspect screenshots/putt.png for complete coverage at the bottom of the green. At the pond edge the splash can overlap the bank. Physical R10 pairing and sustained phone performance require device testing.

## Installation

Export history and scorecards before removing any earlier debug build. Android requires a fresh install when the signing certificate changes. Uninstalling clears saved rounds. CSV files cannot restore a round.
