// Dialog behind "Claude + Codex team" in the command palette: pick a folder,
// then team.py builds the space.

import { View, div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { exec, focused, spaces, appHome, pickFolder, closeOverlay, notify, theme, props } from "herdr";

const MOST = 4;

export default class Team extends View {
  claude = 1;
  codex = 1;

  async run(args, overlay) {
    closeOverlay(overlay);
    try {
      const done = await exec("uv", ["run", "--no-project", `${appHome()}/mods/team/team.py`, ...args], { timeout: 120000 });
      if (done.code !== 0) notify({ title: "Team", body: done.stderr || done.stdout, level: "error" });
      else if (done.stdout.includes('"reused"'))
        notify({ title: "Team already open", body: "Use Add Claude or Add Codex to grow it." });
    } catch (error) {
      notify({ title: "Team", body: String(error), level: "error" });
    }
  }

  async open(folder, overlay, machine) {
    if (!folder) return;
    await this.run([folder, ...(machine ? [machine] : []), "--claude", String(this.claude), "--codex", String(this.codex)], overlay);
  }

  render() {
    const t = theme();
    const { overlay } = props() ?? {};
    const here = focused()?.cwd;
    const space = spaces().find((s) => s.id === focused()?.space);
    const machine = space?.machine;
    const button = (id, label, onClick) =>
      div().id(id).p(10).rounded(8).border(1).border_color(t.border)
        .hover((s) => s.bg(t.hover)).child(label).on_click(onClick);
    const counter = (kind, label, least) => {
      const step = (by) => (_e, cx) => {
        const next = this[kind] + by;
        const total = this.claude + this.codex + by;
        if (next < least || total < 2 || total > MOST) return;
        this[kind] = next;
        cx.notify();
      };
      return h_flex().gap(8).items_center()
        .child(div().w(60).child(label))
        .child(button(`${kind}-less`, "−", step(-1)))
        .child(div().w(20).child(String(this[kind])))
        .child(button(`${kind}-more`, "+", step(1)));
    };
    const add = (kind, label) =>
      button(`add-${kind}`, label, (_e, cx) =>
        cx.spawn(() => this.run([...(here ? [here] : []), "--add", kind, "--space", space.id], overlay)));

    return v_flex().p(16).gap(10).text_size(13).text_color(t.foreground)
      .children(space?.name?.startsWith("team: ")
        ? [
            div().font_semibold().child(`Add to ${space.name}`),
            h_flex().gap(8).child(add("claude", "Add Claude")).child(add("codex", "Add Codex")),
          ]
        : [])
      .child(div().font_semibold().child("New team"))
      .child(counter("claude", "Claude", 1))
      .child(counter("codex", "Codex", 0))
      .children(here
        ? [button("team-here", `Open in ${here}${machine ? ` on ${machine}` : ""}`, (_e, cx) => cx.spawn(() => this.open(here, overlay, machine)))]
        : [])
      .child(button("team-pick", "Choose a folder on this PC…", (_e, cx) =>
        cx.spawn(async () => this.open(await pickFolder({ prompt: "Open team here" }), overlay))));
  }
}
