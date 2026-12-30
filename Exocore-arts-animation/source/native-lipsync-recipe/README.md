# Choru story — native mouth timing proof

The original 60-second Barangay Journey art and camera staging remain intact. This proof is built through ExoMotion native 3D MCP, not flattened into a pre-rendered clip. It adds A/O/E mouth planes parented to original character media and Hold keyframes; the 8-plane native limit means profile walk shots use one speaking mouth plane. Closed is the original neutral or locally repaired mouth; characters retain their original faces. Caption layers are plain text, no backing shape, no shadow.

## Voice generation and timing
This is an experimental synthetic Filipino voice proof, not human-recorded narration. Each written word is independently synthesized and trimmed by measured waveform energy. The WAV assembly preserves actual sample boundary timestamps in `audio/word-cues.json` (69 words), and 244 intra-word mouth cue transitions use the TTS decoder's encoder cross-attention, not a phoneme forced aligner. Some pronunciation/cadence may be unnatural or inaccurate, and intra-word mouth poses are estimates. Names and Filipino speech quality require a native listener's approval. Lia/Mika are synthetic mixtures of public feminine xvectors; Ren is a masculine xvector mix; no individual identity is represented or guaranteed. Offline CPU generation used the cached quantized decoder. No neural model or speaker embeddings are included in the distributable native ZIP.

Models used locally:
- Filipino SpeechT5 ONNX: https://huggingface.co/sapinsapin/speecht5_tts-fsc-ONNX (model card declares MIT), base https://huggingface.co/sapinsapin/speecht5_tts-fsc .
- CMU public xvectors: https://huggingface.co/datasets/Matthijs/cmu-arctic-xvectors (dataset metadata declares MIT). Mixed multiple public embeddings, no private voice samples.
- Inspiration: https://github.com/artemnovitckii/claude-animation-skills (actual word-alignment workflow). No Kokoro/Parakeet Tagalog support claim; adapted the real-audio timing principle instead.
- Original foley: user-owned prior story; no external music.

Generated speech proof needs a listening review before public release. If not approved, remove the separate dialogue audio layer and keep editable captions/visemes, or record user-provided narration and regenerate cues.

## Build
The packaged native project is ready to import; no Python, model download or other runtime dependency is needed for editing. The optional `build.py` uses the included source images, mouth overlays, exact spoken-word cue JSON, generated audio and native tool calls. Run with Python and set EXOMOTION_BINARY to your installed native ExoMotion executable (or make exomotion discoverable on PATH). It creates an isolated editable project, native ZIP and MP4 using ExoMotion. The original voice model and speaker embeddings are intentionally not included. The generated speech is a replaceable demo, not a production-quality voice service.
