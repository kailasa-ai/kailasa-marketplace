---
name: herdr-team
description: Install or troubleshoot "Agent team", a herdr-app mod that opens Claude and Codex agents side by side in one project with a shared TEAM.md board, on this PC or a remote machine, and adds more agents to a running team. Use when someone wants agents to work together in herdr, see each other's work, be steered side by side, or start teammates.
---

# Agent teams for herdr

Adds a command palette entry to herdr-app. It opens a space named
`team: <folder>` with 2 to 4 agents (Claude and Codex, at least one Claude) side
by side. Each reads `mod/BRIEF.md` and records its work in `TEAM.md` in the
project folder, and you type to any of them.

## Needs

- herdr-app (the window) and herdr-core (`hc`). This is not the older `herdr`
  terminal multiplexer.
- `claude`, `codex` and `uv` on the PC running herdr-app. Built and tested with
  herdr-app 0.1.21 on Windows 11; macOS and Linux desktops are untested.
- For a remote machine: `hc`, `claude` and `codex` there, added with
  `hc machine add`.

## Install

Copy this skill's `mod/` files into the herdr-app home, then check the mod:

```sh
dest="${HERDR_APP_HOME:-$HOME/.config/herdr-app}/mods/team"
mkdir -p "$dest" && cp "${CLAUDE_PLUGIN_ROOT}/skills/herdr-team/mod/"* "$dest/"
herdr-app check "$dest"
```

If `mods/team` already exists, show the person the differences before
replacing it. They may have edited `BRIEF.md`.

## Use

Focus a terminal in the project folder, open the command palette, choose
**Agent team: open or add an agent**, set how many Claude and Codex agents, then
**Open in <folder>**. On a remote machine the button reads
`Open in <folder> on <machine>`. From a shell:

```sh
uv run --no-project "$dest/team.py" <folder> [machine] --claude 1 --codex 1
```

In a team space the same dialog has **Add Claude** and **Add Codex**.

Agents in a team can do both themselves: their first message gives
them the launcher command, and `BRIEF.md` tells them to use it only when the
person asks, because each agent costs money. From a team member's terminal:

```sh
uv run --no-project "$dest/team.py" --add claude
```

On a remote machine the launcher is `~/.herdr-team/team`, with the same
arguments. It needs the watcher below.

## Optional: let agents on remote machines start agents

The window is on this PC, so a remote agent cannot run the launcher itself.
`~/.herdr-team/team` leaves a request as a `team` label on its own terminal. A
watcher in the window runs it and sends the result back.

**Ask the person first, and say what it grants:** any program on a connected
machine that can label a team member's terminal can then start paid agents on
that machine without a prompt. It cannot reach this PC or another machine.

The watcher is this mod placed as a 1 px block in the active layout
(`herdr-app status` names it). Back up `layouts/<name>.json` in the herdr-app
home, then add this to the `children` of a row that is always shown, such as
the bottom margin:

```json
{ "id": "team-watch", "type": "block",
  "content": { "mod": "team", "props": { "watch": true } },
  "size": { "px": 1 } }
```

A shipped layout cannot be changed in structure; clone it first
(`herdr-app do layout.clone`). Requests made before the watcher first runs are
ignored.

It writes `TEAM.md` into the project folder, and on a remote machine copies
the brief to `~/.herdr-team/`. Running it again for the same folder switches
to the existing space. If an `artifact` mod is installed, `TEAM.md` is shown
below the agents; otherwise open it from the Files panel.

## Optional: let Codex message teammates

Codex's sandbox blocks `hc`, so by default Codex only writes to `TEAM.md`
(Claude can still message and read Codex).

**Ask the person before doing this, and say what it grants:** every Codex
session on that machine could then run `hc send` and `hc read` outside its
sandbox. That means it can read any herdr terminal there and type into it,
including shells, so it can get commands run outside the sandbox.

If they agree, create `~/.codex/rules/herdr-team.rules` on each machine where
Codex runs:

```
prefix_rule(pattern=["hc", ["send", "read"]], decision="allow")
prefix_rule(pattern=["hc", "send", "--force"], decision="forbidden")
```

The second rule only catches `--force` given first, so it is not a safeguard
to rely on. Restart Codex afterwards. Delete the file to undo.

## Optional: let Codex start agents

Also blocked by default: Codex asks a Claude teammate or the person instead.

**Ask separately before doing this, and say what it grants:** every Codex
session on that PC could then start new paid agents, in any folder, without a
prompt.

If they agree, add this line to the same rules file, with the launcher path
written exactly as agents are given it (full path, forward slashes):

```
prefix_rule(pattern=["uv", "run", "--no-project", "<full path to mods/team/team.py>"], decision="allow")
```

Confirm with `codex execpolicy check --rules <rules file> -- uv run --no-project
<path> --add claude`. It was tried on Windows only.

On a remote machine the line is
`prefix_rule(pattern=["<its home>/.herdr-team/team"], decision="allow")`,
in that machine's rules file. This has not been tried.

## Troubleshooting

- **`cannot start "codex"`:** `codex` is not on the PATH of a new herdr
  terminal on that machine.
- **A message to Codex sits unsent:** check `hc read <t> --lines 0`, then
  `hc keys <t> enter` if the box holds only that message.
- **Trust or first-run prompts:** the person answers them in the pane.

## Remove

Delete `mods/team/` from the herdr-app home, the `team-watch` block from the
layout, and the rules files if you added them.
