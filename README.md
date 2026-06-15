# SloLoad

Pinokio launcher for a two-pass uncensored T2I-to-I2V pipeline on NVIDIA Windows:

1. **Pass 1 — Z-Image-Turbo** (8 steps, CFG 1.0): high-fidelity seed frame
2. **Pass 2 — LTX 2.3 10Eros** (8-step distilled + cond_safe LoRA): motion-stable video from that frame

Optimized for **16GB VRAM** via sequential passes, FP8 models, `--async-offload`, and `--disable-smart-memory`.

## Requirements

- Windows 10/11 with NVIDIA GPU (16GB VRAM recommended)
- [Pinokio](https://pinokio.computer/) with AI bundle
- ~40GB free disk for models
- Visual Studio **Desktop development with C++** (only if SageAttention wheel install fails)

## Quick start

1. **Install** — clones ComfyUI, custom nodes, Triton, and SageAttention
2. **Download Models** (three menu items):
   - Z-Image-Turbo (Pass 1)
   - LTX Support Files
   - 10Eros + Distilled LoRA (Pass 2)
3. **Start** — launches ComfyUI with SageAttention
4. **Generate Video** — enter visual + motion prompts

## Pipeline settings (locked in workflows)

| Stage | Steps | CFG | Sampler | Notes |
|-------|-------|-----|---------|-------|
| Z-Image-Turbo | 8 | 1.0 | `res_multistep` / `simple` | Negative via `ConditioningZeroOut` |
| LTX 10Eros | 8 | 1.0 | `euler_ancestral_cfg_pp` | TenStrip `condsafe` LoRA @ 0.8 |

Default video resolution: **384×384**, 49 frames (~10 min/clip on 16GB).

## Python API

```python
from pathlib import Path
from orchestrator.orchestrator import UncensoredAVOrchestrator

orch = UncensoredAVOrchestrator(host="127.0.0.1:8188")
video = orch.execute_pipeline(
    pass1_workflow=Path("workflows/pass1_zit_t2i_api.json"),
    pass2_workflow=Path("workflows/pass2_10eros_i2v_api.json"),
    visual_prompt="photorealistic portrait, cinematic lighting",
    motion_prompt="gentle head turn, natural breathing",
    comfy_input_dir=Path("app/input"),
    output_dir=Path("app/output"),
)
print(video)
```

CLI:

```bash
cd orchestrator
python orchestrator.py \
  --host 127.0.0.1:8188 \
  --visual-prompt "your scene description" \
  --motion-prompt "describe motion left-to-right"
```

## curl example

```bash
# Queue Pass 1 workflow (edit prompts in workflows/pass1_zit_t2i_api.json first)
curl -s -X POST http://127.0.0.1:8188/prompt \
  -H "Content-Type: application/json" \
  -d "{\"prompt\": $(cat workflows/pass1_zit_t2i_api.json), \"client_id\": \"cli-test\"}"
```

## JavaScript fetch example

```javascript
const workflow = await fetch("/workflows/pass1_zit_t2i_api.json").then(r => r.json());
workflow["4"].inputs.text = "photorealistic portrait";
const res = await fetch("http://127.0.0.1:8188/prompt", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ prompt: workflow, client_id: crypto.randomUUID() })
});
const { prompt_id } = await res.json();
console.log(prompt_id);
```

## Project layout

```
├── install.js / start.js / generate.js   # Pinokio launcher
├── workflows/                            # ComfyUI API workflows
├── downloads/                            # Model download scripts
├── orchestrator/                         # Two-pass WebSocket client
└── app/                                  # ComfyUI (created on install)
```

## Custom nodes installed

- ComfyUI-Manager
- ComfyUI-LTXVideo
- ComfyUI-VideoHelperSuite
- 10S-Comfy-nodes (`LTXTiledSampler`, `LTXLatentAnchor`)
- rgthree-comfy
- comfyui-image-metadata-extension
- ComfyUI-ZImagePowerNodes

## Troubleshooting

- **OOM on Pass 2**: Lower resolution in `workflows/pass2_10eros_i2v_api.json` node `7` (e.g. 320×320)
- **SageAttention fails**: Install MSVC C++ build tools, then Reinstall
- **Missing nodes**: Run Update, restart ComfyUI, check terminal for import errors
- **Slow generation**: Expected on 16GB; keep passes sequential (do not merge graphs)