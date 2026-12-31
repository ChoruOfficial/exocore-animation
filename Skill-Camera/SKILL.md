---
name: "exocore-camera"
description: "Create motivated native camera motion, balanced light, geometry depth and focus."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.camera"
---

# Camera, Depth and Cinematic Lighting

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Read camera, scene3d and advanced_shaders from the actual MCP. In 2D make foreground, subject and background independent native layers; use moving camera/layer parallax only when it serves the subject. Avoid random zoom and shake. Keep the story subject's eyes and key action within a readable safe area on mobile. Check moving text is readable; trim cuts before applying motion keys. Use separate lighting accents and gradients as stylistic approximations, never claim 2D artwork computes physical shadow geometry.

In native 3D, use scene3d_get, inspect supported renderer, actual part indices/revisions and camera settings. Place a stable key light or coherent ambiance, maintain correct scale, color and visible contact. Use actual documented look/material controls, procedural material patterns on appropriate parts, smooth shading on genuinely rounded geometry when supported. Check `scene_shader_capabilities` before enabling GPU finish; if unavailable keep supported CPU shading. Scene look, practical lights, native sky and shader finish have distinct jobs. Use native directional shadow controls, not a generic whole-frame glow to fake shadows. Reflection, volume, shader and depth effects must be observed on actual geometry, not inferred from labels. Avoid rendering all advanced effects on low-memory devices.

Motivate a pan, track, orbit or reveal by an actor/action. Author object motion first, inspect target part index then use scene3d_edit camera_track when present. Validate and bake a new camera path after changes to actor animation; baked tracks are not permanent constraints. Check first, middle and final visible frames, nearby contact and silhouettes. Re-read current scene revision after each structural change.

```jsonl
{"name":"scene3d_edit","arguments":{"project_id":"$PROJECT","layer_id":"$SCENE","revision":"$REV","actions":[{"op":"look","settings":{"shadow":0.8,"occlusion":0.6,"haze":0.1,"warmth":0.2,"vignette":0.1}}],"validate_only":true}}
{"name":"scene3d_edit","arguments":{"project_id":"$PROJECT","layer_id":"$SCENE","revision":"$REV","actions":[{"op":"camera_track","track":{"start_frame":0,"end_frame":24,"target_part":0,"relative_eye":true,"eye_start":[0,-0.1,1.8],"eye_end":[0.35,-0.1,1.4],"lens_start":0,"lens_end":12,"step":1,"easing":"ease-in-out"}}],"validate_only":true}}
```

Part index 0 and sample frames are placeholders; replace them after inspection. A camera track must follow actual sampled geometry. Compare same frame and camera between lighting trials. Ensure texture, character face and dark region remain readable. Use lighting strength matching for sky where needed rather than hardcoded brightness. No automatic global ray-traced PBR claim. Keep camera, lights, objects and keyframes in the editable project.
