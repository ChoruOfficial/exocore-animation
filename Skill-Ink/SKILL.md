---
name: "exocore-ink"
description: "Draw clean pen strokes and editable hand-drawn lettering with native paths."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.ink"
---

# Handwritten and Freehand Artwork

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Read built-in drawing/vector/text skills. For individual ink marks, use `layer_add` kind drawing with strokes. Each pen lift needs a separate stroke. Points are normalized **composition** coordinates, [0,0] at top-left. Stroke size is relative to the shorter canvas axis: 0.012 is roughly 13 px when the shorter axis is 1080 px. Use actual RGBA colors and balanced sizes; native scope is vector-like sampled strokes, not a pressure-driven brush engine or automatic calligraphy model.

For original lettering: plan baseline, x-height, spacing, letter curves and flourishes. Keep a separate stroke for each continuous line and each dot; section expressive lettering into independently animated layers (one stroke or group per reveal). Place points with enough sampling for smooth curves and distinct corner intent. Don't build unreadable handwriting by random jitter. For exact title copy, use real text layers instead of fake hand-drawn shapes. For filled silhouettes use native closed vector contours.

```jsonl
{"name":"layer_add","arguments":{"kind":"drawing","name":"Ink accent","strokes":[{"points":[[0.2,0.68],[0.34,0.41],[0.49,0.62],[0.72,0.4]],"size":0.012,"color":[44,194,158,255]},{"points":[[0.79,0.36]],"size":0.024,"color":[255,178,64,255]}]}}
{"name":"editor_view","arguments":{"layer_id":"$INK","tab":"drawing"}}
{"name":"project_preview","arguments":{"frame":0,"max_size":480}}
```
Inspect one continuous line and separate dot. Read layer_get and preserve every intended original stroke when replacing the complete array with layer_update. For a handwriting reveal, use timed stroke layers or a documented supported reveal/mask effect; do not invent an arbitrary stroke trim API. Keep readability at phone size. Inspect first, intermediate and final render rather than relying on path data alone. Apply animation to purposeful parts; don't blur static written strokes.
