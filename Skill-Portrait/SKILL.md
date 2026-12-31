---
name: "exocore-portrait"
description: "Natural head, eyes, mouth, hair and upper-body animation from one editable still."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.portrait"
---

# Portrait Character Motion — illustrated or anime-style

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Read the built-in portrait skill. Use the user's authorized character artwork, not a fixed copyrighted character or template image. A native single-image mesh is suited to a waist-up performer, talking portrait or gentle body sway. It is not a fully articulated body rig or automatic audio-driven lipsync. Make backgrounds independent so they do not bend with the character.

## Prepare and animate
1. Select a top-level embedded still PNG, JPEG or WebP. Preview the neutral pose. If the background must remain static, isolate the subject first with Image Studio or supply a tight source-space motion-region polygon.
2. Call `portrait_create` on the original image layer (validate first if useful). The original image remains hidden and the returned layer ID identifies the new editable portrait. Read `portrait_get`; inspect landmarks and `face_size`. Calibrate the six source-normalized points in order: head, left eye, right eye, mouth, hair, body. Coordinates range 0–1 with origin at the upper-left; do not use example coordinates blindly.
3. Enable refined-expression artwork only if suitable patches exist. In `portrait_settings`, turn idle blink/breathing and hair follow-through on or off independently; set hair_strength 0–1. A 3–48 point motion_region polygon restricts deformation. Background details should stay pinned.
4. For key poses use `portrait_pose_set`: head, gaze, mouth, hair and body are pairs in −1…1; tilt and wink are signed scalars; blink is 0…1. Omitted pose channels become neutral, so inspect the whole pose and supply the channels that must stay active. Absolute project frame must be inside the layer's visible interval. Set closed mouth `[0,-0.75]` and open `[0,1]` only when visually appropriate.
5. For restrained automatic keys use `portrait_motion` with `yes`, `no`, `talk`, `look-around`, `laugh`, `sway`, `body-sway`, `shake` or `dance`. Observe existing key ranges; conflicts must be resolved deliberately, not by deleting user animation. For a speaking shot, manually align mouth keys to authorized speech timing and inspect real closed/open shapes; `talk` is visual movement, not automatic lip sync.
6. Give a character purpose: anticipate with eyes/head, body follows, hands/props if separately articulated, hair settles with delay. Keep a neutral hold and vary duration by action. For full walking/arm waves use separate native cutout art and `rig2d_create` / `rig2d_pose_sequence`, or an approved .exojoint rig, not texture distortion.

Independent schema examples:
```jsonl
{"name":"portrait_create","arguments":{"project_id":"$PROJECT","layer_id":"$STILL","validate_only":true}}
{"name":"portrait_get","arguments":{"project_id":"$PROJECT","layer_id":"$RIG","frame":12}}
{"name":"portrait_settings","arguments":{"project_id":"$PROJECT","layer_id":"$RIG","idle":true,"hair_follow":true,"hair_strength":0.4,"validate_only":true}}
{"name":"portrait_pose_set","arguments":{"project_id":"$PROJECT","layer_id":"$RIG","frame":12,"pose":{"head":[0.1,0],"gaze":[0.15,0],"body":[0,0],"mouth":[0,-0.75],"blink":0},"validate_only":true}}
{"name":"portrait_motion","arguments":{"project_id":"$PROJECT","layer_id":"$RIG","preset":"body-sway","start_frame":30,"end_frame":54,"validate_only":true}}
```

Preview neutral, blink, mouth extremes, body midpoint and return-to-rest with `project_preview`. Check facial geometry, hair edges and that background does not warp. Motion blur should support a genuine fast action; never apply it to static eyes or dialogue mouth indiscriminately. A still image cannot reveal hidden anatomy. Hand-separate more art if a natural pose is not possible.
