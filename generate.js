module.exports = {
  run: [
    {
      method: "input",
      params: {
        title: "SloLoad Generation",
        description: "Two-pass Z-Image-Turbo seed frame -> LTX 10Eros motion video",
        form: [
          {
            key: "visual_prompt",
            title: "Visual prompt (Pass 1 - static frame)",
            type: "textarea",
            value: "photorealistic portrait, soft natural lighting, detailed skin texture"
          },
          {
            key: "motion_prompt",
            title: "Motion prompt (Pass 2 - video)",
            type: "textarea",
            value: "gentle head turn, subtle breathing, natural eye movement"
          },
          {
            key: "host",
            title: "ComfyUI host",
            type: "text",
            value: "127.0.0.1:8188"
          }
        ]
      }
    },
    {
      method: "shell.run",
      params: {
        venv: "orch_env",
        path: "orchestrator",
        message: [
          "python orchestrator.py --host {{input.host}} --visual-prompt \"{{input.visual_prompt}}\" --motion-prompt \"{{input.motion_prompt}}\""
        ]
      }
    }
  ]
}