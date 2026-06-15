module.exports = {
  requires: {
    bundle: "ai"
  },
  run: [
    {
      method: "shell.run",
      params: {
        message: [
          "git clone https://github.com/comfyanonymous/ComfyUI app"
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        message: [
          "git clone https://github.com/ltdrdata/ComfyUI-Manager",
          "git clone https://github.com/Lightricks/ComfyUI-LTXVideo",
          "git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite",
          "git clone https://github.com/TenStrip/10S-Comfy-nodes.git 10S_Nodes",
          "git clone https://github.com/rgthree/rgthree-comfy",
          "git clone https://github.com/receyuki/comfyui-image-metadata-extension",
          "git clone https://github.com/martin-rizzo/ComfyUI-ZImagePowerNodes"
        ],
        path: "app/custom_nodes"
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: [
          "uv pip install -r requirements.txt",
          "uv pip install mediapipe"
        ]
      }
    },
    {
      method: "script.start",
      params: {
        uri: "torch.js",
        params: {
          venv: "env",
          path: "app",
          triton: true,
          sageattention: true
        }
      }
    },
    {
      method: "fs.link",
      params: {
        drive: {
          "checkpoints": "app/models/checkpoints",
          "diffusion_models": "app/models/diffusion_models",
          "text_encoders": "app/models/text_encoders",
          "vae": "app/models/vae",
          "loras": "app/models/loras",
          "latent_upscale_models": "app/models/latent_upscale_models"
        },
        peers: [
          "https://github.com/cocktailpeanutlabs/comfyui.git",
          "https://github.com/pinokiofactory/stable-diffusion-webui-forge.git"
        ]
      }
    },
    {
      method: "fs.link",
      params: {
        drive: {
          "output": "app/output"
        }
      }
    },
    {
      method: "shell.run",
      params: {
        message: [
          "{{platform === 'win32' ? 'if not exist app\\\\user\\\\default\\\\workflows\\\\sloload mkdir app\\\\user\\\\default\\\\workflows\\\\sloload & if not exist app\\\\input mkdir app\\\\input' : 'mkdir -p app/user/default/workflows/sloload app/input'}}"
        ]
      }
    },
    {
      method: "fs.copy",
      params: {
        src: "workflows/pass1_zit_t2i_api.json",
        dest: "app/user/default/workflows/sloload/pass1_zit_t2i_api.json"
      }
    },
    {
      method: "fs.copy",
      params: {
        src: "workflows/pass2_10eros_i2v_api.json",
        dest: "app/user/default/workflows/sloload/pass2_10eros_i2v_api.json"
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "orch_env",
        path: "orchestrator",
        message: [
          "uv pip install -r requirements.txt"
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "env",
        env: {
          TOKENIZERS_PARALLELISM: "false"
        },
        path: "app",
        message: [
          "python main.py --use-sage-attention --async-offload --supports-fp8-compute --disable-smart-memory"
        ],
        on: [{
          event: "/http:\\/\\/[a-zA-Z0-9.]+:[0-9]+/",
          kill: true
        }, {
          event: "/errno/i",
          break: false
        }, {
          event: "/error:/i",
          break: false
        }]
      }
    }
  ]
}