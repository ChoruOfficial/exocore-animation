---
name: exocore-3d-animation
description: Fast native ExoMotion 3D story editing with real live agent cursors, editable characters, camera, subtitles and optional ElevenLabs.
version: "1.1.2"
author: Choru Official / Exocore Organization
template_id: org.exocore.ang-ilaw
---
# Exocore 3D Animation — quick start
Use the user's story, not the sample plot. Work in ExoMotion MCP; keep layers, meshes, action keys, camera, captions and audio editable. Do not render externally as a substitute. Start visible work quickly rather than describing a long plan.

## 1. Connect once, edit immediately
- Prefer the user's persistent `/mcp/ws` connection; `/mcp/` (HTTP) also commits each successful edit immediately. Use the supplied URL/auth only. Cache `tools/list` for that session; read the server-required skill topics once and targeted schemas only when needed. Do not reread the whole catalog, all assets or all guides per shot.
- Continue: `project_list` compact:true and query → exact project ID → `project_resume` → inspect every `project_inspect` page using next_offset, then relevant `scene3d_list`, `scene3d_get`, `media_list` and one `project_preview`. Never create a new project for continuation. Ask only if ambiguous.
- New: use the requested story, duration, format and voice choice; ask only for essentials not given. `template_list` → choose exact returned ID for this template (org.exocore.ang-ilaw) → `template_skill_read` once. Open an editable template copy only if requested (`template_open`); otherwise `project_create` once. Save IDs; pass project_id to every applicable call. Reuse assets already in the project.

## 2. Real cursors (2D + 3D)
Turn on Settings → Show live agent cursors. Cursor visibility is not proof of an edit. v1.1.17 has real activity fallback for stateless requests, but it is **one shared pointer**, not multiple agents.
Each actual worker uses a separate initialized WebSocket or HTTP MCP session. HTTP clients retain their own Mcp-Session-Id header; do not share it. Join the SAME exact project immediately after selecting it:
```json
{"name":"presence_join","arguments":{"name":"3D Character","project_id":"$PROJECT"}}
{"name":"presence_move","arguments":{"project_id":"$PROJECT","x":0.45,"y":0.46,"action":"Rigging character"}}
{"name":"presence_list","arguments":{"project_id":"$PROJECT"}}
```
Keep each returned presence_token private. For stateless clients, supply that worker's own presence_token on presence_move/leave; never reuse another worker's token. Edits through a retained session move its real activity pointer; explicit presence_move is a visual indicator only, not a mouse click. Coordinates 0–1 refer to the visible editor. Update at actual task changes, not a tight frame loop; the editor interpolates its configured curve. Recent activity fades (~90 seconds). Up to five pointers display; use 1–5 actual workers only, never create fake workers or claim a client supports parallelism if it cannot.
Suggested independent roles: Character, World, Camera/lighting, 2D captions, Audio. If several share one 3D scene, serialize scene writes using its latest revision; on conflict read current state and retry only the failed edit. 2D/audio may work while the Studio is open; do not overwrite an open human draft. Each worker uses presence_leave at completion. Kitsu reports real progress/errors; do not mask failures.

## 3. Fast native shot loop
1. Sketch 3–6 meaningful beats (establish, action, reaction, payoff). Reuse location/character IDs, vary framing and actions. For a new project, build the hardest 3–5 second shot first, not a full film before preview.
2. Choose only the needed files from characters/bases, accessories, assembled_examples, worlds and props. Preserve source palettes and named pivots. Reuse downloaded native variants; don't fetch entire repository or all BLEND files. Use model_preflight/model_import for authorized GLB assets or native geometry. For new settings/characters use scene3d_build; e.g. first place:
```json
{"name":"scene3d_build","arguments":{"project_id":"$PROJECT","preset":"house","name":"Story home","start_frame":0,"end_frame":120}}
```
Frames are illustrative; calculate from actual FPS/duration. Capture returned layer_id/revision; omit layer_id only to add a new scene. Supported presets: house, person, courtyard, park, tree, bench, lamp, crate. Append to the specific scene or use scene3d_create/scene3d_edit mesh/extrude for original objects.
3. Commit one meaningful layer/scene at a time. Use bounded ordered scene3d_edit actions (1–128; typically 5–20) for poses, camera_track, transforms, material/look/sky and keys. Read the actual action fields from skill_read scene3d once. Use current revision and live part names. Never accumulate the whole video in one call. Preserve named joints; head/eyes/mouth, arm/leg bends, planted feet, root travel and counter-swing make characters alive. Test gait visually; no unsupported imported weighted animation or full PBR claim.
4. Use real previews at shot start, middle, end; max_size:480 for quick review. Preview contact sheet at shot boundaries, not every frame. Native lighting should match time/location; no fake assets or missing geometry. Cache results/IDs; fix only failed parts. Use layer_add/layer_update for 2D captions/audio preparation. Place clear white caption text with dark outline and active word highlight, no opaque box or shadow. Use meaningful effects only, not indiscriminate blur.
5. Review timeline_review, actual native project_contact_sheet and final project_export (temporary MP4 at width:540 for proof, final requested quality after approval). Save/reopen and verify layers, action keys, duration and audio. Share actual progress, not fabricated completion.

## 4. ElevenLabs — only when requested
Keep silence or existing authorized recordings if requested. Never expose keys. User saves/enables a profile in Settings → ElevenLabs. Do one preflight per approved voice/session:
```json
{"name":"elevenlabs_profiles_list","arguments":{}}
{"name":"elevenlabs_quota_overview","arguments":{}}
{"name":"elevenlabs_quota_get","arguments":{"profile_id":"$PROFILE"}}
{"name":"elevenlabs_models_list","arguments":{"profile_id":"$PROFILE"}}
{"name":"elevenlabs_voices_list","arguments":{"profile_id":"$PROFILE"}}
{"name":"elevenlabs_tts_generate","arguments":{"profile_id":"$PROFILE","project_id":"$PROJECT","frame":0,"text":"Example only.","voice_id":"$VOICE","model_id":"$MODEL","confirmed":false}}
```
Replace placeholders with actual returned IDs, approved dialogue and FPS-derived start frame. Page voice list only if needed. Select real language/model compatibility (Filipino/English). Check included quota/overage disabled and distinct workspace IDs; do not cycle free keys or bypass limits. Use confirmed:true only for actual authorized dialogue; omit only if local Always allow MCP voice requests is enabled. Example false must never generate. Paid backup IDs only with explicit authorization for distinct paid workspaces, before a sole submission; no automatic retry on timeout/error. Max 2,000 characters/request. Use generation's actual asset_id/layer_id/duration; if generated but insertion failed, insert the same MP3 using audio_track_add at the right frame, never regenerate. Use real returned alignment/word timing, approximate mouth transitions and rest poses; otherwise author cues and verify actual sync. Audio remains on the 2D timeline; native 3D video planes are silent. Do not publish voice/project without permission.

Save new reusable characters/worlds and continuity in the user's authorized library. Keep the original reference private. For complex cases consult the optional `docs/detailed-workflow.md` source guide, not at every startup.
