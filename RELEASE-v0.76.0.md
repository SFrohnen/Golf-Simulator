# Private Range 0.76.0-alpha · Android 101

Start a fresh round with the 3D course enabled. High remains the default. The Hybrid preset adds photographic bark relief on trunks and branches and finer grain on bunker sand. Both textures are bundled offline under [Poly Haven CC0](https://polyhaven.com/license).

## Six holes to check

- Weiherhof A6 and A7 now have fairways in the terrain mesh and lie calculation. A7 keeps the bunker and pond. B7 (A/B 16) has more room along the first 122 m of the tee line. The same edits apply to shared loops in A/C and B/C.
- Kikuoka 4 now has two playable trees approximately 200 and 240 m down the hole. On 9, a row of trees frames the left side and a conifer stands near the right approach. The ponds and bunkers retain their existing footprints.
- Trier 18 retains tree cover around the green. The right edge of the woods now sits farther back from the final approach.

The new fairway boundaries, crown locations, heights and tree clearances are estimates. They use the licensed aerials credited in course-data-license.txt and player feedback. The official terrain samples, 14 measured tree heights, tees, pins, routes and R10 protocol are unchanged. The updated surfaces and trees can affect shot outcomes.

## References and checks

[Weiherhof](https://golfpark-weiherhof.com/golfplatz/) · [Kikuoka hole flyovers](https://www.kikuoka.lu/about-us-facility/holes-videos) · [Trier birdie book, page 22](https://www.golf-club-trier.de/fileadmin/content/Sonstiges/Birdie_Book_GC_Trier_web.pdf#page=22) · [Field reports](https://github.com/SFrohnen/Golf-Simulator/issues/1)

Run `node tests/official-data-merge.test.js` and `node tests/course-world.test.js` after extraction. The [visual review](tests/visual-review.cjs) includes six review76 views after building the renderer assets. The one-time map migration is supplied for reproducibility against the v0.75 source only. The packaged maps already include the changes.

## Install

Finish active rounds first. Export both CSVs from History before removing an older build. Different signing certificates require uninstalling the previous build. This deletes app data and CSVs cannot restore saved rounds.
