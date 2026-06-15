module.exports = {
  run: [{
    method: "shell.run",
    params: {
      message: "git pull"
    }
  }, {
    method: "shell.run",
    params: {
      path: "app",
      message: "git pull"
    }
  }, {
    method: "shell.run",
    params: {
      path: "app/custom_nodes/ComfyUI-Manager",
      message: "git pull"
    }
  }, {
    method: "shell.run",
    params: {
      path: "app/custom_nodes/ComfyUI-LTXVideo",
      message: "git pull"
    }
  }, {
    method: "shell.run",
    params: {
      path: "app/custom_nodes/ComfyUI-VideoHelperSuite",
      message: "git pull"
    }
  }, {
    method: "shell.run",
    params: {
      path: "app/custom_nodes/10S_Nodes",
      message: "git pull"
    }
  }, {
    method: "shell.run",
    params: {
      venv: "env",
      path: "app",
      message: [
        "uv pip install -r requirements.txt"
      ]
    }
  }, {
    method: "shell.run",
    params: {
      venv: "orch_env",
      path: "orchestrator",
      message: [
        "uv pip install -r requirements.txt"
      ]
    }
  }]
}