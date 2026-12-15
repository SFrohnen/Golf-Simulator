# Private Range 0.82.0-alpha · Android 108

High remains the default. Live R10 shots keep immediate playback. The startup page now loads the Blender player and spectator scripts that the 0.81.1 preview used but the APK omitted at startup.

- [Course review](RELEASE-v0.76.0.md) covers the six previously reported holes. The existing approximate corrections passed their terrain, clearance and tree impact checks after re-triangulation.
- Rounded bunker edges and cart path bends across five layouts use shared map and terrain outlines. The offline migration in tools/round_course_edges.py applies once to 0.81.1 with Shapely 2.2. The lie may change at a rounded sand edge. Water and green meshes remain protected. Tight path ends may still narrow at mapped boundaries.
- Blender pavilion, practice bays and a parked cart on the practice range. Suitable rectangular footprints use the pavilion on course. These are representative buildings, not surveyed replicas. Scenery is decorative except for tournament stands.
- Tournament stands reserve seats. Featured spectators have varied clothing, head turns and staggered arm reactions. Seated people currently have static poses. All 44 stands placed across the 54 main holes had 24 occupants on High in the local test.
- Collision shapes follow the exported tiers, seats, rails and canopy. Shots can deflect, clear the structure or pass through an opening. A rolling ball stops at contact. Free relief for a resting ball under the structure is an approximation. Test tournament scoring and relief on the phone before competitive play.

Rebuild the scenery from the extracted source root with Blender 4.3 using `blender -b --factory-startup --python-exit-code 1 -P tools/venues/build.py`. Run `node tests/venues.test.js` after the Blender characters have been generated. The source archive includes the generated venue meshes. The S23 frame rate and thermal behavior need a device check.
