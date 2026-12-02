<p align="center">
  <img src="data/debpilot.svg" width="84" alt="DebPilot icon" />
</p>

<h1 align="center">DebPilot</h1>

<p align="center">
  轻量、现代的本地 <code>.deb</code> 软件包图形化安装器（<strong>GTK 4 + Libadwaita</strong>），底层直接调用原生 <code>apt-get</code> 与 <code>dpkg</code>，告别传统发行版软件商店和 <code>gdebi</code> 的卡顿与黑盒报错。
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

安装包不会强制劫持系统原有的默认软件商店，如需双击 `.deb` 直接调用 DebPilot，执行一次即可：

```bash
xdg-mime default dev.debpilot.DebPilot.desktop application/vnd.debian.binary-package application/x-deb
```

### 使用方式

- **图形界面**：双击 `.deb` 文件，或运行 `debpilot [FILE.deb]` 后将安装包拖拽进窗口。
- **命令行兜底**：`debpilot-cli [-s|--simulate] [--no-pause] <FILE.deb>`

---

## 目录结构

```text
DebPilot/
├── bin/
│   ├── debpilot              # GTK 4 + Libadwaita 图形主程序
│   └── debpilot-cli          # 终端版交互安装器
├── libexec/
│   └── debpilot-root-helper  # pkexec 提权后端（PTY + Status-Fd + Debconf Passthrough）
├── data/
│   ├── debpilot.svg
│   ├── dev.debpilot.DebPilot.desktop
│   └── dev.debpilot.DebPilot.policy
├── debian/                   # Debian 打包元数据（control / rules / manpages / overrides）
├── scripts/
│   └── build-apt-repo.sh     # 静态 APT 仓库索引与 GPG 签名生成脚本
├── .github/workflows/
│   └── release-apt-repo.yml  # GitHub Actions 自动打包、发版并部署 GitHub Pages
└── tests/
    └── test_debpilot.py      # 后端与 GTK4 GUI 自动化测试
```

---

## 本地开发、测试与打包

```bash
# 运行语法检查与全部自动化测试
make all && make test

# 开发调试：将双击 .deb 关联到当前仓库源码（改代码即时生效，无需反复重装 .deb）
make dev-link

# 取消开发关联（若系统已装正式版则切回正式包）
make dev-unlink

# 构建 .deb 安装包（输出在 dist/debpilot_*.deb）
make deb

# 构建本地静态 APT 仓库（输出在 apt-repo/）
make apt-repo
```

---

## CI 自动发版与静态 APT 源（供 Fork / 二次维护参考）

项目内置了 [scripts/build-apt-repo.sh](scripts/build-apt-repo.sh) 与 [.github/workflows/release-apt-repo.yml](.github/workflows/release-apt-repo.yml)：

1. 在 GitHub 仓库 **Settings → Pages** 启用 **Source: GitHub Actions**，并在 `github-pages` 环境策略中允许 `v*` 标签部署。
2. 生成一套无密码保护的专用 GPG 签名密钥，将 40 位指纹与 ASCII 私钥分别写入仓库 Secrets `GPG_KEY_ID` 和 `GPG_PRIVATE_KEY`。
3. 推送 `v*` 标签（例如 `git tag v0.2.0 && git push origin v0.2.0`），CI 会自动运行单测、构建 `.deb`、上传 GitHub Release 并签名发布静态 APT 源到 GitHub Pages。

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
