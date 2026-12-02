#!/usr/bin/env bash
set -euo pipefail

# Build a static APT repository from built .deb package(s).
# Usage: scripts/build-apt-repo.sh [DEB_SOURCE_DIR] [OUT_DIR] [--gpg-key KEY_ID]

DEB_SRC="${1:-..}"
OUT_DIR="${2:-apt-repo}"
GPG_KEY="${GPG_KEY_ID:-}"

if [[ "${3:-}" == "--gpg-key" && -n "${4:-}" ]]; then
    GPG_KEY="$4"
fi

mkdir -p "$OUT_DIR/pool/main" "$OUT_DIR/dists/stable/main/binary-all"

shopt -s nullglob
debs=("$DEB_SRC"/debpilot_*.deb)
if [[ ${#debs[@]} -eq 0 ]]; then
    echo "错误: 在 $DEB_SRC 中未找到 debpilot_*.deb 文件，请先执行 make deb" >&2
    exit 1
fi

for deb in "${debs[@]}"; do
    cp -f "$deb" "$OUT_DIR/pool/main/"
done

(
    cd "$OUT_DIR"
    dpkg-scanpackages --multiversion pool/main > dists/stable/main/binary-all/Packages
    gzip -9 -n -c dists/stable/main/binary-all/Packages > dists/stable/main/binary-all/Packages.gz

    if command -v apt-ftparchive >/dev/null 2>&1; then
        apt-ftparchive \
            -o APT::FTPArchive::Release::Origin="DebPilot" \
            -o APT::FTPArchive::Release::Label="DebPilot APT Repository" \
            -o APT::FTPArchive::Release::Suite="stable" \
            -o APT::FTPArchive::Release::Codename="stable" \
            -o APT::FTPArchive::Release::Architectures="all" \
            -o APT::FTPArchive::Release::Components="main" \
            release dists/stable > dists/stable/Release
    else
        python3 - <<'PY'
import datetime
import hashlib
import os

dist_dir = "dists/stable"
rel_files = [
    "main/binary-all/Packages",
    "main/binary-all/Packages.gz",
]

now = datetime.datetime.now(datetime.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S UTC")
lines = [
    "Origin: DebPilot",
    "Label: DebPilot APT Repository",
    "Suite: stable",
    "Codename: stable",
    f"Date: {now}",
    "Architectures: all",
    "Components: main",
    "Description: DebPilot static APT repository",
]

for label, algo in (("MD5Sum", "md5"), ("SHA1", "sha1"), ("SHA256", "sha256")):
    lines.append(f"{label}:")
    for rel in rel_files:
        full = os.path.join(dist_dir, rel)
        data = open(full, "rb").read()
        digest = getattr(hashlib, algo)(data).hexdigest()
        lines.append(f" {digest} {len(data):16d} {rel}")

with open(os.path.join(dist_dir, "Release"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
PY
    fi

    if [[ -n "$GPG_KEY" ]]; then
        gpg --batch --yes --armor --detach-sign -u "$GPG_KEY" -o dists/stable/Release.gpg dists/stable/Release
        gpg --batch --yes --clearsign -u "$GPG_KEY" -o dists/stable/InRelease dists/stable/Release
        gpg --batch --yes --export "$GPG_KEY" > debpilot.gpg
        gpg --batch --yes --armor --export "$GPG_KEY" > debpilot.asc
    fi
)

echo "静态 APT 仓库已生成到: $OUT_DIR"
