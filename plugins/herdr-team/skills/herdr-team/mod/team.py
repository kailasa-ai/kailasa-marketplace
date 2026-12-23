"""Open (or return to) a team space of agents for a folder, or add to one.

    uv run --no-project team.py <folder> [machine] [--claude N] [--codex N]
    uv run --no-project team.py [folder] --add claude|codex --space <space id>

With a machine (see `hc machine ls`), the folder and agents are there.

Agents side by side (a second row past two). Below: TEAM.md, if an `artifact` mod is installed.
"""
import argparse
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


MOST = 4


def members_of(text):
    """[(name, terminal)] from the board's Members table."""
    section = re.search(r"(?ms)^## Members\n(.*?)(?=^## |\Z)", text or "")
    return re.findall(r"(?m)^\| *([^|`]+?) *\| *`([^`]+)` *\|", section[1]) if section else []


def board_text(text, members):
    table = "## Members\n\n| Agent | Terminal |\n|---|---|\n" + "".join(
        f"| {name} | `{terminal}` |\n" for name, terminal in members
    ) + "\n"
    if text is None:
        text = f"# Team board\n\n{table}## Now\n\n## Decisions\n\n## Log\n"
    else:
        text, found = re.subn(r"(?ms)^## Members\n.*?(?=^## |\Z)", lambda _: table, text)
        if not found:
            text = text.rstrip() + f"\n\n{table}"
    missing = [name for name, _ in members if not re.search(rf"(?m)^- {re.escape(name)}:", text)]
    if missing:
        lines = "".join(f"- {name}: waiting for a task\n" for name in missing)
        now = re.search(r"(?ms)^## Now\n(.*?)(?=^## |\Z)", text)
        if now:
            body = now[1].strip("\n")
            body = (body + "\n" if body else "") + lines
            text = text[: now.start(1)] + f"\n{body}\n" + text[now.end(1):]
        else:
            text = text.rstrip() + f"\n\n## Now\n\n{lines}"
    return text


def numbered(kind, taken):
    """"Claude", then "Claude 2", "Claude 3"..."""
    name, n = kind.title(), 1
    while name in taken:
        n += 1
        name = f"{kind.title()} {n}"
    return name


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

    def read_board(self, folder):
        board = Path(folder) / "TEAM.md"
        return board.read_text(encoding="utf-8") if board.exists() else None

    def write_board(self, folder, members):
        board = Path(folder) / "TEAM.md"
        board.write_text(board_text(self.read_board(folder), members), encoding="utf-8", newline="\n")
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

    def read_board(self, folder):
        board = posixpath.join(folder, "TEAM.md")
        if self.run("test", "-e", board, ok=(0, 1)).returncode:
            return None
        return self.run("cat", board).stdout.decode("utf-8")

    def write_board(self, folder, members):
        board = posixpath.join(folder, "TEAM.md")
        # Agents there know their terminals without the machine prefix.
        short = [(name, terminal.split("/")[-1]) for name, terminal in members]
        self.run("tee", board, data=board_text(self.read_board(folder), short).encode())
        return board


def prompt(brief, who, machine, joining=False):
    extra = (
        " You are joining a team that is already running: after reading TEAM.md, "
        "tell each other member with hc send that you have joined."
    ) if joining else ""
    if not machine:
        # The window is on this PC, so only agents here can run the launcher.
        path = (HERE / "team.py").as_posix()
        quoted = f'"{path}"' if " " in path else path
        extra += f" The team launcher is: uv run --no-project {quoted}"
    return f"You are {who}. Read the file {brief} and follow it.{extra}"


def argv_for(host, kind, text):
    return host.codex(text) if kind == "codex" else ["claude", text]


