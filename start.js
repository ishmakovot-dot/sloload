module.exports = {
  daemon: true,
  run: [
    {
      when: "{{gpu === 'nvidia' && platform === 'win32'}}",
      method: "shell.run",
      params: {
        venv: "env",
        env: {
          PYTORCH_ENABLE_MPS_FALLBACK: "1",
          TOKENIZERS_PARALLELISM: "false"
        },
        path: "app",
        message: [
          "python main.py --use-sage-attention --async-offload --supports-fp8-compute --disable-smart-memory"
        ],
        on: [{
          event: "/starting server.+(http:\\/\\/[a-zA-Z0-9.]+:[0-9]+)/i",
          done: true
        }, {
          event: "/errno/i",
          break: false
        }, {
          event: "/error:/i",
          break: false
        }]
      }
    },
    {
      when: "{{gpu !== 'nvidia' || platform !== 'win32'}}",
      method: "shell.run",
      params: {
        venv: "env",
        env: {
          TOKENIZERS_PARALLELISM: "false"
        },
        path: "app",
        message: [
          "python main.py"
        ],
        on: [{
          event: "/starting server.+(http:\\/\\/[a-zA-Z0-9.]+:[0-9]+)/i",
          done: true
        }]
      }
    },
    {
      method: "local.set",
      params: {
        url: "{{input.event[1]}}"
      }
    }
  ]
}