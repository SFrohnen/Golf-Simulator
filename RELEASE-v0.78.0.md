# Private Range 0.78.0-alpha · Android 103

## Watch the characters

Choose a tournament with Tournament or Immersive presentation. Open **AI group**, select a full shot and start **TV replay**. Try the 0.5× control to inspect the downswing and contact. **Watch last AI shot** also supports recorded AI shots. Human R10 shots and Simulation mode retain a clear view. High remains the default. Caddies require a safe position and Medium or High quality. They may be outside the frame in portrait.

The golfer follows a keyframed presentation swing with synchronized release, wrist and elbow movement, torso rotation, weight shift and heel lift. The measured ball path is kept separate. This does not reconstruct the user's body motion. Short shots aimed within 3 m skip the character introduction. The first version uses a single full-swing animation and iron model. The same gallery locations and spectator limits apply. A subset of the gallery uses the new Blender models with moving arms. Farther spectators retain the original simple geometry.

## Blender

The Android workflow on codex/precision-golf runs Blender headlessly before assembly, tests the exported geometry and verifies that the APK includes those meshes. No Blender install, account, API key or plug-in is required on the phone. The Private-Range-Blender artifact contains the editable scene and the export. The source ZIP contains the Blender generator and its CC0 inputs under tools/characters. See app/src/main/assets/players-license.txt. From an extracted source root run

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/characters/build.py
node tests/players.test.js
```

The Blender file contains segmented meshes. The runtime poses them in players.js and stadium.js. Regeneration starts from the generator and source meshes. Changes made only in a local .blend file will not automatically transfer back to the generator.

## Install

Follow signing/README.md. Use a single backed-up key for all updates. The unsigned build input cannot be installed directly. For a first move from v0.76, keep the old app until a signed build is ready, export both CSV files and finish any active round before removing v0.76. Its debug certificate cannot be reused. Uninstalling clears saved rounds.
