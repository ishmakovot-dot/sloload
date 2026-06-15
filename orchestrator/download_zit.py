from huggingface_hub import hf_hub_download
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "app" / "models"
FILES = [
    ("SeeSee21/Z-Image-Turbo-AIO", "z-image-turbo-fp8-aio.safetensors", "diffusion_models"),
    ("Comfy-Org/z_image_turbo", "split_files/text_encoders/qwen_3_4b.safetensors", "text_encoders"),
    ("Comfy-Org/z_image_turbo", "split_files/vae/ae.safetensors", "vae"),
]

for repo, filename, dest in FILES:
    path = hf_hub_download(repo_id=repo, filename=filename)
    target = BASE / dest / Path(filename).name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)
    print(f"ok {target.name}")