from huggingface_hub import hf_hub_download
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "app" / "models"
FILES = [
    ("TenStrip/LTX2.3-10Eros", "10Eros_v1-fp8mixed_learned.safetensors", "checkpoints"),
    (
        "TenStrip/LTX2.3_Distilled_Lora_1.1_Experiments",
        "ltx-2.3-22b-distilled-lora-1.1_fro90_ceil32_condsafe.safetensors",
        "loras",
    ),
]

for repo, filename, dest in FILES:
    path = hf_hub_download(repo_id=repo, filename=filename)
    target = BASE / dest / Path(filename).name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)
    print(f"ok {target.name}")