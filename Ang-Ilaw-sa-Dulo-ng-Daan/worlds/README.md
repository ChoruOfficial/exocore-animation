# Luminous Filipino interiors — Original 3D worlds

Two independently editable environmental sets: a sunlit Filipino classroom and an indoor family living/dining room. All geometry, art, labels and base-color textures are original procedural creations; no frames, screenshots, textures or exact character identities from the supplied videos are embedded.

## Files and editing
- `classroom/classroom.blend`, `house/house.blend`: organized Blender scenes with named architecture, windows, props, furniture, lights and camera. Procedural microtexture, translucent louvers and physically shaded light are included.
- `classroom/classroom.glb`, `house/house.glb`: portable textured glTF 2.0 binary including authored furniture and separate props. Imported geometry remains editable as model parts in compatible applications. Lights and camera intentionally remain in Blender scene; set native ExoMotion camera and lighting yourself.
- `*-native.glb`: optimized grouped geometry with true material base RGB and no image texture/transmission dependency for official ExoMotion 1.1.5; all major object groups stay named. Built with `source/export_native.py`.
- `asset.json` in each directory: coordinate system, stage/camera defaults and measured mesh stats. Stage in Blender is x -1.1..1.1, y -1.7..-0.4, Z=0. Model up axis is converted to glTF's Y-up automatically.
- `*.jpg` are actual original Blender Cycles renders, not captured from supplied videos. Preview frames use spatial noise reduction and mild color grading to compensate for unavailable OpenImageDenoise; residual Monte Carlo grain may be visible.
- `source/build_worlds.py`: deterministic reproducible scene authoring. Run `blender -b -t 4 -P source/build_worlds.py -- classroom`, then `-- house`.
- The `textures/` folder holds original authored procedural color maps; packed in Blender and embedded in glTF. No additional downloads are necessary to view the portable assets.

## Render style / native ExoMotion compatibility
The sample scene uses rounded wood edges; directional grain, seams, scalar roughness and metalness; warm sunlight through segmented jalousie windows, soft doorway fill, teal shadows, capiz-inspired wood grid, original classroom bulletin details, and practical emissive fixtures. Floor/prop geometry casts real shadows. The .blend includes a Cycles sample lighting setup; the portable model's PBR color textures and scalar materials are standard glTF. Do not describe a native ExoMotion result as physically based unless the installed renderer proves it. Older ExoMotion versions can import geometry and base colors but may not support UV textures, transmission, displacement/normal maps, actual path-traced reflection, environmental illumination or skinning. Use native named-material controls, directional/contact shadows, and tested post-processing, with honest visual comparisons. If the import path cannot honor glass transparency, hide parts named JalousieTiltedGlass while retaining frame and slat-edge geometry.

## Careful low-end editing
Open only the scene required for a shot. Keep stage positions/camera targets consistent, reuse names and count actual triangles before duplicating large worlds. Test a real frame and verify saved/reopened scene, then animate. The goal is not blindly copying another creator's shot or shader internals: match the visible warmth, grounding and visual rhythm with original scene work.
