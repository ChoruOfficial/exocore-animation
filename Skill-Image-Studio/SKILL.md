---
name: "exocore-image-studio"
description: "Isolate characters, erase subjects, rebuild backgrounds, refine masks and enhance stills."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.image-studio"
---

# Cutout, Character Removal and Image Restoration

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Read built-in image_studio. Use actual authorized embedded still PNG/JPEG/WebP. It creates a new editable image while retaining original hidden; never destroy the only source artwork.

## Choose the operation based on requested result
- **Keep character, remove background:** `image_remove_background`; local CPU graph cut or optional manual guide outline (3–48 normalized points). Works best for a distinct foreground. Inspect edges, hair, fingers and interior holes; a translucent or ambiguous edge may need manual correction.
- **Keep background, remove a character:** `image_remove_character` with fill_mode:"context" for local context inpainting. Missing background is approximated, not exact recovery. Inspect large occlusions, perspective lines, text and floor/wall transitions; if important hidden detail is lost, use an authorized clean plate instead.
- **Make a different backdrop:** choose fill_mode:"rebuild" only when wanted. It creates a new defocused source-palette background, may replace visible architecture and is not recovery of the old one. Compose a user-provided or independently created editable scene when precision is needed.
- **Enhance image:** `image_enhance` offers real edge-aware detail/denoising and 1× or 2× alpha-aware resampling; strength 0–1. It is not neural super-resolution. Avoid over-sharpened halos. The output is lossless WebP, bounded by 12 MP, 8192 px per side and 20 MiB encoding.
- **Fine-mask repair:** after background removal use `image_mask_refine` on the returned cutout layer. Erase/restore modifies actual alpha; restore uses preserved source RGB/alpha. Coordinates normalized to source, brush diameter 1–512 source pixels, hardness 0–1. Do not confuse with the sky brush's fractional diameter. Inspect both result and transparent checkerboard against light and dark backgrounds.

```jsonl
{"name":"image_remove_background","arguments":{"project_id":"$PROJECT","layer_id":"$STILL","validate_only":true}}
{"name":"image_remove_character","arguments":{"project_id":"$PROJECT","layer_id":"$STILL","fill_mode":"context","validate_only":true}}
{"name":"image_remove_character","arguments":{"project_id":"$PROJECT","layer_id":"$STILL","fill_mode":"rebuild","validate_only":true}}
{"name":"image_mask_refine","arguments":{"project_id":"$PROJECT","layer_id":"$CUTOUT","strokes":[{"mode":"restore","diameter":12,"hardness":0.7,"points":[[0.4,0.25],[0.42,0.26]]}],"validate_only":true}}
{"name":"image_enhance","arguments":{"project_id":"$PROJECT","layer_id":"$STILL","scale":2,"strength":0.4,"validate_only":true}}
```
Only commit the intended operation after checking, capture the new layer ID, source-preserved flag, actual dimensions and native project_preview. For human editing select Image Studio, tap Refine Mask, adjust brush/Undo/Apply; lock canvas navigation while painting and pan/zoom only as needed. No promise of perfect auto-segmentation or clean arbitrary video restoration.
