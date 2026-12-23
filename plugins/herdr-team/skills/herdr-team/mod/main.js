// Dialog behind "Claude + Codex team" in the command palette: pick a folder,
// then team.py builds the space.

import { View, div } from "gpui-kit";
import { v_flex } from "gpui-base";
import { exec, focused, spaces, appHome, pickFolder, closeOverlay, notify, theme, props } from "herdr";

export default class Team extends View {
  async open(folder, overlay, machine) {
    if (!folder) return;
    closeOverlay(overlay);
    try {
      const done = await exec("uv", ["run", "--no-project", `${appHome()}/mods/team/team.py`, folder, ...(machine ? [machine] : [])], { timeout: 90000 });
      if (done.code !== 0) notify({ title: "Team did not start", body: done.stderr || done.stdout, level: "error" });
    } catch (error) {
      notify({ title: "Team did not start", body: String(error), level: "error" });
    }
  }

  render() {
    const t = theme();
    const { overlay } = props() ?? {};
    const here = focused()?.cwd;
    const machine = spaces().find((s) => s.id === focused()?.space)?.machine;
    const button = (id, label, onClick) =>
      div().id(id).p(10).rounded(8).border(1).border_color(t.border)
        .hover((s) => s.bg(t.hover)).child(label).on_click(onClick);

    return v_flex().p(16).gap(10).text_size(13).text_color(t.foreground)
      .child(div().font_semibold().child("Claude + Codex team"))
      .children(here
        ? [button("team-here", `Open in ${here}${machine ? ` on ${machine}` : ""}`, (_e, cx) => cx.spawn(() => this.open(here, overlay, machine)))]
        : [])
      .child(button("team-pick", "Choose a folder on this PC…", (_e, cx) =>
        cx.spawn(async () => this.open(await pickFolder({ prompt: "Open team here" }), overlay))));
  }
}
