---
name: herdr-team
description: Install or troubleshoot "Claude + Codex team", a herdr-app mod that opens Claude and Codex side by side in one project with a shared TEAM.md board, on this PC or a remote machine. Use when someone wants Claude and Codex to work together in herdr, see each other's work, or be steered side by side.
---

# Claude + Codex team for herdr

Adds a command palette entry to herdr-app. It opens a space named
`team: <folder>` with Claude and Codex side by side. Both read `mod/BRIEF.md`,
record their work in `TEAM.md` in the project folder, and you type to either.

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
**Claude + Codex team**, then **Open in <folder>**. On a remote machine the
button reads `Open in <folder> on <machine>`. From a shell:

```sh
uv run --no-project "$dest/team.py" <folder> [machine]
```

It writes `TEAM.md` into the project folder, and on a remote machine copies
the brief to `~/.herdr-team/`. Running it again for the same folder switches
to the existing space. If an `artifact` mod is installed, `TEAM.md` is shown
below the agents; otherwise open it from the Files panel.

## Optional: let Codex message Claude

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

## Troubleshooting

- **`cannot start "codex"`:** `codex` is not on the PATH of a new herdr
  terminal on that machine.
- **A message to Codex sits unsent:** check `hc read <t> --lines 0`, then
  `hc keys <t> enter` if the box holds only that message.
- **Trust or first-run prompts:** the person answers them in the pane.

## Remove

Delete `mods/team/` from the herdr-app home, and the rules file if you added it.