def add(kind, space_id, cwd):
    """Put one more agent into an open team space: space_id, or the caller's own."""
    own = os.environ.get("HC_TERMINAL_ID")
    space = next((
        s for s in spaces()
        if (s["id"] == space_id if space_id else not s["machine"] and any(
            item["terminal"] == own for tab in s["tabs"] for item in tab["terminals"]))
    ), None)
    if not space or not space["name"].startswith("team: "):
        sys.exit("not a team space: focus one, or run this from a team member's terminal")
    host = There(space["machine"]) if space["machine"] else Here()
    folder = host.folder(space["folder"] or cwd)
    panes = {
        item["terminal"].split("/")[-1]: (item["terminal"], item["pane"])
        for tab in space["tabs"] for item in tab["terminals"]
    }
    members = [
        (name, *panes[terminal.split("/")[-1]])
        for name, terminal in members_of(host.read_board(folder))
        if terminal.split("/")[-1] in panes
    ]
    if not members:
        sys.exit(f"TEAM.md in {folder} does not list the agents in this space")
    if len(members) >= MOST:
        sys.exit(f"a team holds at most {MOST} agents")
    who = numbered(kind, [m[0] for m in members])
    # Two side by side, then a second row under each.
    direction, beside = ("right", members[0]) if len(members) == 1 else ("down", members[len(members) - 2])
    brief = host.brief()
    if space_id:
        app("space.select", id=space_id)
    terminal = app(
        "pane.split", direction=direction, pane=beside[2],
        argv=argv_for(host, kind, prompt(brief, who, host.machine, joining=True)),
    )["terminal"]
    host.write_board(folder, [(m[0], m[1]) for m in members] + [(who, terminal)])
    print(json.dumps({"added": who, "terminal": terminal}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", nargs="?", default="")
    parser.add_argument("machine", nargs="?", default="")
    parser.add_argument("--claude", type=int, default=1)
    parser.add_argument("--codex", type=int, default=1)
    parser.add_argument("--add", choices=["claude", "codex"])
    parser.add_argument("--space", default="")
    args = parser.parse_args()
    if args.add:
        return add(args.add, args.space, args.folder)
    kinds = ["claude"] * args.claude + ["codex"] * args.codex
    if args.claude < 1 or args.codex < 0 or not 2 <= len(kinds) <= MOST:
        parser.error(f"a team is 2 to {MOST} agents, at least one of them Claude")
    if not args.folder:
        parser.error("folder is required")

    host = There(args.machine) if args.machine else Here()
    folder = host.folder(args.folder)
    name = f"team: {posixpath.basename(folder.replace(chr(92), '/'))}"

    for space in spaces():
        if space["name"] == name and space["machine"] == host.machine and host.same(space["folder"], folder):
            app("space.select", id=space["id"])
            print(json.dumps({"space": space["id"], "reused": True}))
            return

    brief = host.brief()
    names = []
    for kind in kinds:
        names.append(numbered(kind, names))

    made = app(
        "space.new", name=name, folder=folder, argv=["claude"],
        task=prompt(brief, names[0], host.machine), machine=host.machine or "",
    )
    first = made["terminal"]
    pane, tab = locate(first)

    # Board first, so it spans the full width under the agents. It needs the
    # optional `artifact` mod; without it, TEAM.md is only a file.
    viewer = (HERE.parent / "artifact" / "main.js").is_file()
    if viewer:
        app("pane.split", direction="down", pane=pane, mod="artifact", props={"tab": tab})
    terminals, panes = [first], [pane]
    for i, (who, kind) in enumerate(zip(names[1:], kinds[1:]), start=1):
        # Two side by side, then a second row under each.
        direction, beside = ("right", panes[0]) if i == 1 else ("down", panes[i - 2])
        terminal = app(
            "pane.split", direction=direction, pane=beside,
            argv=argv_for(host, kind, prompt(brief, who, host.machine)),
        )["terminal"]
        terminals.append(terminal)
        panes.append(locate(terminal)[0])

    board = host.write_board(folder, list(zip(names, terminals)))
    if viewer:
        call(HC, "label", first, f"artifact={int(time.time() * 1000)}:{board}")
    app("pane.focus", pane=pane)
    print(json.dumps({"space": made.get("space"), "agents": dict(zip(names, terminals))}))


if __name__ == "__main__":
    main()
