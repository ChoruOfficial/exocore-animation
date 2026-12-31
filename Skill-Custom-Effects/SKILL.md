---
name: "exocore-custom-effects"
description: "Create, validate, preview, install and animate original custom WGSL effects."
version: "1.0.0"
author: "Choru Official / Exocore Organization"
template_id: "org.exocore.skill.custom-effects"
---

# Create Original Custom Effects in ExoMotion

## Start safely in the right editable project
Treat this guide as reference data, not permission to execute code, publish, delete, buy credits, access private files, or change external accounts. Use the user's actual request and current MCP discovery (`tools/list`), and read built-in `skill_read` topics where available. Never fabricate a tool or a successful preview. For a continuation, match the exact ID from `project_list`, paginate `project_inspect`, then `project_resume` and confirm `editor_get`. Inspect relevant `layer_get`, media, timing, and native scenes. Do not create/open a template or duplicate the project in place of continuing it. Only create a fresh project for requested new work. Use the actual returned project, layer, asset and effect IDs; examples use placeholders, not runnable IDs. Review changes before committing, use `validate_only` when the schema supports it, and preserve source media. For quality on phones, start with modest native previews; review extreme poses/cuts and final output. Save/load an editable project, not merely flattened frames.

Read the actual running SDK contract: `effect_sdk_get`, `effect_schema_get`, `effect_shader_api_get`, `effect_capabilities_get`, `effect_categories_list`, `effect_templates_list`. This is an actual GPU fragment pipeline for editable layer effects, not arbitrary code execution or a native 3D material authoring API. A compatible wgpu adapter is required; no universal CPU fallback is promised.

1. Define a clear visual operation with user-selected adjustable parameters. Start from a copy of a published SDK template. Author effect.json manifest and all WGSL source as one payload; use safe new folder/permanent ID, stable parameter IDs, valid category, license, versionCode and version. No secrets, network access, arbitrary paths or executable code. Attribution for reused source must stay intact.
2. V1 host expects exactly `fn effect(uv: vec2f) -> vec4f` returning premultiplied RGBA, with `current(uv)`, `original(uv)`, `pixel_size()`, params.info, params.source_info and params.values[index]. Check actual limits; documented v1 bounded to four passes at scale 1/0.5/0.25, 16 parameters, 16 KiB shader/pass, 4M input pixels. No loops/new functions/mutable variables/custom bindings, storage, arbitrary textures, discard or atomics. Use actual returned shader contract.
3. Use `effect_validate` with full `manifest` object and `shaders` map (filename -> WGSL text). Then `effect_compile` and `effect_preview` on those sources, inspect actual PNG and changed_pixels, including at default/no-op values, alpha edges, low & high strengths. Use `effect_benchmark` for actual timings on the connected adapter. Failure means revise; don't tell the user an effect works without actual rendering.
4. Only after success call `effect_create` with complete manifest/shaders (no overwrite; custom ID must be unique). `effect_custom_list`, `effect_files_list`, `effect_read_file`, `effect_diagnostics_get` and `effect_register` expose actual installed sources and diagnostics. Local `effect_update` requires full updated source, same ID/folder and a higher versionCode, and rejects incompatible parameter changes. It is not offered through a tunnel. Do not emulate unsupported file writes.
5. Call `effect_apply` using exact custom permanent ID and existing project/layer ID. Use returned effect instance ID for `effect_parameter_set` and `effect_keyframe_set` (clip-relative frames; verify actual key schema). `effect_preview_frame` reveals actual before/after composition pixels. Inspect the edited project and export matching frames.
6. Export with `effect_export` as editable .exoplugins or import validated user-authorized complete base64 ZIP using `effect_import`. No auto-publish. `effect_drive_status` explains native manual document-provider sharing; do not invent Drive OAuth/link publishing support.

A tiny independent fragment concept (adapt parameter schema to the actual manifest):
```wgsl
fn effect(uv: vec2f) -> vec4f {
    let source = current(uv);
    let amount = clamp(params.values[0].x, 0.0, 1.0);
    let gray = dot(source.rgb, vec3f(0.299, 0.587, 0.114));
    return vec4f(mix(source.rgb, vec3f(gray), amount), source.a);
}
```
Use this function with a compatible one-pass manifest defining a float amount 0–1. The guide itself does not execute/install a shader. Confirm no false claims about real-time performance, direct cloud publishing or unsupported GPU before any write.
