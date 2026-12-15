# Private Range 0.81.1-alpha · Android 107

The High golfer now has continuous skin from the jaw to the collar. Vertex weights blend between the head and the shoulder frame. The lighter player has a tapered neck. Both fixes address a protruding throat during the turn.

This combines the anatomy and material changes planned for 0.80 and 0.81. Use **AI group** in a Tournament, pick a full shot and start **TV replay**. The introduction retains the retargeted CMU iron swing. Player shots measured by the R10 and Simulation mode retain a clear view.

The High close-up golfer has 28,762 triangles in the local Blender 4.3.2 export. Anatomical face and arm surfaces, polo, trousers and footwear use CC0 MakeHuman assets. One indexed skinned mesh carries a 2048-square color texture with 1024-square normal and roughness maps. The maps are packed into the offline player bundle. The animated Blender review scene embeds the same three maps.

High stays the default. The existing distance and performance fallback uses 6,921 triangles. The caddie and featured spectator remain at 5,773 and 1,148 triangles. The review viewer and CI do not establish thermal performance on a physical S23. This is one fitted outfit and a single retargeted swing. Some fabric intersections and stylized details remain visible at close range.

## Sources and build

See characters/NOTICE.txt and characters/motion/README.md in the repository. The build reads the committed JPEGs. To regenerate them, extract the CC0 system and shirts01 packs linked in NOTICE.txt beside atlas.py and run Blender in background mode with that script. Keep the original skins and clothes subdirectories. The Android workflow uses the contents of r10-source.zip. See [local signing](signing/README.md).
