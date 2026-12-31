# Exocore Modular Character Bases

Original neutral, stylized native 3D-ready models: three skin-tone variants with consistent proportions so new character identity, costume, hair and face can be authored without rebuilding the body. These are essentially featureless mannequin-like neutral base torsos, not anatomically detailed figures. Their standalone blank bodies contain **no clothing or hair**. No external reference videos/audio, textures, or copied characters are included.

## Folder map
- `bases/` — `base_light`, `base_medium`, `base_deep`; portable GLB (named rigid mesh parts) and editable Blender source (.blend).
- `accessories/` — separately importable short hair, bob hair, school uniform and daywear. Place at the original character origin and attach to the correct part.
- `assembled_examples/` — optional dressed demonstration models, not a replacement for the neutral bases.
- `motion/` — Blender walking example, source-pose validation JSON. 24 FPS, frames 0–48 inclusive (two seconds between endpoints). This is an actual keyframed Blender asset; glTF animation import is not assumed.
- `source/` — original Blender scripts for generating, attaching, validating, and animating the rigid parts.
- `previews/` — real Blender renders and numerical verification.
- `manifest.json` — exact file hashes and size inventory.

## Skin / materials
| Tone | Face | Body |
|---|---|---|
| light | #F1CBA9 | #D4A680 |
| medium | #C99261 | #A76C43 |
| deep | #875436 | #6D412B |

Use the variation naturally, not as a hierarchy of value or uniform ethnicity. The dark ink-colored slim arms and legs are a stylized design. Color, clothing and hairstyle are independent. Skin uses a matte material and face details use real thin meshes rather than baked camera-facing pictures. Fully volumetric head, torso and limbs are shaded with physically-based Blender material inputs; native ExoMotion may import RGB but currently differ in smooth normals, lighting and material interpretation. Compare actual native preview; do not claim matching Blender GPU output automatically.

## Coordinates
Blender source: +Z up, frontal direction -Y, ground Z≈0. Standard glTF export changes to +Y up, and Blender reimport returns +Z. Character height from GLB bounds: 1.939 m. To animate, identify the actual imported part IDs by semantic names rather than assuming indices. Each base has 34 mesh parts and 6 non-rendering empty sockets. Confirm whether the target importer preserves hierarchy; otherwise reconstruct it explicitly from the guide.

| Part | Blender pivot (X,Y,Z) |
|---|---|
| root_body | (0,0,.625) |
| head | (0,0,1.276) |
| arm_L/R_upper | (±.235,0,1.152) |
| arm_L/R_forearm | (±.337,-.023,.950) |
| hand_L/R | (±.305,-.052,.749) |
| leg_L/R_thigh | (±.110,.008,.620) |
| leg_L/R_shin | (±.125,-.008,.338) |
| foot_L/R | (±.125,.004,.057) |

Left uses negative X; right positive X. Face mesh parts (eye whites, pupils, catchlights, eyebrows, cheeks, mouth) are nested under head and eyes; grouping and rotations preserve local child placement. Attachment sockets parent to body, head or hands. Turn head gently, use eye scale for blink or replace face glyphs with expressive alternatives. Use actual aligned speech timing if dialogue exists.

## Modular attachment
1. Import one neutral GLB, inspect its actual node names and transform hierarchy.
2. Import an accessory at exactly the neutral base's world position without applying an arbitrary asset normalization scale.
3. Hair objects parent under `head`; sleeves under corresponding `arm_L_upper` or `arm_R_upper`; clothing body parts under `root_body`. Preserve each object's world matrix when parenting. Confirm shoulder/hand motion and no clothing clipping with preview at rest and under a pose. Blender recipe: `source/assemble_example.py`.
4. For portability, export a distinct new assembled GLB or save a new editable working project. Never overwrite the neutral base as an incidental side effect.

## Walking
The Blender example uses world-space two-bone analytic IK for each rigid leg, with planted stance ankles alternating every 12 frames, eased rising swing arcs, actual forward root motion, arm counter-swing, elbow flex, head reaction and blink keys. Preserve contacts by solving to the planted world target per frame; don't simply translate a sliding sprite. The measured maximum stance ankle target error is 1.2666e-7 source metres in the exact Blender pose evaluation. This is an authoring example, not an assertion that ExoMotion currently exposes runtime IK. For native MCP, use actual part parenting and keyframes and sample world pivots as supported. If not supported, document the limitation and visually inspect real rendered output.

## Verification and compatibility
Blender 4.3.2 opened all base and accessory GLBs. All three bases have 34 mesh parts, 14,668 triangles and 1.939 m visible height. All named joints, parents, foot floor height and absence of hair/clothing were confirmed. A 34-degree upper-arm rotation after setting imported rotation mode to XYZ moved its child hand by 0.23918m with zero shoulder-pivot drift. The rigid hierarchy is not weighted skinning. Dressed variants are optional and may require render-quality checks when attached to more extreme poses. Desktop Blender verification is not a physical Android-device performance claim.

Run from this folder in Blender 4.3+:
```bash
blender -b -t 4 --python source/build_bases.py
blender -b -t 4 --python source/assemble_example.py
blender -b -t 4 --python source/walk_cycle.py
blender -b -t 4 --python source/verify_and_preview.py
blender -b -t 4 --python source/verify_dressed.py
```
No installable archive, credentials or private data are required. All files are loose and reusable.
