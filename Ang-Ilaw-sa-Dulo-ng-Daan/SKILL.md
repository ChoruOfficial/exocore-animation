---
name: exocore-3d-animation
description: Author original native ExoMotion 3D animated stories with expressive articulated characters, Filipino worlds and intentional camera staging.
version: "1.0.1"
author: Choru Official / Exocore Organization
template_id: org.exocore.ang-ilaw
---
# Exocore 3D Animation
The sample film is Ang Ilaw sa Dulo ng Daan. This is a native 3D story template, separate from the original 2D Choru animation catalog. The downloaded project is the editable eight-second opening scene; the full 10-minute story comprises 60 separate editable projects, available on demand in the four companion shot archives. Do not concatenate all scenes into one large project on low-memory devices.

## Native editing workflow
1. Ask for the story, length, characters, locations, language, and aspect ratio only when unspecified. Do not replace an existing project to continue it.
2. List actual MCP tools and capabilities. For existing work, list projects, locate the exact ID, inspect all layers/scene3d parts/keyframes, resume the same project, and preview before changing it. For a new work, open an independent copy of this template.
3. Review the storyboard in story.json. Create new locations driven by story; preserve established character identity. The reusable worlds-and-source.zip contains eight character GLBs, nine native world GLBs, manifests and example source code. Use the existing native 3D import and scene tools, not a flattened video.
4. Author real object, joint, camera and expression keyframes. Keep paths stable and use the actual scene/layer/part IDs. Inspect preview at start/middle/end of every shot. Preserve planted foot contacts and vary acting, camera position and timing. Avoid repeating the same pose or location without storytelling purpose.
5. Keep effects and shader controls within the native renderer's actual advertised capabilities. Use simplified native material, shadow and light settings for low-end devices; compare real GPU/CPU samples before rerendering a long film. No claim of skinned meshes or full physically based materials unless the current engine implements them.
6. For dialogue, obtain aligned word/phoneme timing before generating mouth poses. This example is silent with editable Filipino captions; it does not contain voice audio or true audio-aligned lip sync.
7. Save each original character/world and continuity metadata in the configured private asset library, and verify readback. Save and reopen the project to check identity, timing, transforms and export. Never silently change a prior episode.
8. Export native rendered video and validate actual duration, frame count and visible composition. Do not publish or delete user files without permission.

## Full film and reusable examples
- project.zip: actual opening shot, 8 seconds, native 12 FPS.
- editable-shots-01-15.zip, editable-shots-16-30.zip, editable-shots-31-45.zip and editable-shots-46-60.zip: all 60 independently importable project ZIPs; sequential order is 01 to 60. Download only when needed.
- worlds-and-source.zip: original authored 3D assets and production scripts. The scripts are documented production examples; the original development checkout and companion reference assets are not bundled, so running the entire build pipeline from scratch requires adapting paths/dependencies. GLBs and native project ZIPs are portable.
- story.json and Film.srt: shot/story and subtitle timecodes.
- film-web.mp4: full 600-second silent mobile preview, 360x640, authored 12 FPS and repeated-frame 24 FPS delivery. The long film uses native CPU shading, not full per-frame GPU cinematic finishing.
- verification.json: original decoded native video and output checks. Technical verification is not a guarantee of artistic quality or physical mobile GPU compatibility.
