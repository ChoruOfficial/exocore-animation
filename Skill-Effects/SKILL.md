---
name: "exocore-effects"
description: "Select real native effects according to the action; inspect every visible layer's motion and clarity."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.effects"
---

# Purposeful Effects for Editing

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

**Every visible visual layer must receive an effects review**: does actual motion need Motion Blur or True Motion Blur? Does the shot need Box Blur for focus or transition? Apply only if appropriate. A static sharp title, background, eyes, logo, masked rig group, null, camera or audio layer should not be forced to have blur. Avoid stacked blur and duplicate motion trails, especially when a native 3D scene already provides an appropriate shutter/focus treatment. The goal is natural motion and readability, not a maximum effects count. If the user asks for a no-effects style, respect it.

## Selection and evidence
1. Call `effect_list` with target layer_id, query and preview_supported:true. Page offset by returned item count. Catalog labels do not prove working controls; many are experimental. Read effect_get for canonical ID, supported params, ranges, stage, presets and runtime.unsupported_controls. Check layer_get existing stack.
2. Apply the minimum useful effect using `layer_effect_add`, capture instance ID. Same type generally reuses the instance; do not add duplicate passes by accident. Use `layer_effect_update` for actual parameter values/keyframes and order. Top-level strength is mix; Box Blur uses parameters.strength separately. Effect keyframes are **clip-local frames**, whereas project_preview is absolute project frame. Use e.g. preview frame = layer start frame + 12 for a local frame 12 key.
3. For genuine quick transforms, start with subtle Motion Blur (or True Motion Blur where supported), compare motion peaks and still holds. A whole-layer blur is not optical flow or true 3D depth of field. Box Blur is best as a short transition/focus pull returning smoothly to zero. Keep the focus subject sharp except when intentionally shifting focus. Apply separate visual reasons per shot.
4. Verify actual native `project_preview` with compare_layer_id, inspect effect_check.changed_pixels, first motion/effect peak and settled frame. A hold can correctly report zero motion trails. A missing effect is not automatically an error on a static layer. Use editor_get.editing_review / timeline_review as structural aids, not substitutes for viewing rendered frames.
5. On native 3D scenes use the documented supported scene look/finish controls for geometric shadow, light, camera and depth; a screen-space filter cannot create a physical 3D shadow or reflection. Verify actual adapter/capabilities and scene preview before using expensive finish controls.
6. Review phone readability, edges, transparent areas, both sides of cuts, motion direction, export frame timing and layer stack. Disable unneeded effects or adjust a saved instance, not random re-additions. Do not delete user effects unless authorized.

```jsonl
{"name":"effect_list","arguments":{"layer_id":"$MOVING_LAYER","query":"Motion Blur","preview_supported":true,"limit":10}}
{"name":"effect_get","arguments":{"layer_id":"$MOVING_LAYER","effect_type":"motionblur"}}
{"name":"effect_get","arguments":{"layer_id":"$FOCUS_LAYER","effect_type":"boxblur"}}
{"name":"layer_effect_add","arguments":{"layer_id":"$FOCUS_LAYER","effect_type":"boxblur","parameters":{"strength":0.15}}}
{"name":"layer_effect_update","arguments":{"layer_id":"$FOCUS_LAYER","effect_id":"$FX","keyframes":{"strength":[{"frame":0,"value":0.24,"interpolation":"linear"},{"frame":12,"value":0}]}}}
{"name":"project_preview","arguments":{"frame":12,"max_size":480,"compare_layer_id":"$FOCUS_LAYER"}}
```

## Effects quick index
These are actual bundled descriptor IDs in the checked source; compatibility and parameter support still need live verification. Search live for additional effects, and use only those relevant to the user's story.

| Effect | Use |
|---|---|
| Motion Blur (`motionblur`) | Transform-driven trails from moving, rotating, scaling layers. |
| True Motion Blur (`shutterblur`) | Sample animated layer transforms across a shutter interval. |
| Box Blur (`boxblur`) | Soft rectangular-neighborhood blur for focus pull or background. |
| Gaussian Blur (`gaussianblur`) | Smooth soft blur for mild defocus or shadow shaping. |
| Directional Blur (`directionalblur`) | Direction-aligned streaks for fast directional actions. |
| Zoom Blur (`radialblur`) | Center-radiating trails for an intentional zoom or impact. |
| Brightness / Contrast (`brightnesscontrast`) | Balance exposure and contrast for legibility. |
| Exposure / Gamma (`exposure`) | Stops, midtone and black-level correction. |
| Saturation / Vibrance (`saturationvibrance`) | Adjust color intensity without clipping the palette unnecessarily. |
| Hue Shift (`hueshift`) | Change hue while retaining relative brightness. |
| Glow (`glow`) | A controlled colored halo around silhouettes; reserve for a light source/accent. |
| Vignette (`vignette`) | Subtle edge darkening to direct the viewer's attention. |
| Sharpen (`sharpen`) | Fine detail enhancement; avoid crunchy halos. |
| Turbulent Displace (`turbulentdisplace`) | Fractal warping for heat/water or stylized natural edges. |
| Wave Warp (`wavewarp`) | Controlled waves for fabric, water or elastic motion. |
| Pixelate (`pixelate`) | Deliberate pixel-grid style, not general quality improvement. |
| Noise (`noise`) | Fine animated grain; sparingly for texture. |
| Flip Layer (`flip`) | Card-like 3D rotation of a flat image layer; not a true mesh. |
| Auto-Shake (`autoshake`) | Controlled random shake for a motivated impact. |
| Beat Blur (`beatblur`) | Short timed zoom blur on an actual audio beat. |
| Beat Flash (`beatflash`) | Beat-timed color flash; avoid rapid excessive flashing. |
| Beat Glow (`beatglow`) | Beat accent halo around highlights. |
| Beat RGB Split (`beatrgbsplit`) | Brief beat-timed red/blue displacement; avoid overuse. |
| Scatter Field (`scatterfield`) | Repeated layer instances in a simulated field, for appropriate abstract accents. |
| Pyramid (`pyramid`) | Map layer onto faces of a square pyramid; stylized graphic use. |

Always keep the story focal point clearer than the background; preserve natural skin color; use color and motion consistently. Never make effects mandatory for static or unrelated layers, and never add music merely to trigger beat effects.
