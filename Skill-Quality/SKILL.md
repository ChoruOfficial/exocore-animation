---
name: "exocore-quality"
description: "Inspect timing, effect visibility, mobile composition, audio, and portable editable exports."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.quality"
---

# Editing Quality, Save and Export

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Read projects, timeline, cuts, preview and export. The user expects an actual edit in ExoMotion, not a claimed effect list. Confirm the exact intended project. Inspect timeline intervals, existing layer transforms, effects and actual frames before altering. Work from the user's media and use source-preserving edits; never delete or replace all layers without instruction.

## Review every shot
- Duration = requested seconds × FPS; project end is exclusive. Verify actual duration_frames before preview/export. End frame for visible content is duration_frames−1. Content at cuts should not bleed into the next shot.
- Compare actual project_preview at first, middle, final, hardest poses, transitions, and both sides of edits. Use project_contact_sheet only where available (bounded 1–12 frames); inspect individual large frames if necessary. Read edit/timeline review to identify potential structural issues; don't blindly act on every suggestion.
- Check native layers remain editable, camera shows correct person, limbs actually move, backgrounds retain depth, static lettering stays crisp, masks preserve foreground, color and lighting retain detail. Inspect unknown inputs rather than only fixed sample media. Review effect visibility with compare_layer_id; don't add meaningless blur or overprocess.
- Verify audio only when requested: correct approved line, original source or generated approved voice, timed entry, no duplicates, no loud clipping. No voice/music/SFX for a silent request. Do not recover protected songs through outside services, generate protected melodies or guess a missing soundtrack.
- For resource-limited mobile previews choose supported low resolution or reduced preview settings; don't change the final project canvas to save preview memory without consent. Use bounded batches, incremental edits and actual IDs.

## Portable editable project
Save carefully using the documented native tools; export ZIP and MP4 as appropriate. Use project_export, poll export_status to complete, read export_download chunks in order, verify actual output dimensions/FPS/length and decode success. Read back archived editable layers/keys as a test without replacing user's existing project. If importing a test archive would switch active project, avoid altering the user's workspace; use a separate test environment or explicit authorization and switch back. Use project settings to match requested dimensions; an MP4 alone does not prove editable native project creation.

Report the actual evidence: tested rendered frames, export status, verified project ID, duration, resolution, FPS, source-preserved status and what still needs review. Never claim all devices tested or perfect output across all user media. Preserve the user's existing work and don't publish/share outside the requested destination.
