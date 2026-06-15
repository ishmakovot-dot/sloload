module.exports = {
  version: "7.0",
  title: "SloLoad",
  description: "Z-Image-Turbo to LTX 2.3 10Eros uncensored T2I-I2V pipeline (16GB NVIDIA Windows)",

  menu: async (kernel, info) => {
    let installed = info.exists("app/env")
    let running = {
      install: info.running("install.js"),
      start: info.running("start.js"),
      update: info.running("update.js"),
      reset: info.running("reset.js"),
      generate: info.running("generate.js")
    }
    let downloading = [
      "downloads/zit-models.json",
      "downloads/ltx-support.json",
      "downloads/10eros-models.json"
    ]
    let is_downloading = null
    for (let item of downloading) {
      if (info.running(item) === true) {
        is_downloading = item
        break
      }
    }

    if (running.install) {
      return [{
        default: true,
        icon: "fa-solid fa-plug",
        text: "Installing",
        href: "install.js"
      }]
    }

    if (!installed) {
      return [{
        default: true,
        icon: "fa-solid fa-plug",
        text: "Install",
        href: "install.js"
      }]
    }

    if (running.start) {
      let local = info.local("start.js")
      if (local && local.url) {
        return [{
          default: true,
          icon: "fa-solid fa-rocket",
          text: "Open ComfyUI",
          href: local.url
        }, {
          icon: "fa-solid fa-film",
          text: "Generate Video",
          href: "generate.js"
        }, {
          icon: "fa-solid fa-terminal",
          text: "Terminal",
          href: "start.js"
        }]
      }
      return [{
        default: true,
        icon: "fa-solid fa-terminal",
        text: "Terminal",
        href: "start.js"
      }]
    }

    if (is_downloading) {
      return [{
        default: true,
        icon: "fa-solid fa-download",
        text: "Downloading Models",
        href: is_downloading
      }]
    }

    if (running.update) {
      return [{
        default: true,
        icon: "fa-solid fa-plug",
        text: "Updating",
        href: "update.js"
      }]
    }

    if (running.reset) {
      return [{
        default: true,
        icon: "fa-regular fa-circle-xmark",
        text: "Resetting",
        href: "reset.js"
      }]
    }

    if (running.generate) {
      return [{
        default: true,
        icon: "fa-solid fa-film",
        text: "Generating",
        href: "generate.js"
      }]
    }

    return [{
      default: true,
      icon: "fa-solid fa-power-off",
      text: "Start",
      href: "start.js"
    }, {
      icon: "fa-solid fa-film",
      text: "Generate Video",
      href: "generate.js"
    }, {
      icon: "fa-solid fa-download",
      text: "Download Models",
      menu: [{
        text: "Z-Image-Turbo (Pass 1)",
        icon: "fa-solid fa-download",
        href: "downloads/zit-models.json"
      }, {
        text: "LTX Support Files",
        icon: "fa-solid fa-download",
        href: "downloads/ltx-support.json"
      }, {
        text: "10Eros + Distilled LoRA (Pass 2)",
        icon: "fa-solid fa-download",
        href: "downloads/10eros-models.json"
      }]
    }, {
      icon: "fa-solid fa-plug",
      text: "Update",
      href: "update.js"
    }, {
      icon: "fa-solid fa-plug",
      text: "Reinstall",
      href: "install.js"
    }, {
      icon: "fa-regular fa-circle-xmark",
      text: "Reset",
      href: "reset.js",
      confirm: "Reset SloLoad and remove ComfyUI installation?"
    }]
  }
}