"""Open (or return to) a Claude + Codex team space for a folder.

    uv run --no-project team.py <folder> [machine]

With a machine (see `hc machine ls`), the folder and agents are there.

Claude | Codex side by side, plus TEAM.md below if an `artifact` mod is installed.
"""
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find(name, *fallback):
    found = shutil.which(name)
    if found:
        return found
    path = Path(os.environ.get("LOCALAPPDATA", ""), "Programs", *fallback)
    if path.is_file():
        return str(path)
    sys.exit(f"{name} not found")


APP = find("herdr-app", "herdr-app", "herdr-app.exe")
HC = find("hc", "herdr-core", "hc.exe")


def call(*argv):
    done = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit((done.stderr or done.stdout).strip() or f"{argv[0]} failed")
    return done.stdout


def app(command, **args):
    return json.loads(call(APP, "do", command, json.dumps(args)))


def spaces():
    return json.loads(call(APP, "ls"))["spaces"]


def locate(terminal):
    """(pane, tab) showing a terminal."""
    for _ in range(20):
        for space in spaces():
            for tab in space["tabs"]:
                for item in tab["terminals"]:
                    if item["terminal"] == terminal:
                        return item["pane"], tab["id"]
        time.sleep(0.25)
    sys.exit(f"{terminal} did not appear in the window")


def board_text(text, claude, codex):
    members = (
        "## Members\n\n| Agent | Terminal |\n|---|---|\n"
        f"| Claude | `{claude}` |\n| Codex | `{codex}` |\n\n"
    )
    if text is None:
        return (
            f"# Team board\n\n{members}"
            "## Now\n\n- Claude: waiting for a task\n- Codex: waiting for a task\n\n"
            "## Decisions\n\n## Log\n"
        )
    text, found = re.subn(r"(?ms)^## Members\n.*?(?=^## |\Z)", lambda _: members, text)
    return text if found else text.rstrip() + f"\n\n{members}"


class Here:
    machine = None

    def codex(self, prompt):
        if os.name == "nt":
            return ["codex", "--no-daemon", prompt]
        # As on a remote machine: a split pane may lack the login PATH.
        return There.codex(self, prompt)

    def folder(self, given):
        folder = Path(given).expanduser().resolve()
        if not folder.is_dir():
            sys.exit(f"not a folder: {folder}")
        return str(folder)

    def brief(self):
        return (HERE / "BRIEF.md").as_posix()

    def same(self, a, b):
        return Path(a) == Path(b)

    def write_board(self, folder, claude, codex):
        board = Path(folder) / "TEAM.md"
        old = board.read_text(encoding="utf-8") if board.exists() else None
        board.write_text(board_text(old, claude, codex), encoding="utf-8", newline="\n")
        return str(board)


class There:
    def __init__(self, machine):
        self.machine = machine

    def codex(self, prompt):
        # A split pane starts its program without the login PATH.
        return ["bash", "-lic", 'exec codex --no-daemon "$1"', "codex", prompt]

    def run(self, *argv, data=None, ok=(0,)):
        done = subprocess.run(
            [HC, "exec", "--on", self.machine, *(["-i"] if data is not None else []), *argv],
            input=data, capture_output=True,
        )
        if done.returncode not in ok:
            sys.exit(f"{self.machine}: {done.stderr.decode('utf-8', 'replace').strip() or argv[0] + ' failed'}")
        return done

    def folder(self, given):
        done = self.run("readlink", "-e", given, ok=(0, 1))
        folder = done.stdout.decode().strip()
        if not folder or self.run("test", "-d", folder, ok=(0, 1)).returncode:
            sys.exit(f"not a folder on {self.machine}: {given}")
        return folder

    def brief(self):
        # The agents there cannot read this PC's files, so copy the brief over.
        path = self.run("printenv", "HOME").stdout.decode().strip() + "/.herdr-team/BRIEF.md"
        self.run("mkdir", "-p", posixpath.dirname(path))
        self.run("tee", path, data=(HERE / "BRIEF.md").read_bytes().replace(b"\r\n", b"\n"))
        return path

    def same(self, a, b):
        return a.rstrip("/") == b.rstrip("/")

    def write_board(self, folder, claude, codex):
        board = posixpath.join(folder, "TEAM.md")
        missing = self.run("test", "-e", board, ok=(0, 1)).returncode
        old = None if missing else self.run("cat", board).stdout.decode("utf-8")
        # Agents there know their terminals without the machine prefix.
        text = board_text(old, claude.split("/")[-1], codex.split("/")[-1])
        self.run("tee", board, data=text.encode())
        return board


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: team.py <folder> [machine]")
    host = There(sys.argv[2]) if len(sys.argv) == 3 and sys.argv[2] else Here()
    folder = host.folder(sys.argv[1])
    name = f"team: {posixpath.basename(folder.replace(chr(92), '/'))}"

    for space in spaces():
        if space["name"] == name and space["machine"] == host.machine and host.same(space["folder"], folder):
            app("space.select", id=space["id"])
            print(json.dumps({"space": space["id"], "reused": True}))
            return

    brief = host.brief()

    def prompt(who):
        return f"You are {who}. Read the file {brief} and follow it."

    where = {"machine": host.machine} if host.machine else {"machine": ""}
    made = app("space.new", name=name, folder=folder, argv=["claude"], task=prompt("Claude"), **where)
    claude = made["terminal"]
    pane, tab = locate(claude)

    # Board first, so it spans the full width under both agents. It needs the
    # optional `artifact` mod; without it, TEAM.md is only a file.
    viewer = (HERE.parent / "artifact" / "main.js").is_file()
    if viewer:
        app("pane.split", direction="down", pane=pane, mod="artifact", props={"tab": tab})
    codex = app(
        "pane.split", direction="right", pane=pane,
        argv=host.codex(prompt("Codex")),
    )["terminal"]

    board = host.write_board(folder, claude, codex)
    if viewer:
        call(HC, "label", claude, f"artifact={int(time.time() * 1000)}:{board}")
    app("pane.focus", pane=pane)
    print(json.dumps({"space": made.get("space"), "claude": claude, "codex": codex}))


if __name__ == "__main__":
    main()
