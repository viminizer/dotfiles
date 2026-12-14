"""Exercise whole-line copying without touching the real clipboard or tmux server."""
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import time
import unittest


class CopyDefaultsTests(unittest.TestCase):
    def test_default_copy_routes_clean_the_selection_and_shift_c_keeps_it_exact(self):
        root = Path(__file__).resolve().parents[1]
        config = (root / "tmux.conf").read_text()
        sample = "• Ready.\n\n  • first item\n  • second item\n"
        expected = "Ready.\n\n• first item\n• second item\n"
        with tempfile.TemporaryDirectory(prefix="tmux-copy-", dir="/tmp") as directory:
            base = Path(directory)
            socket = base / "socket"
            copied = base / "copied"
            settings = base / "copy.conf"
            clipboard = base / "clipboard"
            clipboard.write_text("#!" + sys.executable + "\nimport sys\nfrom pathlib import Path\nPath("
                                 + repr(str(copied)) + ").write_text(sys.stdin.read())\n")
            clipboard.chmod(0o755)
            commands = []
            for line in config.splitlines():
                if line.startswith("run '~/.config/tmux/plugins/tpm/tpm'"):
                    # The plugin replaces early y and mouse bindings with raw copying.
                    for key in ["y", "MouseDragEnd1Pane"]:
                        commands.append("bind-key -T copy-mode-vi " + key
                                        + " send-keys -X copy-pipe-and-cancel "
                                        + shlex.quote("cat > " + shlex.quote(str(copied))))
                elif line.startswith(("bind-key -T copy-mode-vi", "set -g @clean-copy-command")):
                    commands.append(line)
            block = "\n".join(commands)
            block = block.replace("~/.config/tmux/scripts/clean_copy.py",
                                  shlex.quote(str(root / "scripts/clean_copy.py")))
            # Keep format expansion under test with a controlled app value.
            block = block.replace("#{q:pane_current_command}", "#{?pane_current_command,codex,missing}")
            block = block.replace("pbcopy", shlex.quote(str(clipboard)))
            settings.write_text(block)

            def tmux(*args):
                return subprocess.run(["tmux", "-S", str(socket), *args], check=True,
                                      capture_output=True, text=True, timeout=5).stdout

            try:
                program = "import sys;sys.stdout.write(" + repr(sample) + ");sys.stdout.flush();sys.stdin.read()"
                tmux("-f", "/dev/null", "new-session", "-d", "-x", "80", "-y", "12",
                     sys.executable, "-u", "-c", program)
                tmux("set-window-option", "mode-keys", "vi")
                tmux("source-file", str(settings))
                for _ in range(40):
                    if "second item" in tmux("capture-pane", "-p"):
                        break
                    time.sleep(0.025)
                for key in ["y", "Enter", "c", "MouseDragEnd1Pane", "C"]:
                    with self.subTest(key=key):
                        if copied.exists():
                            copied.unlink()
                        tmux("copy-mode")
                        tmux("send-keys", "-X", "history-top")
                        tmux("send-keys", "-X", "start-of-line")
                        tmux("send-keys", "V")
                        tmux("send-keys", "-X", "-N", "3", "cursor-down")
                        if key == "MouseDragEnd1Pane":
                            binding = tmux("list-keys", "-T", "copy-mode-vi", key)
                            action = shlex.split(binding)
                            tmux(*action[action.index("send-keys"):])
                        else:
                            tmux("send-keys", key)
                        for _ in range(40):
                            if copied.exists() and copied.stat().st_size:
                                break
                            time.sleep(0.025)
                        self.assertTrue(copied.exists(), "Copy did not reach the configured clipboard command")
                        self.assertEqual(copied.read_text(), sample if key == "C" else expected)
            finally:
                subprocess.run(["tmux", "-S", str(socket), "kill-server"], capture_output=True)


if __name__ == "__main__":
    unittest.main()
