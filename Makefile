PREFIX ?= /usr
BINDIR ?= $(PREFIX)/bin
LIBEXECDIR ?= $(PREFIX)/libexec/debpilot
DATADIR ?= $(PREFIX)/share
ICONDIR ?= $(DATADIR)/icons/hicolor/scalable/apps
APPDIR ?= $(DATADIR)/applications
POLKITDIR ?= $(DATADIR)/polkit-1/actions

.PHONY: all clean install uninstall test deb apt-repo

all:
	python3 -m py_compile bin/debpilot libexec/debpilot-root-helper
	bash -n bin/debpilot-cli scripts/build-apt-repo.sh

clean:
	rm -rf bin/__pycache__ libexec/__pycache__ tests/__pycache__

install:
	install -d "$(DESTDIR)$(BINDIR)"
	install -d "$(DESTDIR)$(LIBEXECDIR)"
	install -d "$(DESTDIR)$(APPDIR)"
	install -d "$(DESTDIR)$(POLKITDIR)"
	install -d "$(DESTDIR)$(ICONDIR)"
	install -m 0755 bin/debpilot "$(DESTDIR)$(BINDIR)/debpilot"
	install -m 0755 bin/debpilot-cli "$(DESTDIR)$(BINDIR)/debpilot-cli"
	install -m 0755 libexec/debpilot-root-helper "$(DESTDIR)$(LIBEXECDIR)/debpilot-root-helper"
	install -m 0644 data/dev.debpilot.DebPilot.desktop "$(DESTDIR)$(APPDIR)/dev.debpilot.DebPilot.desktop"
	install -m 0644 data/dev.debpilot.DebPilot.policy "$(DESTDIR)$(POLKITDIR)/dev.debpilot.DebPilot.policy"
	install -m 0644 data/debpilot.svg "$(DESTDIR)$(ICONDIR)/debpilot.svg"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/debpilot"
	rm -f "$(DESTDIR)$(BINDIR)/debpilot-cli"
	rm -f "$(DESTDIR)$(LIBEXECDIR)/debpilot-root-helper"
	rmdir --ignore-fail-on-non-empty "$(DESTDIR)$(LIBEXECDIR)" 2>/dev/null || true
	rm -f "$(DESTDIR)$(APPDIR)/dev.debpilot.DebPilot.desktop"
	rm -f "$(DESTDIR)$(POLKITDIR)/dev.debpilot.DebPilot.policy"
	rm -f "$(DESTDIR)$(ICONDIR)/debpilot.svg"

test:
	python3 tests/test_debpilot.py

deb:
	dpkg-buildpackage -us -uc -b
	mkdir -p dist
	mv -f ../debpilot_*_all.deb ../debpilot_*.buildinfo ../debpilot_*.changes dist/

apt-repo: deb
	bash scripts/build-apt-repo.sh dist apt-repo
