<div align="center">

<!-- Adaptive Dark / Light Animated Hero Banner (Urashima Starry Night / Summer Sky) -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
  <img alt="SilverKurali — Systems & AI Tooling Builder" src="./assets/banner-dark.svg" width="100%" />
</picture>

<br /><br />

[![Location](https://img.shields.io/badge/Osaka_%2F_Nagasaki-Japan-0B1224?style=flat-square&logo=googlemaps&logoColor=7DD3FC&labelColor=131E38)](#)
[![Daily Driver](https://img.shields.io/badge/Fedora_Linux-Btrfs-0B1224?style=flat-square&logo=fedora&logoColor=7DD3FC&labelColor=131E38)](#)
[![Focus](https://img.shields.io/badge/Local--First-BYOK_%C2%B7_MCP_%C2%B7_CLI-0B1224?style=flat-square&logo=rust&logoColor=F7C972&labelColor=131E38)](#)
[![npm](https://img.shields.io/badge/npm-dsh--mesh--access-0B1224?style=flat-square&logo=npm&logoColor=A6A3FF&labelColor=131E38)](https://www.npmjs.com/package/dsh-mesh-access)
[![Email](https://img.shields.io/badge/Email-SilverKurali%40outlook.com-0B1224?style=flat-square&logo=maildotru&logoColor=A6A3FF&labelColor=131E38)](mailto:SilverKurali@outlook.com)

</div>

<br />

> **把底层的掌控感与前端的审美融进同一套工具链。**
> 从 Linux ACPI 功耗解锁、GRUB + Btrfs 星空引导菜单，到原生 Rust 桌面端、全栈 AI 创作画布与 3D 建模打印——我偏爱**高性能、私有化可控（Local-First / BYOK）、对人类与 AI Agent 同样友好（CLI + MCP 原生）**的工程作品。
>
> *Building fast, local-first software that stays in your own hands — spanning Linux hardware control, Rust/TypeScript systems, multimodal AI studios, and parametric 3D fabrication.*

---

### ✦ Featured Projects · 精选代表项目

<!-- PINNED_PROJECTS:START -->
<table>
  <tr>
    <td width="50%" valign="top">
      <h4>⚡ <a href="https://github.com/SilverKurali/clevo-acpi-control">clevo-acpi-control</a> &nbsp;<sup>★ 2</sup></h4>
      <p><b>Linux Clevo / Tongfang 笔记本 ACPI 性能模式与显卡功耗解锁</b></p>
      <p>直接调用原厂 ACPI 接口，在 Linux 下验证解锁 NVIDIA 移动端 GPU TGP / Dynamic Boost（<b>85W → 115W</b>），无需刷写 BIOS / vBIOS 或魔改驱动。</p>
      <p><code>Linux</code> <code>ACPI</code> <code>NVIDIA TGP</code> <code>Shell</code> <code>Python</code> <code>C</code></p>
    </td>
    <td width="50%" valign="top">
      <h4>📱 <a href="https://github.com/SilverKurali/dsh-mesh-access">dsh-mesh-access</a> &nbsp;<sup><a href="https://www.npmjs.com/package/dsh-mesh-access">npm ↗</a></sup></h4>
      <p><b>DeepSeek Harness 手机组网远程控制插件（已上架 npm）</b></p>
      <p>手机浏览器打开即是电脑上正在运行的 DSH 界面——同一实例、同一份会话，免 SSH、免路由器端口转发；配合 <a href="https://github.com/SilverKurali/dsh-mesh-kit">dsh-mesh-kit</a> 支持星空组网 / Tailscale / WireGuard。</p>
      <p><code>Node.js</code> <code>npm</code> <code>DSH Plugin</code> <code>WireGuard</code> <code>Tailscale</code> <code>Shell</code></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>📦 <a href="https://github.com/SilverKurali/FluxDown-rpm">FluxDown-rpm</a> &nbsp;<sup><a href="https://fluxdown.zerx.dev">Site ↗</a></sup></h4>
      <p><b>Rust 多协议高速下载器 · Fedora RPM 打包实践</b></p>
      <p>为 Rust 驱动的多协议下载管理器维护 Fedora RPM 打包（支持 HTTP/FTP/BitTorrent/HLS/DASH）；同步探索纯 Rust 全栈桌面架构（<code>axum</code> + <code>egui</code> + <code>wgpu</code>）。</p>
      <p><code>Rust</code> <code>Fedora RPM</code> <code>egui</code> <code>wgpu</code> <code>Linux</code></p>
    </td>
    <td width="50%" valign="top">
      <h4>🌌 <a href="https://github.com/SilverKurali/grub-theme-rinne">grub-theme-rinne</a></h4>
      <p><b>《ISLAND》风格 GRUB 2.12 深色星空主题 + Btrfs 快照菜单</b></p>
      <p>以御原凛音与浦岛星海为灵感的引导界面，同时集成 <b>Btrfs 快照三层运维菜单</b>（拍快照 / 一键恢复 / 清理删除），把系统急救做成启动时的风景。</p>
      <p><code>GRUB 2.12</code> <code>Btrfs</code> <code>Fedora</code> <code>Shell</code> <code>Python</code></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>🎨 <a href="https://github.com/SilverKurali/huabu">huabu · 画布</a> &nbsp;<sup>⑂ 1</sup></h4>
      <p><b>节点式 AI 短剧 / 漫剧 / 视频创作平台（白标 · 私有化部署）</b></p>
      <p>无限画布多模态流水线、内嵌 <b>Three.js 3D 导演台</b> 与中文化 WASM 图像/剪辑工作台（PhotoCraft / FilmCraft），全功能支持 <b>100% CLI &amp; MCP</b> 双协议接入与多租户运营后台。</p>
      <p><code>TypeScript</code> <code>React Flow</code> <code>Three.js</code> <code>FastAPI</code> <code>WASM</code> <code>Rust</code> <code>MCP</code></p>
    </td>
    <td width="50%" valign="top">
      <h4>🎙️ <a href="https://github.com/SilverKurali/koe">koe</a></h4>
      <p><b>Fedora 44–45 (GNOME Wayland) 原生语音转文字输入法（Vibe Coding 专属）</b></p>
      <p>基于 <b>Rust + GTK4 / Libadwaita</b> 与原生 <b>GNOME Shell OSD 语音胶囊扩展</b>（零焦点抢占），接入豆包流式 ASR 2.0 实时预览出字，经 PipeWire + evdev + <code>/dev/uinput</code> 自动上屏并提供官方 RPM 包。</p>
      <p><code>Rust</code> <code>GTK4</code> <code>Libadwaita</code> <code>GNOME Shell</code> <code>Wayland</code> <code>PipeWire</code> <code>Fedora RPM</code></p>
    </td>
  </tr>
</table>
<!-- PINNED_PROJECTS:END -->

---

### ✦ Tech Stack & Maker Workbench · 技术栈与折腾领域

| 维度 | 核心工具与技术 |
| :--- | :--- |
| **Systems & Native** | ![Rust](https://img.shields.io/badge/Rust-0B1224?style=flat-square&logo=rust&logoColor=F7C972) ![Linux](https://img.shields.io/badge/Fedora_Linux-0B1224?style=flat-square&logo=fedora&logoColor=7DD3FC) ![C](https://img.shields.io/badge/C_%2F_ACPI-0B1224?style=flat-square&logo=c&logoColor=A6A3FF) ![Shell](https://img.shields.io/badge/Bash_%2F_Shell-0B1224?style=flat-square&logo=gnubash&logoColor=6EE7B7) ![Btrfs](https://img.shields.io/badge/Btrfs_%2F_GRUB-0B1224?style=flat-square&logo=linux&logoColor=7DD3FC) ![Docker](https://img.shields.io/badge/Docker-0B1224?style=flat-square&logo=docker&logoColor=7DD3FC) |
| **AI & Full-Stack** | ![TypeScript](https://img.shields.io/badge/TypeScript-0B1224?style=flat-square&logo=typescript&logoColor=7DD3FC) ![Python](https://img.shields.io/badge/Python-0B1224?style=flat-square&logo=python&logoColor=F7C972) ![React](https://img.shields.io/badge/React_%2F_Electron-0B1224?style=flat-square&logo=react&logoColor=7DD3FC) ![FastAPI](https://img.shields.io/badge/FastAPI-0B1224?style=flat-square&logo=fastapi&logoColor=6EE7B7) ![Gemini & MCP](https://img.shields.io/badge/Gemini_%C2%B7_MCP_%C2%B7_CLI-0B1224?style=flat-square&logo=googlegemini&logoColor=A6A3FF) ![WASM](https://img.shields.io/badge/WebAssembly-0B1224?style=flat-square&logo=webassembly&logoColor=A6A3FF) |
| **3D & Fabrication** | ![Three.js](https://img.shields.io/badge/Three.js-0B1224?style=flat-square&logo=threedotjs&logoColor=ECF1FC) ![wgpu](https://img.shields.io/badge/wgpu_%2F_egui-0B1224?style=flat-square&logo=rust&logoColor=F7C972) ![CAD](https://img.shields.io/badge/SolidCraft_CAD-0B1224?style=flat-square&logo=autocad&logoColor=A6A3FF) ![Blender](https://img.shields.io/badge/Blender-0B1224?style=flat-square&logo=blender&logoColor=F7C972) ![3D Print](https://img.shields.io/badge/OrcaSlicer_%C2%B7_FDM_3D_Print-0B1224?style=flat-square&logo=printables&logoColor=6EE7B7) |
| **Engineering Taste** | `Local-First` · `BYOK` · `Agent-Native (100% CLI & MCP)` · `No Bloat` · `Dual-Mode Visual Polish` |

---

### ✦ Activity & GitHub Metrics · 代码足迹

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/stats-light.svg" />
  <img alt="SilverKurali GitHub Activity & Top Languages" src="./assets/stats-dark.svg" width="100%" />
</picture>

<br /><br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/footer-light.svg" />
  <img alt="Keep your tools fast, open, and under the stars" src="./assets/footer-dark.svg" width="100%" />
</picture>

</div>
