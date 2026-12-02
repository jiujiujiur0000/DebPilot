# 开发与发布指南

本文档面向希望从源码运行、参与开发、本地打包或自行配置 CI 发布静态 APT 源的开发者。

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

## CI 自动发版与静态 APT 源（Fork / 二次维护）

项目内置了 [scripts/build-apt-repo.sh](scripts/build-apt-repo.sh) 与 [.github/workflows/release-apt-repo.yml](.github/workflows/release-apt-repo.yml)：

1. 在 GitHub 仓库 **Settings → Pages** 启用 **Source: GitHub Actions**，并在 `github-pages` 环境策略中允许 `v*` 标签部署。
2. 生成一套无密码保护的专用 GPG 签名密钥：
   ```bash
   gpg --batch --passphrase '' --quick-generate-key "DebPilot APT Repository <you@example.com>" rsa4096 sign 0
   ```
3. 将 40 位密钥指纹与 ASCII 私钥分别写入仓库 Secrets `GPG_KEY_ID` 和 `GPG_PRIVATE_KEY`。
4. 推送 `v*` 标签（例如 `git tag v0.2.0 && git push origin v0.2.0`），CI 会自动运行测试、构建 `.deb`、上传 GitHub Release 并签名发布静态 APT 源到 GitHub Pages。
