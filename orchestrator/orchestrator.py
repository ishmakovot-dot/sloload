#!/usr/bin/env python3
"""Two-pass Z-Image-Turbo T2I -> LTX 10Eros I2V orchestrator for ComfyUI."""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

import websocket


class UncensoredAVOrchestrator:
    def __init__(self, host: str = "127.0.0.1:8188", client_id: str | None = None):
        self.host = host
        self.client_id = client_id or str(uuid.uuid4())
        self.ws_url = f"ws://{self.host}/ws?clientId={self.client_id}"
        self.http_url = f"http://{self.host}"

    def wait_for_server(self, timeout: float = 120.0) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"{self.http_url}/system_stats", timeout=5) as resp:
                    if resp.status == 200:
                        return
            except (urllib.error.URLError, TimeoutError):
                time.sleep(1.0)
        raise RuntimeError(f"ComfyUI not reachable at {self.http_url}")

    def _load_workflow(self, path: Path) -> dict[str, Any]:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _update_nodes(self, graph: dict[str, Any], updates: dict[str, dict[str, Any]]) -> None:
        for node_id, node in graph.items():
            meta_title = node.get("_meta", {}).get("title", "")
            class_type = node.get("class_type", "")
            key = meta_title or class_type
            if key in updates:
                node["inputs"].update(updates[key])
            if meta_title in updates:
                node["inputs"].update(updates[meta_title])
            if class_type in updates:
                node["inputs"].update(updates[class_type])

    def queue_prompt(self, graph: dict[str, Any]) -> str:
        payload = json.dumps({"prompt": graph, "client_id": self.client_id}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.http_url}/prompt",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["prompt_id"]

    def wait_for_completion(self, prompt_id: str, timeout: float = 3600.0) -> None:
        ws = websocket.WebSocket()
        ws.connect(self.ws_url)
        deadline = time.time() + timeout
        try:
            while time.time() < deadline:
                raw = ws.recv()
                if isinstance(raw, bytes):
                    continue
                message = json.loads(raw)
                msg_type = message.get("type")
                data = message.get("data", {})
                if msg_type == "execution_error" and data.get("prompt_id") == prompt_id:
                    raise RuntimeError(f"GPU node failure: {data}")
                if msg_type == "executing":
                    if data.get("prompt_id") == prompt_id and data.get("node") is None:
                        return
        finally:
            ws.close()
        raise TimeoutError(f"Prompt {prompt_id} timed out after {timeout}s")

    def get_history(self, prompt_id: str) -> dict[str, Any]:
        with urllib.request.urlopen(f"{self.http_url}/history/{prompt_id}") as resp:
            history = json.loads(resp.read().decode("utf-8"))
        return history.get(prompt_id, {})

    def get_saveimage_output(self, prompt_id: str, prefix: str = "sloload_pass1") -> dict[str, str]:
        history = self.get_history(prompt_id)
        outputs = history.get("outputs", {})
        for node_output in outputs.values():
            images = node_output.get("images", [])
            for image in images:
                filename = image.get("filename", "")
                if filename.startswith(prefix):
                    return {
                        "filename": filename,
                        "subfolder": image.get("subfolder", ""),
                        "type": image.get("type", "output"),
                    }
        raise RuntimeError(f"No SaveImage output found for prefix '{prefix}'")

    def get_video_output(self, prompt_id: str, prefix: str = "sloload_video") -> dict[str, str]:
        history = self.get_history(prompt_id)
        outputs = history.get("outputs", {})
        for node_output in outputs.values():
            for key in ("gifs", "videos", "images"):
                items = node_output.get(key, [])
                for item in items:
                    filename = item.get("filename", "")
                    if filename.startswith(prefix) or filename.endswith(".mp4"):
                        return {
                            "filename": filename,
                            "subfolder": item.get("subfolder", ""),
                            "type": item.get("type", "output"),
                        }
        raise RuntimeError(f"No video output found for prefix '{prefix}'")

    def copy_seed_to_input(self, image_info: dict[str, str], comfy_input_dir: Path) -> str:
        comfy_input_dir.mkdir(parents=True, exist_ok=True)
        params = urllib.parse.urlencode({
            "filename": image_info["filename"],
            "subfolder": image_info["subfolder"],
            "type": image_info["type"],
        })
        src_url = f"{self.http_url}/view?{params}"
        dest_name = image_info["filename"]
        dest_path = comfy_input_dir / dest_name
        with urllib.request.urlopen(src_url) as resp:
            dest_path.write_bytes(resp.read())
        return dest_name

    def execute_pipeline(
        self,
        pass1_workflow: Path,
        pass2_workflow: Path,
        visual_prompt: str,
        motion_prompt: str,
        comfy_input_dir: Path,
        output_dir: Path,
        seed: int | None = None,
    ) -> Path:
        self.wait_for_server()
        seed = seed if seed is not None else random.randint(0, 2**32 - 1)

        pass1 = self._load_workflow(pass1_workflow)
        self._update_nodes(pass1, {
            "Pass1 Visual Prompt": {"text": visual_prompt},
            "Pass1 KSampler": {"seed": seed},
        })
        pass1_id = self.queue_prompt(pass1)
        self.wait_for_completion(pass1_id)
        image_info = self.get_saveimage_output(pass1_id)
        seed_filename = self.copy_seed_to_input(image_info, comfy_input_dir)

        pass2 = self._load_workflow(pass2_workflow)
        motion = f"{motion_prompt}, high motion, cinema style, highly consistent"
        self._update_nodes(pass2, {
            "Pass2 Seed Image": {"image": seed_filename},
            "Pass2 Motion Prompt": {"text": motion},
            "Pass2 RandomNoise": {"noise_seed": seed},
        })
        pass2_id = self.queue_prompt(pass2)
        self.wait_for_completion(pass2_id)
        video_info = self.get_video_output(pass2_id)

        output_dir.mkdir(parents=True, exist_ok=True)
        params = urllib.parse.urlencode({
            "filename": video_info["filename"],
            "subfolder": video_info["subfolder"],
            "type": video_info["type"],
        })
        src_url = f"{self.http_url}/view?{params}"
        dest_path = output_dir / video_info["filename"]
        with urllib.request.urlopen(src_url) as resp:
            dest_path.write_bytes(resp.read())
        return dest_path


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Run SloLoad ZIT -> 10Eros pipeline")
    parser.add_argument("--host", default="127.0.0.1:8188")
    parser.add_argument("--visual-prompt", required=True)
    parser.add_argument("--motion-prompt", required=True)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--pass1-workflow",
        type=Path,
        default=root / "workflows" / "pass1_zit_t2i_api.json",
    )
    parser.add_argument(
        "--pass2-workflow",
        type=Path,
        default=root / "workflows" / "pass2_10eros_i2v_api.json",
    )
    parser.add_argument("--comfy-input", type=Path, default=root / "app" / "input")
    parser.add_argument("--output-dir", type=Path, default=root / "app" / "output")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    orchestrator = UncensoredAVOrchestrator(host=args.host)
    try:
        result = orchestrator.execute_pipeline(
            pass1_workflow=args.pass1_workflow,
            pass2_workflow=args.pass2_workflow,
            visual_prompt=args.visual_prompt,
            motion_prompt=args.motion_prompt,
            comfy_input_dir=args.comfy_input,
            output_dir=args.output_dir,
            seed=args.seed,
        )
        print(json.dumps({"ok": True, "video": str(result)}))
        return 0
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())