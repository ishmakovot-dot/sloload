from huggingface_hub import hf_hub_download
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "app" / "models"
FILES = [
    ("Kijai/LTX2.3_comfy", "vae/taeltx2_3.safetensors", "vae"),
    ("Kijai/LTX2.3_comfy", "text_encoders/ltx-2.3_text_projection_bf16.safetensors", "text_encoders"),
    (
        "Comfy-Org/ltx-2",
        "split_files/text_encoders/gemma_3_12B_it_fp4_mixed.safetensors",
        "text_encoders",
    ),
]

for repo, filename, dest in FILES:
    path = hf_hub_download(repo_id=repo, filename=filename)
    target = BASE / dest / Path(filename).name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)
    print(f"ok {target.name}")