# Sonic Packs — 2D sprite editing workflow

This is an original Exocore Organization editor workflow guide, not a game-asset download or an official game product. Use your own authorized sprite sheets, worlds and sounds or a complete local resource kit you are permitted to use. No original game images, game audio, ROM, executable or user reference media are included in this public guide.

## Start or continue

Read `project_list` and inspect the selected existing project and all relevant layers before resuming. Do not create another project for a Continue request. From Home, install a user-selected private folder/ZIP on a compatible editor build if they already have authorized assets; use the existing private offline template registry rather than fetching unapproved art. The installed private Sonic kit, if supplied separately, uses `Local/org.exocore.sonic-packs`. A new project may use its starter or start blank in 2D. This guide is Skills Only and does not create a project.

## Directly choose poses

1. Add a user-provided still atlas through Media or the installed 2D pack's Characters folder.
2. Select it → Image Studio → Sprite Animator. On a phone, the full-screen native Sprite Picker starts on Poses, with Sheet and Options tabs and pinned selection/actions. Adjust Auto Detect in Options; desktop retains its atlas inspector.
3. The detector attempts an exact transparent grid when cell boundaries verify; otherwise it proposes connected pixel-group bounding boxes. An opaque sheet may require a background RGB key, tolerance, gap and minimum-size adjustments. Decorated layouts with captions, gradients or touching sprites may need merge/split or manual cropping. Do not claim every irregular sheet is correctly segmented.
4. Tap any outlined rectangle or candidate thumbnail; Add Pose inserts a real lossless PNG layer from the selected source pixels. Keep selecting stays open after Add Pose by default, preserving the atlas and selected candidate history; choose Open pose when ready to edit the newest layer. Multi-select in order then Create GIF to animate; adjust Speed (1× = 12 FPS, 2× = 24 FPS; exact FPS in Advanced), nearest-neighbor integer scaling and ordinary layer speed. Detection never creates hundreds of layers automatically.
5. Existing source sheet remains available even when hidden. Use exact same common grid cell size to preserve character anchors. Reuse the original reference image and do not synthesize unrelated characters.

MCP: `sprite_sheet_detect` with exact project_id/layer_id (auto_grid true by default), optional grid [columns,rows], color_key, tolerance, join_gap, min_pixels and min_side. Inspect the result's actual candidate rectangles. `sprite_pose_add` inserts a selected rect [x,y,w,h], with optional scale and validate_only. `sprite_animation_create` compiles ordered selected rectangles as a true looping GIF; validate first when uncertain. `sprite_sheet_inspect` supplies source dimensions. Always verify actual preview frames.

## Build the world

Use independent native 2D layers. Add sky, background hills, clouds and ground, using authorized source artwork. Set a tileable source layer to Stretch and size its displayed rectangle to cover the frame while preserving the intended tile proportions. Open World Scroll: choose Left/Right, speed in tiles/sec, repeat count and phase; use pixel-step to maintain crisp pixel art. Slower far scenery and faster near ground create parallax. Keep a run animation's character anchored except intentional jump/brake/attack. Make a scratch world by assembling separate ground tiles, plants and props; do not treat a static screenshot as a fully editable world. Verify the tile seam at the wrap boundary. Do not apply an infinite scroll to a non-tileable map without preparing its edges.

MCP: `world_scroll_set`/ `world_scroll_get` with exact project and layer IDs. Rate is signed; positive scrolls left, negative scrolls right. `media_action` stretch changes display fitting; World Scroll does not alter original source pixels. Check source and viewport geometry before applying.

## Battle and audio

Use source GIF action cycles for authentic movement. For manually authored character posing, stage the selected verified .exojoint using `template_asset_download(stage_rig:true)`; `exojoint_validate` and `exojoint_compile` insert an actual editable rigid joint hierarchy. Do not claim a flattened sprite is automatically rigged. Import rights-cleared audio into the main timeline with `audio_track_add`; use original or authorized user-supplied audio only.

## QA

Read source dimensions and tool capability schemas. Test normal-speed preview, alternate poses, exact wrap, selection bounds, and source preservation. Save/reopen and compare frames; export and inspect actual media. Use self-contained private local storage when distributing licensed project-specific assets. Do not copy proprietary game resources or artist audio into public catalogs without authorization.
