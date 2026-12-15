# Private Range 0.84.0-alpha

Android build 110. High remains the initial graphics setting. Existing signed installations can update in place. Live R10 timing is unchanged.

## Play the landing area

Try Weiherhof B3 on A/B hole 12 or B/C hole 3. Check both strips beside the fairway. Tap the map or the course to inspect your intended landing spot. Allow room for rollout.

- Tan long rough slows a rolling ball. You can play the next shot from there.
- Rust high grass and dark olive thickets are dense cover. A ball landing or rolling into a dense cell is lost. Count the shot plus one penalty stroke and play again from the previous spot. Flying above the patch is safe. The game models the lie at ground level, without a separate midair branch collision for these shrubs.
- This is a deterministic simulator rule. A scramble charges the penalty only if the team selects that shot. Existing water, woodland and out-of-bounds rules still apply. The round menu includes the colour key.

## Scope and limitations

Trier, Kikuoka and Weiherhof A/B, A/C and B/C use one-metre estimates from the bundled licensed aerials (Trier 2026, Luxembourg summer 2025, Saarland 2022). Weiherhof B3 has additional manually traced growth based on player feedback. Colours, shadows and texture can misidentify vegetation. Areas missed by the imagery, individual bushes, seasonal mowing and the actual chance of finding a ball require field verification. Standard fairways, tee areas, greens, bunkers and mapped paths are excluded from the new layer. No new hazards were forced into clear corridors.

High and Medium use two capped batches of plants. The underlying cover tint and scoring map are independent of plant detail. The most distant clumps use the ground colour. No measured S23 frame rate or thermal result is available.

## Verification

Run node tests/wild-cover.test.js for coverage, both B3 origins, penalties, scramble, rollout and flyover checks. Run node tests/cover-browser.cjs with PLAY_URL pointing at a local assets server for the map warning and result card. The UI test injects a lost-shot result to isolate presentation. The scoring test independently simulates impact and roll.

The precomputed coverage ships in course-world-data.js. Regenerate with python3 tools/map_wild_cover.py from the source directory with NumPy, Pillow and SciPy installed. Set COVER_OUT to an existing directory to inspect the numbered class masks. Validate world data and update the reviewed SHA-256 manifest after any intentional data change. Course credits are in app/src/main/assets/course-data-license.txt.
