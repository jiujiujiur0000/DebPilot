# DebPilot

轻量、现代的本地 `.deb` 软件包图形化安装器（**GTK 4 + Libadwaita**），底层直接调用原生 `apt-get` 与 `dpkg`，告别传统发行版软件商店和 `gdebi` 的卡顿与黑盒报错。

## 核心特性

- **秒开预检与图标提取**：通过 `dpkg-deb`、`dpkg-query` 和 `apt-get --simulate` 即时显示包信息、当前安装状态（全新安装 / 升级 / 同版本 / 降级 / 残留配置）以及待安装依赖清单，并自动提取 `.deb` 内部自带的应用图标（支持 SVG / PNG / XPM / ICO 及符号链接）展示在头部卡片。
- **卸载与彻底清理（Purge）**：支持普通卸载（`apt-get remove`）或开启 Purge 彻底清理配置文件（`apt-get purge`），对已卸载但残留配置文件（`rc`）的包提供一键清理配置入口。
- **真实进度与透明日志**：通过 `APT::Status-Fd` 驱动下载与解包配置进度条，并可随时展开完整 `apt` 输出。
- **原生 `debconf` 协议弹窗**：通过 Unix Socket（`DEBIAN_FRONTEND=passthrough`）接管 EULA 协议、单选、多选、开关、文本、密码等安装交互，无需切黑框终端。
- **配置文件冲突与伪终端交互**：在 `pty.openpty()` 中运行后端，遇到 `/etc/` 配置文件冲突弹出直观对比/选择框；遇到非标准脚本提示时可直接通过日志区交互栏输入。
- **故障诊断与一键修复**：支持降级（`--allow-downgrades`）与冲突卸载二次确认、`dpkg --configure -a` 一键修复、APT 锁占用进程识别以及更新源重试。
- **终端兜底模式**：支持一键切入系统默认终端通过 `debpilot-cli` 执行原生 `sudo apt install`。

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
├── debian/                   # Debian 打包元数据
├── scripts/
│   └── build-apt-repo.sh     # 静态 APT 仓库索引生成脚本
├── .github/workflows/
│   └── release-apt-repo.yml  # GitHub Actions 自动打包并发布到 GitHub Pages
└── tests/
    └── test_debpilot.py
```

---

## 本地测试与打包

```bash
# 运行自动化测试
make test

# 开发调试：将双击 .deb 临时关联到当前仓库源码（修改代码即时生效，无需重复装包）
make dev-link

# 取消开发关联（若已安装系统版 debpilot 则切回正式包）
make dev-unlink

# 构建 .deb 安装包（输出在 dist/debpilot_*.deb）
make deb

# 安装构建好的 .deb
sudo apt install ./dist/debpilot_*.deb
```

如需将 `.deb` 文件默认关联到 DebPilot：

```bash
xdg-mime default dev.debpilot.DebPilot.desktop application/vnd.debian.binary-package application/x-deb
```

---

## 发布为静态 APT 源（GitHub Pages）

项目内置了 `scripts/build-apt-repo.sh` 与 `.github/workflows/release-apt-repo.yml`：

1. 在 GitHub 仓库启用 **Pages (Source: GitHub Actions)**。
2. 生成一套用于仓库签名的 GPG 密钥，并将私钥（`GPG_PRIVATE_KEY`）与密钥 ID（`GPG_KEY_ID`）配置到 GitHub Actions Secrets。
3. 推送 `v*` 标签后，CI 会自动构建 `.deb`、上传 Release 并发布静态 APT 源到 GitHub Pages。

之后用户只需执行即可通过 `apt` 安装和接收更新：

```bash
curl -fsSL https://jiujiujiur0000.github.io/DebPilot/debpilot.gpg | sudo tee /etc/apt/keyrings/debpilot.gpg >/dev/null
echo "Types: deb
URIs: https://jiujiujiur0000.github.io/DebPilot
Suites: stable
Components: main
Signed-By: /etc/apt/keyrings/debpilot.gpg" | sudo tee /etc/apt/sources.list.d/debpilot.sources >/dev/null

sudo apt update && sudo apt install debpilot
```
