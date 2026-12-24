// Step 1: choose a project and create the workspace of a task.
import { get, post } from "/api.js";
import { action, field, fill, h, notice, textInput } from "/dom.js";
import { openTerminal } from "/terminal.js";
import { t } from "/strings.js";

export const importStep = ({ name, task, go }) => (name ? existing(name, task, go) : create(go));

function create(go) {
  const where = notice(), path = textInput(), url = textInput(), taskName = textInput();
  const browser = h("div", { className: "folders", hidden: true });
  let kind = "folder";

  async function browse(from) {
    const found = await get("folders", { path: from });
    path.value = found.path;
    browser.hidden = false;
    const inside = (folder) => `${found.path.replace(/\/$/, "")}/${folder}`;
    fill(browser,
      h("div", { className: "row" }, h("code", { className: "grow" }, found.path),
        action(t("import.up"), () => browse(found.parent),
          { className: "small", where, disabled: found.parent === found.path }),
        h("button", { type: "button", className: "small", onclick: () => { browser.hidden = true; } }, t("import.choose"))),
      found.folders.length
        ? h("ul", {}, found.folders.map((folder) => h("li", {}, action(folder, () => browse(inside(folder)), { where }))))
        : h("p", { className: "hint" }, t("import.no_folders")));
  }

  const folderPart = h("div", { className: "stack" }, h("div", { className: "row end" }, field(t("import.path"), path),
    action(t("import.browse"), () => browse(path.value), { where })), browser);
  const gitPart = h("div", { hidden: true }, field(t("import.url"), url, t("import.url_hint")));
  const choice = (value) => h("label", {}, h("input", { type: "radio", name: "source", checked: value === kind,
    onchange: () => {
      kind = value;
      folderPart.hidden = kind !== "folder";
      gitPart.hidden = kind !== "git";
    } }), t(`import.${value}`));

  const node = h("div", { className: "page narrow stack" }, h("h1", {}, t("import.title")),
    h("p", {}, t("import.intro")),
    h("fieldset", { className: "choices" }, h("legend", {}, t("import.from")), choice("folder"), choice("git")),
    folderPart, gitPart, field(t("import.name"), taskName, t("import.name_hint")), where,
    h("div", {}, action(t("import.create"), async () => {
      const wanted = taskName.value.trim();
      const source = kind === "folder" ? { kind, path: path.value.trim() } : { kind, url: url.value.trim() };
      const session = await post("task", { task: wanted, source });
      await go(session.id ? "import" : "develop", wanted);
    }, { className: "primary", where })));
  return { node };
}

function existing(name, first, go) {
  const where = notice(), body = h("div", { className: "stack" });
  let terminal = null, shown = "";

  function update(task) {
    const { source } = task;
    const cloning = task.sessions.filter((s) => s.kind === "source" && s.task === name).at(-1);
    const now = JSON.stringify([source, task.package, cloning]);
    if (now === shown) return;
    shown = now;
    const watch = cloning && (cloning.running || !source?.ready);
    if (terminal && (!watch || terminal.session !== cloning.id)) { terminal.close(); terminal = null; }
    if (watch && !terminal) terminal = openTerminal(cloning.id);
    const failed = source?.kind === "git" && !source.ready && !cloning?.running;
    fill(body,
      h("dl", { className: "facts" },
        h("dt", {}, t("import.source")), h("dd", {}, h("code", {}, source ? source.url ?? source.path : "?"),
          source?.kind === "folder" && !source.ready && h("p", { className: "notice bad" }, t("import.source_missing"))),
        h("dt", {}, t("import.workspace")), h("dd", {}, h("code", {}, `${task.workspace}/`)),
        h("dt", {}, t("import.record")), h("dd", {}, h("code", {}, `${task.workspace}/gates.md`)),
        h("dt", {}, t("import.package")), h("dd", {}, task.package
          ? h("code", {}, `${task.workspace}/${task.package.path}/`)
          : t("import.package_none", { path: `${task.workspace}/${name}/` }))),
      cloning?.running && h("h2", {}, t("import.cloning")),
      failed && h("div", { className: "notice bad" }, h("p", {}, t("import.clone_failed")),
        action(t("import.clone_again"), () => post("source", { task: name }), { where })),
      terminal && h("div", { className: "output short" }, terminal.node), where,
      h("div", {}, h("button", { type: "button", className: "primary", disabled: Boolean(cloning?.running),
        onclick: () => go("develop", name) }, t("import.go"))));
  }
  update(first);
  return { node: h("div", { className: "page narrow stack" }, h("h1", {}, name), body),
    update, close: () => terminal?.close() };
}
