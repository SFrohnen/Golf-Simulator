# Private Range 0.78.1-alpha · Android 104

[Replay instructions and Blender integration](RELEASE-v0.78.0.md) · [Local signing](signing/README.md)

High starts close AI replays with the detailed golfer. The local Blender 4.3 export contains 27,264 triangles in that model, 6,825 in the lighter golfer, 5,773 in the caddie and 1,148 per featured spectator. The extra golfer geometry is active only during the swing. The renderer uses the lighter golfer for wider views, lower settings and when the existing motion budget reduces render scale to 79% or lower. This does not change the default High setting.

The new model uses a continuous strip of fabric across each knee and a continuous arm surface across each elbow. Blender vertex weights determine how much each joint moves the surface. The phone keeps the indexed body meshes on the GPU, updating joint matrices each frame. The cap now tilts toward the ball through impact. The portrait edge tucks into the neck and the caddie wears a single outer bib surface to prevent clipping. Surface shading adds a knit pattern, face shading and cloth folds. The Blender scene is a model source, with movement driven by the simulator. The animation uses approximate golf poses rather than recorded swing data. It does not reproduce an individual's swing.

The tests cover Blender export limits, shared geometry across 120 poses, level switching, replay timing and WebGL close-up frames. These tests cannot establish sustained Galaxy S23 frame rates or thermal behavior.

The club now follows an angular path with a delayed release. The simulated iron head reaches about 31 m/s through contact. The two-bone arm and leg solver keeps segment lengths stable. These visuals do not change R10 data, the measured flight or the replay impact time. The repository's characters/motion folder includes an editable Blender Action for inspecting this swing.
