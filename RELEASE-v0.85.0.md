# Private Range 0.85.0-alpha · Android 111

Start with [the engineering handover](HANDOVER.md). This visual update follows the [dense cover rules](RELEASE-v0.84.0.md).

* Fairways have softer mowing bands and grass transitions. Inspect Trier 16 and Weiherhof B3 at High.
* Kikuoka gets a pitched clubhouse roof, hotel wings and service buildings. Weiherhof gets a pond-facing terrace. Trier gets a terrace with parasols and covered practice stalls. Inspect Kikuoka 9 and the approaches to Weiherhof and Trier 18. Foundations extend downhill to reduce gaps.
* Sand dips inside the mapped boundary. Seams stay fixed and the exposed edge varies in height. Ordinary shots and deflections blend onto the displayed bed. Compare the greenside bunkers on Weiherhof and Kikuoka 1.
* The buildings are decorative interpretations. Rooflines, offsets and sand depths are estimates. These edits do not add building collisions or change the elevation survey, hazard boundaries, penalties, default High setting or live R10 timing.

Visual references include the clubs’ own photos from [Kikuoka](https://www.kikuoka.lu/images/golfclub/golfplatz-kikuoka.jpg), [Weiherhof](https://golfpark-weiherhof.com/wp-content/uploads/2025/05/Clubhaus-0139-scaled-1.webp) and [Trier](https://www.golf-club-trier.de/club/gastronomie). No reference photo is embedded in the models.

Run `node tests/course-finish.test.js` from extracted source to check bed depth, seam locking, normal and deflected finishes, building placement and mesh budgets on all five layouts. Real S23 performance and R10 timing require hardware checks.
