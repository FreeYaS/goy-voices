# goy-voices

Russian [Piper](https://github.com/OHF-Voice/piper1-gpl) voices prepared for
[goy-core](https://github.com/FreeYaS/goy-core) on the Yandex Station Midi
(aarch64, 1 GB RAM). The speaker downloads them from this repository by a
pinned commit and checks every file's size and SHA-256 from `catalog.json`.

Voices are `medium` models prepared for streaming by
[`tools/build-voices.py`](https://github.com/FreeYaS/goy-core/blob/main/tools/build-voices.py):

1. split into `encoder.onnx` and `decoder.onnx` for streaming synthesis
   (`split_voice_for_streaming.py` of piper1-gpl): sound starts after the
   first chunk, not after the whole sentence;
2. the encoder's Conv weights quantized to 8 bits (ONNX Runtime dynamic
   quantization); the decoder (vocoder) stays fp32. RSS −36 MB, same speed;
   for Terra5871 no audible difference in a blind A/B test.

`.onnx.json` files are the originals.

| id | Name | Original | eSpeak data |
|---|---|---|---|
| `terra5871` | Terra5871 | [ru_RU-terra5871-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-terra5871-medium.onnx) | ru-mitrokun |
| `terra5862` | Terra5862 | [ru_RU-terra5862-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-terra5862-medium.onnx) | ru-mitrokun |
| `terra5839` | Terra — epoch5839 | [ru_RU-terra-medium_epoch5839.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-terra-medium_epoch5839.onnx) | ru-mitrokun |
| `terra5319` | Terra — epoch5319 | [ru_RU-terra-medium_epoch5319.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-terra-medium_epoch5319.onnx) | ru-mitrokun |
| `april420` | April420 | [ru_RU-april420-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-april420-medium.onnx) | ru-mitrokun |
| `april682` | April682 | [ru_RU-april682-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-april682-medium.onnx) | ru-mitrokun |
| `dict` | Dict | [ru_RU-dict-medium_epoch3874.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-dict-medium_epoch3874.onnx) | ru-mitrokun |
| `igm3500` | Igm3500 | [ru_RU-igm3500-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-igm3500-medium.onnx) | ru-mitrokun |
| `mari` | Mari — epoch5699 | [ru_RU-mari-medium_epoch5699.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-mari-medium_epoch5699.onnx) | ru-mitrokun |
| `sova200` | Sova200 | [ru_RU-sova200-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-sova200-medium.onnx) | ru-mitrokun |
| `sushkov_v4` | Sushkov V4 | [ru_RU-sushkov_v4-medium.onnx](https://huggingface.co/rraaww/ru_piper/blob/ba4a8c784ff536f71e4dd48bd6815092fb02cd65/ru_RU-sushkov_v4-medium.onnx) | ru-mitrokun |
| `pryanikov` | Пряников | [FreeYaS fine-tune](src/pryanikov.json) | ru |
| `luka` | Luka | [ru_RU-luka-medium.onnx](https://huggingface.co/superkeka/piper-tts-luka/blob/a1a78dd5e1f32fb859e338509cc76012ff42c624/ru/ru_RU/luka/medium/ru_RU-luka-medium.onnx) | ru + own `ru_dict` |

eSpeak data: `ru-mitrokun` is [mitrokun/espeak-ng-data](https://github.com/mitrokun/espeak-ng-data)
the rraaww voices were trained with; `ru` is the stock espeak-ng `ru`.
`luka/ru_dict` replaces the stock Russian dictionary for Luka: stock phonemes
(the ones Luka was trained with) and the stress of mitrokun's data for 3733
words the stock espeak-ng only guesses (e.g. «го́лоса», «утра́», «до́ктора»).
Built by `tools/espeak-stress.py` of goy-core; the word list is `src/luka-ru_extra.txt`.

## Training and adding voices

See [the training and preparation guide](docs/VOICE_WORKFLOW.md) for the
recorded training recipe, GPU budget, export, streaming/INT8 preparation,
validation, and catalog publication. Agents should read [AGENTS.md](AGENTS.md).

## Pryanikov

`pryanikov` is the FreeYaS Piper fine-tune trained on 164 synthetic clips
(16.16 minutes), completed on 2026-12-05. It uses stock Russian eSpeak data
(`ru`), matching its training phonemes. The original config is unchanged;
using `ru-mitrokun` would change the phonemes and is not part of this import.

The same preparation is applied: streaming split, dynamic QUInt8 quantization
of encoder Conv weights, and an unchanged fp32 decoder. No retraining was
needed. See [provenance and hashes](src/pryanikov.json) and
[`src/prepare-pryanikov.py`](src/prepare-pryanikov.py) to reproduce the files
from the original trained ONNX and config. The unsplit model, checkpoint, and
training dataset are not included.

After regenerating the upstream catalog with `build-voices.py`, run:

```sh
python src/prepare-pryanikov.py --source original.onnx --config original.onnx.json --update-catalog
```

This preserves the other voices and restores the custom catalog entry. Use
`onnx==1.17.0` and `onnxruntime==1.22.0` in the preparation environment.

The INT8 voice was checked on three Russian phrases, including overlapping
streaming decoder chunks; the unquantized split matched the original model
exactly in deterministic inference. This is a technical validation, not a
blind listening comparison.

## License

The rraaww and Luka voices are derivatives of [rraaww/ru_piper](https://huggingface.co/rraaww/ru_piper)
(revision `ba4a8c784ff536f71e4dd48bd6815092fb02cd65`) and
[superkeka/piper-tts-luka](https://huggingface.co/superkeka/piper-tts-luka)
(revision `a1a78dd5e1f32fb859e338509cc76012ff42c624`), both Apache License 2.0;
see `LICENSE`. `pryanikov` is also distributed under Apache-2.0, with its
MIT-licensed Irina base checkpoint attributed in [its provenance](src/pryanikov.json).
Changes: split into encoder/decoder and 8-bit quantization of
the encoder weights, as described above.
