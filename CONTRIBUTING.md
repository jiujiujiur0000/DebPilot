# Contributing & Release Guide

> Also available in [简体中文 README](README.zh-CN.md) · [English README](README.md)

This guide covers repository layout, running from source, adding translations, running automated tests, and building Debian packages / static APT repositories.

## Repository Layout

```text
DebPilot/
├── bin/
│   ├── debpilot              # GTK 4 + Libadwaita GUI application
│   └── debpilot-cli          # Interactive terminal installer companion
├── libexec/
│   └── debpilot-root-helper  # Privileged helper (PTY + Status-Fd + Debconf Passthrough)
├── data/
│   ├── debpilot.svg
│   ├── dev.debpilot.DebPilot.desktop
│   └── dev.debpilot.DebPilot.policy
├── po/
│   ├── LINGUAS               # Enabled translation locales
│   ├── debpilot.pot          # Gettext translation template
│   └── *.po                  # Per-language catalogs
├── debian/                   # Debian packaging metadata (control / rules / templates / manpages)
├── scripts/
│   └── build-apt-repo.sh     # Static APT repository & GPG signature builder
├── .github/workflows/
│   └── release-apt-repo.yml  # GitHub Actions CI for test, .deb build, Release, and Pages
└── tests/
    └── test_debpilot.py      # Backend, i18n, and GTK4 GUI automated tests
```

## Local Development, Testing & Packaging

```bash
# Compile locale catalogs (.mo), check syntax, and run all automated tests
make all && make test

# Link desktop handler directly to this checkout for rapid local debugging
make dev-link

# Unlink development desktop entry
make dev-unlink

# Build Debian package (outputs dist/debpilot_*.deb)
make deb

# Build local static APT repository (outputs apt-repo/)
make apt-repo
```

## Updating or Adding Translations

UI and helper strings use GNU `gettext` (`debpilot` domain).

```bash
# Refresh po/debpilot.pot from source files
xgettext --from-code=UTF-8 --language=Python --keyword=_ -o po/debpilot.pot bin/debpilot libexec/debpilot-root-helper
xgettext --from-code=UTF-8 --language=Shell --keyword=_ --join-existing -o po/debpilot.pot bin/debpilot-cli

# Merge new strings into existing catalogs
for lang in $(cat po/LINGUAS); do
    msgmerge --update --backup=none "po/${lang}.po" po/debpilot.pot
done
```

When adding a new locale `<lang>`, add `<lang>` to `po/LINGUAS`, create `po/<lang>.po`, and add matching localized entries to `data/dev.debpilot.DebPilot.desktop`, `data/dev.debpilot.DebPilot.policy`, and `debian/debpilot.templates`.

## CI Release & Static APT Repo (Forks)

1. In GitHub **Settings → Pages**, set **Source: GitHub Actions** and allow `v*` tag deployments under the `github-pages` environment.
2. Generate a passwordless GPG signing key:
   ```bash
   gpg --batch --passphrase '' --quick-generate-key "DebPilot APT Repository <you@example.com>" rsa4096 sign 0
   ```
3. Store the 40-character key fingerprint in secret `GPG_KEY_ID` and ASCII-armored private key in `GPG_PRIVATE_KEY`.
4. Push a `v*` tag (for example `git tag v0.4.0 && git push origin v0.4.0`) to test, build `.deb`, attach assets to a GitHub Release, and deploy the signed APT repository to GitHub Pages.
