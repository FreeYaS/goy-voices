# Working on goy-voices

Read [docs/VOICE_WORKFLOW.md](docs/VOICE_WORKFLOW.md) before adding or rebuilding
voices. It records the tested Pryanikov training and the repository's deployment
format. Existing per-voice metadata in `src/` is the source of truth for hashes.

## Scope and compatibility

- Use a task branch. Keep an existing user's branch when continuing that task.
- Prepare an existing ONNX on CPU; do not rent a GPU or retrain it just to import it.
- Start training only when the user's task calls for training, and honor the
  stated time/cost limit. Do not silently extend a paid run.
- Keep unrelated voice files and catalog entries unchanged.
- Runtime files are `<id>/<name>.encoder.onnx`, `.decoder.onnx`, and `.onnx.json`.
  The catalog's `model` is `<name>.onnx` even though the unsplit file is absent.
- Quantize encoder `Conv` weights only: ORT dynamic `QUInt8`, `per_channel=False`.
  Keep the decoder fp32 and the original inference config unchanged.
- Match `catalog.espeak` to the phonemizer/data used in training. Choosing a
  different dictionary is not an optimization and needs separate validation.
- Preserve source attribution and the agreed asset license. The runtime engine's
  GPL license does not itself specify the license of voice weights.
- Never commit credentials, private endpoints, dataset archives, checkpoints,
  virtual environments, caches, or training logs. Use neutral public provenance
  and pinned source references; do not invent facts or license claims.

## Verification and publication

- For model changes: verify the source hash, ONNX loading, split FP32 equivalence,
  finite/non-silent INT8 audio, streaming decoder chunks, and Russian test phrases.
  A technical test does not establish perceptual identity; retain A/B samples.
- Verify every catalog file's size and SHA-256 and keep IDs unique. Inference JSON
  must match the model and the installed eSpeak bundle.
- For documentation-only changes, check local links and the syntax of added
  scripts. Do not launch training or change model artifacts.
- `src/prepare-pryanikov.py` is pinned to one specific trained artifact. Do not
  reuse its hashes or training statistics for a different voice; make a separate
  recipe and metadata for that voice.
- Push the requested branch and verify the published raw files by commit.
  Updating goy-core's embedded catalog or changing an installed voice is a
  separate integration step; perform it when it is included in the user's task.
