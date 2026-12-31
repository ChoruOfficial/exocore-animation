---
name: "exocore-vector"
description: "Draw editable silhouettes, custom contours, gradients and shape morphs."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.vector"
---

# Native Vector Art and Shape Morphs

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Use native `layer_add` kind shape with editable vector.contours for closed outlines rather than importing a single flattened scene. Draw each logically independent shape or articulating part separately; group related layers after composition. Points are normalized 0–1 within each layer box, not absolute screen or project pixels. Choose deliberate silhouettes and spacing, use a concise palette, original artwork, hierarchy and negative space.

Sketch a few rough control points, then smooth appropriate contours with smooth:true. Use separate points/contours for meaningful details; don't invent unsupported SVG imports or advanced path commands. Native layer_update supplies RGBA, fill_mode, gradient_type, gradient_stops, stroke and shadow. Preview shapes at small screen size. For a morph, preserve the start vertex, contour ordering, winding, and point counts over every key; topology changes hold earlier geometry instead of smoothly interpolating it. Keep a stable silhouette and composition-transform keys independent from local shape contours. Use `layer_get` to retain existing keys when editing complete vector arrays. Native vector keys use seconds as documented by the running renderer.

```jsonl
{"name":"layer_add","arguments":{"kind":"shape","name":"Original kite","color":[80,208,188,255],"vector":{"contours":[{"points":[[0.5,0],[0.78,0.33],[0.5,1],[0.22,0.33]]}],"keys":[{"time_sec":0,"contours":[{"points":[[0.5,0],[0.78,0.33],[0.5,1],[0.22,0.33]],"smooth":false}]},{"time_sec":1,"contours":[{"points":[[0.5,0],[1,0.33],[0.5,1],[0,0.33]],"smooth":false}]}]}}}
{"name":"layer_update","arguments":{"layer_id":"$SHAPE","properties":{"fill_mode":"gradient","gradient_type":"linear","gradient_angle":90,"gradient_stops":[{"position":0,"color":[35,120,110,255]},{"position":100,"color":[104,220,190,255]}]}}}
{"name":"editor_view","arguments":{"layer_id":"$SHAPE","tab":"edit_shape"}}
{"name":"project_preview","arguments":{"frame":15,"max_size":480}}
```

The sample assumes a 30 FPS project with room for one second. Review initial/intermediate/final contours. A motion blur may improve a fast transform but does not improve an immobile vector; keep small icons, text and exact line work crisp. For open-line pen marks use the freehand drawing skill instead. Preserve individual editable layers, not a rendered overlay.
