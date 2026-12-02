<p align="center">
  <img src="data/debpilot.svg" width="84" alt="DebPilot icon" />
</p>

<h1 align="center">DebPilot</h1>

<p align="center">
  轻量、现代的本地 <code>.deb</code> 软件包图形化安装器（<strong>GTK 4 + Libadwaita</strong>），底层直接调用原生 <code>apt-get</code> 与 <code>dpkg</code>。
</p>

---

## 核心特性

- **秒开预检与图标预览**：即时识别安装 / 升级 / 降级 / 残留配置状态并分析依赖，自动提取 `.deb` 内部应用图标展示。
- **实时进度与透明日志**：原生 `apt` 进度条搭配可展开的完整输出面板，安装过程清晰可控。
- **图形化交互接管**：支持 `debconf` 协议弹窗（EULA / 单选 / 多选 / 密码）、`/etc/` 配置冲突对比与伪终端输入。
- **卸载、清理与一键修复**：支持普通卸载与 Purge 彻底清理配置，以及 `dpkg` 中断修复、锁进程识别和更新源重试。
- **终端兜底模式**：可随时一键切入系统默认终端运行原生 `sudo apt install`（`debpilot-cli`）。

---

## 安装与使用

> 适用系统：Ubuntu 24.04+ / Debian 12+ 等基于 APT 且预装 GTK 4 / Libadwaita 的桌面发行版。

### 方式一：通过 APT 源安装（推荐，可随系统更新）

```bash
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://jiujiujiur0000.github.io/DebPilot/debpilot.gpg | sudo tee /etc/apt/keyrings/debpilot.gpg >/dev/null
echo "Types: deb
URIs: https://jiujiujiur0000.github.io/DebPilot
Suites: stable
Components: main
Architectures: all
Signed-By: /etc/apt/keyrings/debpilot.gpg" | sudo tee /etc/apt/sources.list.d/debpilot.sources >/dev/null

sudo apt update && sudo apt install debpilot
```

### 方式二：直接下载 `.deb` 安装

前往 [GitHub Releases](https://github.com/jiujiujiur0000/DebPilot/releases) 下载最新的 `debpilot_*_all.deb`，然后安装：

```bash
sudo apt install ./debpilot_*_all.deb
```

### 设为 `.deb` 文件默认打开方式

安装软件包的流程中会自动询问（默认选中）是否将 DebPilot 注册为系统级 `.deb` 默认打开程序，卸载时会自动还原。

如果安装前曾在文件管理器里手动指定过其他软件，系统级默认不会覆盖个人配置；打开 DebPilot 时界面顶部会提供一键 **“设为默认”** 按钮，也可手动执行一次：

```bash
xdg-mime default dev.debpilot.DebPilot.desktop application/vnd.debian.binary-package application/x-deb
```

### 使用方式

- **图形界面**：双击 `.deb` 文件，或运行 `debpilot [FILE.deb]` 后将安装包拖拽进窗口。
- **命令行兜底**：`debpilot-cli [-s|--simulate] [--no-pause] <FILE.deb>`

---

## 参与开发与开源协议

- 源码目录、本地调试（`make dev-link`）、测试与打包发布说明请见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 本项目基于 [MIT License](LICENSE) 开源。
