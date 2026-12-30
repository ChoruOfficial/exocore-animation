# Bago ang Bakasyon — editable Choru Art scene

This is the exact scene source used to create the silent 13.5-second video delivered on December 25, 2026. Choru Art Engine v0.13.0, original engine artwork and rigs, 1280 × 720 pixels at 24 fps (324 frames). This portable subset is not an Alight Motion project or a full copy of the original engine.

## Run (Linux)

Requires Node.js 22 or newer, npm, FFmpeg with libx264 and drawtext, and the DejaVu Sans font (on Debian/Ubuntu, install fonts-dejavu-core). Ensure the font exists at /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf or change the font path in the scene script.

```sh
npm ci
sha256sum -c SHA256SUMS
node scripts/christmas-short.cjs previews preview  # visual shot samples, without subtitles
node scripts/christmas-short.cjs Bago-Ang-Bakasyon.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames -show_entries format=duration Bago-Ang-Bakasyon.mp4
```

The export is intentionally silent. No protected soundtrack, reference screenshots, or external footage is included.

## Make your own edit

Open scripts/christmas-short.cjs. The shots array holds the five cuts, dialogue, speaker, and mouth-opening beat times (seconds). Change the caption text in one shot to change a subtitle. Keep subtitle punctuation FFmpeg-safe (if adding apostrophes, colons or backslashes, update drawtext escaping). Keep the duration consistent with FRAMES and the final fade timing if extending the scene. In render(), adjust the nod pulse or poseTime range to modify a gesture; the profile walk and body rig scripts compute supported foot poses. Run preview, then render again. Read the rendered MP4, not just the preview images, to verify text timing.

- 0.00–3.50s: Ren walking, profile rig
- 3.50–5.75s: Mika's greeting
- 5.75–8.00s: Ren reply
- 8.00–10.75s: two-character dialogue
- 10.75–13.50s: articulated wave

## Source assets

- assets/walk/profile-master.png — profile character artwork
- assets/walk/walkway.png — walking background
- assets/walk/gait.json and profile-rig.json — walk timing, contacts, rig
- assets/reference-study/expressions.png — close-up character artwork
- assets/reference-study/campus.png — wide and close-up background
- assets/reference-study/shots.json — existing engine reference scene plan (not the Christmas scene's shot timing)
- assets/body/design-master.png — body rig artwork
- assets/body/footwork.json — support and footwork plan

The exact render entry point, all imported engine modules and the dependency lockfile are included. SHA256SUMS inventories the original source copies. It is normal for that check to flag a script after you intentionally edit it. Original engine ownership remains with Choru.
