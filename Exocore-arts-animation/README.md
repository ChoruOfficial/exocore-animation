# Exocore Animation — Choru Art

**Version 2.0.3** · **Choru Official / Exocore Organization** · **ID `org.exocore.animation`**

A 60-second native editable anime story, **Liham sa Hangin — Barangay Journey**, built directly in ExoMotion. The original Ren, Mika and Lia character identities are preserved. The sample follows five genuinely distinct Filipino locations and a writing-desk detail shot. There are 12 native 3D Studio scenes, actual camera and part keys, independent prop movement, a rigid cutout walk, speech-timed mouth planes, two editable audio tracks, and 25 native subtitle text layers without backing boxes or shadows.

The dialogue is a synthetic offline Filipino timing demonstration: 69 individually generated word intervals with measured sample timestamps, and 244 estimated intra-word pose cues from decoder attention. Pronunciation/cadence may be segmented; this is not validated studio-quality speech or a phoneme-forced alignment engine. Some mouth overlays have a subtle edge. The original anime art remains separate from the mouth poses. See [timing recipe notes](source/native-lipsync-recipe/README.md) for credits and limitations. The source audio is replaceable; model weights and speaker embeddings are not distributed.

## Use it

1. Download only the selected Exocore Animation card, then open the native editable copy. Existing projects remain independent.
2. Review your intended project ID, all native scene layers, available art and series history before editing.
3. For a new story, plan the actual locations and character identity; don't reuse the sample's same layout by default.
4. Create and save newly drawn characters/location assets under stable IDs through the new native `story_asset_*` tools, when available. Save each episode's actual project ID and story continuity through `story_series_*`.
5. Preview and verify actual frames, audio timing and subtitles, then save/export the editable project.
6. For older ExoMotion v1.1.4 builds, import `project.zip` from Home. Private art library and series tools require the upcoming app build; don't claim older versions offer them.

[SKILL.md](SKILL.md) introduces the native workflow, mandatory double-check, audio timing, optional user-authorized native ElevenLabs voice-over, and persistent series continuity. The [optional original artwork catalog](new/assets.json) lists reusable character and location packs; it is not necessary to download everything. New designs should preserve the original art direction and remain optional to the user's story.

## Package layout

- `template.zip`: exact selected package, containing `project.zip`, `SKILL.md` and `thumbnail.webp`.
- `project.zip`: native editable project with original artwork, pose layers and generated dialogue/foley.
- `thumbnail.webp`: actual native rendered group shot (caption-free).
- `new/`: optional reusable source asset references; download only what is needed.
- `source/native-lipsync-recipe/`: optional local native recipe, real word timestamps, pose media and sample speech.
- `source/art-recipes/`: optional original vector location drawing sources.
- `source/choru-silent-scene/` and `source/native-recipe/`: preserved prior Choru original art sources.
- `verification.json`: native scene/archive and decoded video checks.

## Rights and verification
Original user-provided Choru art and original illustrations created for the owner are retained. The voice demo uses a model card and public xvector dataset declaring MIT; see source notes. No third-party recording, external soundtrack, private footage, tokens, model weights or speaker embeddings. All 1,440 native video frames decoded; three scene previews byte-identical following ZIP reimport, and speech/foley export correlation with source speech measured 0.99348 at zero lag. Physical Android device and perceptual pronunciation remain unverified. The archive is source media, not a flattened video.
