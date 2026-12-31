---
name: "exocore-sky"
description: "Replace an imported sky, correct masks, and match night, dusk or daylight lighting in 2D and native 3D."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.sky"
---

# Adaptive Sky Replacement

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

## Photo and video
Use existing user-selected photo or video. Read built-in `sky` skill. Call `sky_presets_list` to obtain actual stable IDs and reported lighting_condition. The current implementation has 42 procedural presets; don't assume a fixed count or use unadvertised IDs. Read `sky_replacement_get` and preview original pixels at the intended frame. Use `analysis:"deep"` for detailed multiscale edges, `fast` for a cheaper iteration; start with strength 1 and scene lighting 0.65. Adjust sensitivity, strength and lighting from visible results. The source pixels, timing and audio stay unchanged. Zero lighting preserves original foreground colors; disabled restores the original layer. No usable sky means no grade. For night/eclipses and storm, inspect actual foreground brightness, contrast and readability; adapt to the actual source rather than simply darkening everything. This is not physical shadow reconstruction.
- `sky_mask_refine` uses source-normalized points and brush diameter 0.001–0.5 of the shorter source edge. Use mode add_sky to include missed sky; restore excludes background replacement from a foreground object.
- For video, specify inclusive clip-local start_frame/end_frame for each stroke; only use whole_clip:true if the user explicitly wants the same brush across a demonstrably consistent shot. Brush strokes don't track moving people or trees. Use append/replace/clear intentionally and review actual frames on both sides of cuts.
- Use `validate_only:true` before a significant change, then commit once. No visible difference is not a successful replacement. Check near skyline, hair, glass, foliage, holes and reflected blue objects; correct mistakes, or leave the original if not possible.

```jsonl
{"name":"sky_presets_list","arguments":{}}
{"name":"sky_replacement_get","arguments":{"project_id":"$PROJECT","layer_id":"$IMAGE"}}
{"name":"sky_replacement_set","arguments":{"project_id":"$PROJECT","layer_id":"$IMAGE","preset":"supreme-cumulus","analysis":"deep","lighting":0.65,"strength":1,"validate_only":true}}
{"name":"sky_mask_refine","arguments":{"project_id":"$PROJECT","layer_id":"$IMAGE","action":"append","strokes":[{"mode":"restore","diameter":0.025,"hardness":0.8,"points":[[0.44,0.28],[0.47,0.28]]}],"validate_only":true}}
```

## Native 3D Studio
Read scene3d_get and the built-in scene3d topic. Verify the layer supports native sky. use the real scene revision in `scene3d_edit`; choose a listed sky preset, panorama rotation in −360…360, ambient amount 0–1. Ambient matching follows the sky but does not recreate physical reflections/cast shadows. Directional cast shadows and material/scene look controls are separate native features. Clear sky with settings:null. A supported native camera rotates through the environment; translation should not move an infinitely distant sky. A sampled imported shot camera may not be compatible.
```jsonl
{"name":"scene3d_edit","arguments":{"project_id":"$PROJECT","layer_id":"$SCENE","revision":"$REV","actions":[{"op":"sky","settings":{"preset":"supreme-cumulus","rotation":0,"ambient":0.24}}],"validate_only":true}}
```
Inspect the real scene at multiple angles. Do not apply 2D sky removal to a flattened preview to impersonate native 3D. Save and reopen, verify original layer still recoverable, then render test video when requested.
