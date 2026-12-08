# Tech With Zen Documentary Factory V1

Manual-first pipeline for 15-second Arabic vertical videos (9:16).

## What this V1 does
1. Generate your visual scene(s) with Agnes Video Generator in the browser.
2. Save the final visual clip as `assets/agnes_scene.mp4`.
3. Generate Arabic narration with Piper (default male Arabic Jordan voice `ar_JO-kareem-medium`).
4. Use FFmpeg to fit the video to 1080x1920, mix narration and optional music, burn Arabic subtitles, and export `output/tech_with_zen_v1.mp4`.

> Agnes generation is intentionally manual in V1. This project does not call an undocumented Agnes API. Agnes cloud generation may require its own API key; check the current Agnes documentation and terms.

## Agnes setup
- Project: https://github.com/lcy362/agnes-video-generator
- Follow its README / Getting Started instructions.
- Create a 15-second project (or generate multiple clips and join them first).
- Download the generated MP4 and place it at `assets/agnes_scene.mp4`.

## Piper voice
Default: `ar_JO-kareem-medium` (Arabic, Jordan; male). This is an Arabic voice, not a guarantee of Modern Standard Arabic pronunciation. Piper models require both `.onnx` and matching `.onnx.json` files. Review model licensing before commercial publication.

## Run locally (Linux / PC)
Python 3.10+ and FFmpeg are required.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -p models
curl -fL "https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx" -o models/ar_JO-kareem-medium.onnx
curl -fL "https://huggingface.co/rhasspy/piper-voices/resolve/main/ar/ar_JO/kareem/medium/ar_JO-kareem-medium.onnx.json" -o models/ar_JO-kareem-medium.onnx.json
python scripts/render.py
```

## Android workflow (recommended)
Use Android as the control/upload device and GitHub Actions as the Linux renderer. Native Piper/ONNX Runtime support can vary by Android/Termux version.

1. Install Termux from F-Droid: https://f-droid.org/packages/com.termux/
2. In Termux:
```bash
pkg update -y && pkg upgrade -y
pkg install -y git python openssh
git clone https://github.com/Mohamedzenatii/tech-with-zen-documentary-factory-P.git
cd tech-with-zen-documentary-factory-P
```
3. Use Agnes in Chrome, download the MP4, then add it to this repository as `assets/agnes_scene.mp4` using GitHub's web interface or Git from Termux.
4. Edit `script.txt` to change the Arabic narration.
5. Open GitHub → Actions → **Tech With Zen Manual Build** → **Run workflow**.
6. Download the generated artifact `tech-with-zen-v1-video`.

## GitHub Actions
The workflow runs manually via `workflow_dispatch`. It installs FFmpeg, Python and Piper, downloads the voice model, renders the video, then uploads the MP4 as a workflow artifact. No GitHub secrets are required for this finalizer.

## Customize
- Narration: edit `script.txt`.
- Voice: change `PIPER_MODEL` to another compatible model file (and update the workflow download step if needed).
- Music: add licensed `assets/music.mp3` (optional).
- Output: `output/tech_with_zen_v1.mp4`.

## Troubleshooting
- Missing video: put the Agnes MP4 at exactly `assets/agnes_scene.mp4`.
- Arabic subtitle shaping: FFmpeg needs libass support and suitable Arabic fonts.
- Piper model error: download both the `.onnx` and matching `.onnx.json` files.
- Framing: set `FIT_MODE=pad` to add black bars instead of center-cropping.
- This V1 has not been represented as an automatically integrated Agnes cloud API; visual generation is a manual step.
