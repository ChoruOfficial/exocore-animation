# Sonic Packs Toolkit — bring your own Sonic sprites
**ID:** org.exocore.sonic-packs-toolkit · Version 1.0.0 · 2D only.

This original practice and utility pack is for Sonic-style sprite animation workflows, not a game assets redistribution. The download includes one unrelated original robot courier sprite sheet with 46 transparent 64×64 poses (8-column grid, cell index in JSON), three ready GIFs, one original layered practice location, one prop, eleven original nonmusical utility SFX, and an editable native starter. No Sonic character sprites, official stages, game soundtrack or original game SFX are included. No SEGA affiliation.

## Human workflow
1. Download the toolkit from Templates, then open its starter. The practice character is original: swap it for your own authorized Sonic sprite sheet or GIF.
2. For independently obtained own game resources, use Home → Templates → Import private pack and select the authorized complete ZIP (or manifest folder on supported desktop). This is a separate local resource installation, not a public download. Confirm the installer reports ready; Add → Packs → your local pack opens its offline media. Do not redistribute game art or audio if you lack permission.
3. Select the sheet in a project, Image Studio → Sprite Animator → choose ordered poses from the full-screen Sprite Picker. On the included practice source sheet auto-grid finds 46 cells, preserving transparent anchors. Add Pose inserts PNG; Create GIF inserts a real transparent animated GIF. Use live preview and Speed (1× = base 12fps); exact fps in advanced options. Choose a looping GIF and extend its ordinary media duration.
4. For a simple running scene keep the runner stationary in the frame while the practice scenery scrolls. Select layer → World Scroll, adjust signed tiles/sec, direction, tile count, phase and pixel snap. Starter uses independent far/mid/track rates 0.08/0.30/0.60. The four original 640×360 location layers tile horizontally. Preserve aspect ratio. Replace them with your own authorized seamless tile art if desired; do not assume a random level screenshot has a clean join.
5. Add audio from audio/original-sfx. These are eleven newly synthesized utility sound effects (boost, jump, impact, footfall, etc.), not source game sounds. No music is included. Use only your authorized media. Inspect output before save/reopen/export.

## Local MCP workflow
For continue, list projects and inspect exact existing project ID and layers first. template_open opens the toolkit starter by the installed verified ID; template_asset_list and template_asset_download stage the desired asset. An authorized private resource ZIP can be uploaded using media_upload then template_import_local; do not invent a public URL for private assets. Use template_asset_download stage_media:true followed by media_layer_add or audio_track_add with the returned ID. For sprites, sprite_sheet_inspect, sprite_sheet_detect, sprite_pose_add and sprite_animation_create support exact rectangles. Use world_scroll_set/get for actual tiled scenery; preserve source layers. Test preview and export.

## Rights and source
The included original art and synthesized sound effects are CC0 as stated in LICENSE.txt. The toolkit uses no external soundtrack or game art. For actual licensed game art, import your own private pack.
