#!/usr/bin/env python3
"""Automated unit & integration tests for DebPilot."""

from __future__ import annotations

from importlib.machinery import SourceFileLoader
import json
import os
from pathlib import Path
import selectors
import subprocess
import tempfile
import threading
import time
import unittest


REPO_ROOT = Path(__file__).resolve().parent.parent
HELPER_PATH = REPO_ROOT / "libexec" / "debpilot-root-helper"
GUI_PATH = REPO_ROOT / "bin" / "debpilot"

helper = SourceFileLoader("debpilot_root_helper", str(HELPER_PATH)).load_module()
gui = SourceFileLoader("debpilot_gui", str(GUI_PATH)).load_module()


class TestDebPilotBackend(unittest.TestCase):
    def test_split_debconf_choices(self) -> None:
        self.assertEqual(helper.split_debconf_choices(r"A, B\, C, D"), ["A", "B, C", "D"])
        self.assertEqual(helper.split_debconf_choices(r"Option\ 1, Option 2"), ["Option 1", "Option 2"])
        self.assertEqual(helper.split_debconf_choices(""), [])

    def test_debconf_server_with_perl_passthrough(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            sock_path = os.path.join(tmpdir, "dc.sock")
            srv = helper.DebconfServer(sock_path)
            captured_reqs: list[dict] = []
            orig_emit = helper.emit
            helper.emit = lambda p: captured_reqs.append(p)

            perl_code = r"""
use Debconf::FrontEnd::Passthrough;
my $fe = Debconf::FrontEnd::Passthrough->new();
$fe->capb_backup(1);
$fe->title("EULA Test");
my ($ret, $cap) = $fe->talk("CAPB");
$fe->talk("DATA", "test/eula", "type", "boolean");
$fe->talk("DATA", "test/eula", "description", 'Do you accept ${PRODUCT}?');
$fe->talk("DATA", "test/eula", "extended_description", 'Line 1\nLine 2');
$fe->talk("SUBST", "test/eula", "PRODUCT", "DebPilot");
$fe->talk("SET", "test/eula", "false");
$fe->talk("INPUT", "high", "test/eula");
my $go_ret = $fe->talk("GO");
my ($gret, $gval) = $fe->talk("GET", "test/eula");
print "PERL_OK:$cap:$go_ret:$gval\n";
"""
            env = os.environ.copy()
            env["DEBCONF_PIPE"] = sock_path
            proc = subprocess.Popen(
                ["perl", "-e", perl_code],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env,
            )

            sel = selectors.DefaultSelector()
            sel.register(srv.server.fileno(), selectors.EVENT_READ, data="accept")
            replied = False
            try:
                while proc.poll() is None or srv.clients:
                    for key, _ in sel.select(timeout=0.05):
                        if key.data == "accept":
                            cs, _ = srv.server.accept()
                            cs.setblocking(False)
                            srv.clients[cs.fileno()] = (cs, bytearray())
                            sel.register(cs.fileno(), selectors.EVENT_READ, data=("client", cs.fileno()))
                        else:
                            cfd = key.data[1]
                            cs, cbuf = srv.clients[cfd]
                            chunk = cs.recv(4096)
                            if not chunk:
                                sel.unregister(cfd)
                                cs.close()
                                srv.clients.pop(cfd, None)
                            else:
                                cbuf.extend(chunk)
                                while b"\n" in cbuf:
                                    ln, _, rest = cbuf.partition(b"\n")
                                    cbuf[:] = rest
                                    srv.handle_command(cs, ln.decode())
                                    if srv.waiting_go and not replied:
                                        req = captured_reqs[-1]
                                        self.assertEqual(req["questions"][0]["description"], "Do you accept DebPilot?")
                                        self.assertEqual(req["questions"][0]["extended_description"], "Line 1\nLine 2")
                                        srv.complete_go(req["id"], 0, {"test/eula": "true"})
                                        replied = True
                out, err = proc.communicate(timeout=5)
                self.assertEqual(proc.returncode, 0, err)
                self.assertEqual(out.strip(), "PERL_OK:backup:0:true")
            finally:
                sel.close()
                srv.close()
                helper.emit = orig_emit

    def test_pty_partial_prompt_and_tty_input(self) -> None:
        captured: list[dict] = []
        orig_emit = helper.emit
        helper.emit = lambda p: captured.append(p)
        orig_stdin = os.dup(0)
        r_in, w_in = os.pipe()
        os.dup2(r_in, 0)
        os.close(r_in)

        def feed() -> None:
            time.sleep(0.3)
            os.write(w_in, (json.dumps({"type": "tty_input", "data": "yes\n"}) + "\n").encode())
            time.sleep(0.2)
            os.close(w_in)

        try:
            threading.Thread(target=feed, daemon=True).start()
            rc, tail = helper.run_cmd(
                ["bash", "-c", 'read -p "Proceed? [y/N] " ans; echo "REPLY=$ans"'],
                os.environ.copy(),
                use_status_fd=False,
            )
            self.assertEqual(rc, 0, tail)
            self.assertIn("REPLY=yes", tail)
            self.assertTrue(
                any(m.get("type") == "log" and not m.get("newline") and "Proceed?" in m.get("text", "") for m in captured)
            )
        finally:
            os.dup2(orig_stdin, 0)
            os.close(orig_stdin)
            helper.emit = orig_emit

    def test_inspect_real_built_deb_structure(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_root = Path(tmpdir) / "pkg"
            (pkg_root / "DEBIAN").mkdir(parents=True)
            (pkg_root / "usr" / "bin").mkdir(parents=True)
            (pkg_root / "DEBIAN" / "control").write_text(
                "Package: demo-test\n"
                "Version: 1.2.3\n"
                "Architecture: all\n"
                "Maintainer: Tester <test@example.com>\n"
                "Installed-Size: 16\n"
                "Description: Short summary line\n"
                " Extended details line\n",
                encoding="utf-8",
            )
            deb_file = Path(tmpdir) / "demo-test_1.2.3_all.deb"
            subprocess.run(["dpkg-deb", "--build", str(pkg_root), str(deb_file)], check=True, capture_output=True)
            info = gui.inspect_deb(str(deb_file))
            self.assertEqual(info.package, "demo-test")
            self.assertEqual(info.version, "1.2.3")
            self.assertEqual(info.summary, "Short summary line")
            self.assertEqual(info.relation, "new")


@unittest.skipUnless(
    bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")),
    "GUI display not available in headless environment",
)
class TestDebPilotGUI(unittest.TestCase):
    def test_gui_dialogs_and_diagnostics(self) -> None:
        from gi.repository import GLib

        app = gui.DebInstallerApp()
        errors: list[BaseException] = []

        def checks() -> bool:
            try:
                win = app.props.active_window
                self.assertIsNotNone(win)

                replies: list[tuple[int, int, dict]] = []
                payload = {
                    "id": 42,
                    "title": "测试配置",
                    "can_backup": True,
                    "questions": [
                        {
                            "tag": "q/bool",
                            "type": "boolean",
                            "description": "同意协议？",
                            "extended_description": "协议正文",
                            "default": "true",
                            "choices": [],
                        },
                        {
                            "tag": "q/sel",
                            "type": "select",
                            "description": "选一项",
                            "extended_description": "",
                            "default": "B",
                            "choices": ["A", "B", "C"],
                        },
                        {
                            "tag": "q/multi",
                            "type": "multiselect",
                            "description": "多选",
                            "extended_description": "",
                            "default": "X, Z",
                            "choices": ["X", "Y", "Z"],
                        },
                        {
                            "tag": "q/str",
                            "type": "string",
                            "description": "端口",
                            "extended_description": "",
                            "default": "8080",
                            "choices": [],
                        },
                        {
                            "tag": "q/pwd",
                            "type": "password",
                            "description": "密码",
                            "extended_description": "",
                            "default": "secret",
                            "choices": [],
                        },
                    ],
                }
                dlg = gui.DebconfDialog(payload, lambda rid, code, ans: replies.append((rid, code, ans)))
                dlg.present(win)
                dlg._on_submit(None)
                self.assertEqual(len(replies), 1)
                self.assertEqual(replies[0][2]["q/bool"], "true")
                self.assertEqual(replies[0][2]["q/sel"], "B")
                self.assertEqual(replies[0][2]["q/multi"], "X, Z")

                win._handle_diagnostic({"type": "diagnostic", "kind": "dpkg_interrupted"})
                self.assertEqual(win.banner_action_kind, "repair-dpkg")
                win._handle_diagnostic(
                    {"type": "diagnostic", "kind": "lock_held", "holders": [{"pid": "123", "comm": "apt"}]}
                )
                self.assertEqual(win.banner_action_kind, "retry-last")
            except BaseException as exc:  # pragma: no cover
                errors.append(exc)
            finally:
                app.quit()
            return False

        GLib.timeout_add(250, checks)
        rc = app.run(["debpilot"])
        self.assertEqual(rc, 0)
        if errors:
            raise errors[0]


if __name__ == "__main__":
    unittest.main()
