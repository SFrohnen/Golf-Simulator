# Inspect the iron swing

Download [Private-Range-Swing.blend](Private-Range-Swing.blend) and open it in Blender 4.3.2. Press Space to play. The 60 Hz timeline marks address at frame 1, the top at 56, impact at 76 and the finish at 113. Orbit with the middle mouse button. Enable viewport overlays to display the bones. The armature has independent, baked transforms. Select it in Pose Mode to examine the joints in the Action Editor.

The 28,762-triangle player uses the simulator's High mesh and vertex weights. The club is a simple reference aligned to the grip and club head. The ball disappears after impact. Studio lights, Cycles materials and the floor are for inspection. Use the Android replay to judge the on-course appearance. This is a retargeted CMU 64_01 demonstration with a separately animated club, with no tracking of the person using the R10.

## Rebuild from the game

Use Blender 4.3.2 and Node. From the repository root on Linux or macOS, with a fresh build directory, run the following.

```sh
unzip -q r10-source.zip -d swing-build
cd swing-build
npm install --no-audit --no-fund
node tools/build-three.mjs
blender -b --factory-startup --python-exit-code 1 -P tools/characters/build.py
node ../characters/motion/poses.cjs
blender -b --factory-startup --python-exit-code 1 -P ../characters/motion/swing.py
```

The intermediate poses.json records the actual Three.js bone matrices and samples every 43rd vertex. The Blender script compares the deformed positions at all 113 frames with a tolerance of 0.02 mm before saving. This checks the conversion only. Realism needs separate visual review. The export goes from game to Blender. Edits to this review file do not update the game. Change the source in the Android archive and rebuild to change the replay.

See [the character source credits](../NOTICE.txt).

## Motion source

The resampled tracks are already embedded in stadium.js. To reproduce them from the original capture, run the following in the unpacked swing-build directory with NumPy and SciPy installed. The script checks the original file digest and replaces only the embedded CMU table. The captured hips, wrist center, shoulder rotation and tilt, and heel height drive the presentation. Hand clearance, timing, elbow and knee positions, and club orientation are adapted to the game's rig and fixed ball location.

```sh
curl -fsSL https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/064/64_01.bvh -o swing.bvh
python3 ../characters/motion/retarget.py
```
