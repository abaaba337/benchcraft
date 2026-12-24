// Browse and edit the files of the workspace.
import { Failure, get, post } from "/api.js";
import { action, ask, field, fill, h, notice, textInput } from "/dom.js";
import { t } from "/strings.js";

const size = (bytes) => (bytes < 1000 ? `${bytes} B`
  : bytes < 1e6 ? `${Math.round(bytes / 1000)} kB` : `${(bytes / 1e6).toFixed(1)} MB`);

export function filePanel(name, workspace, startFile) {
  const where = notice();
  const crumbs = h("div", { className: "crumbs" }), body = h("div", { className: "file-body" });
  const node = h("section", { className: "panel files", "aria-label": t("files.title") },
    h("div", { className: "panel-head" }, crumbs), where, body);
  let folder = "", listed = "";
  let open = null; // The file in the editor: { path, version, editor, saved, state, readOnly, crlf }

  const dirty = () => Boolean(open && !open.readOnly && open.editor.value !== open.saved);
  const leave = async () => !dirty() || ask({ title: t("files.discard_title"), confirm: t("files.discard"),
    body: h("p", {}, t("files.discard_text", { path: open.path })) });

  function drawCrumbs(path, tools) {
    const parts = path.split("/").filter(Boolean);
    const step = (label, target) => h("button", { type: "button", className: "crumb",
      onclick: async () => { if (await leave()) await showFolder(target); } }, label);
    fill(crumbs, h("span", { className: "path" }, step(name, ""), parts.map((part, i) =>
      ["/", open && i === parts.length - 1 ? h("strong", {}, part) : step(part, parts.slice(0, i + 1).join("/"))])), tools);
  }

  async function showFolder(path) {
    where.clear();
    open = null;
    folder = path;
    listed = "";
    try {
      await drawFolder();
    } catch (error) {
      where.fail(error);
    }
  }

  async function drawFolder() {
    const wanted = folder, found = await get("files", { task: name, path: wanted });
    const now = JSON.stringify(found);
    if (now === listed || open || wanted !== folder) return;
    listed = now;
    drawCrumbs(folder, h("button", { type: "button", className: "small", onclick: newFile }, t("files.new")));
    fill(body, found.entries.length ? h("ul", { className: "entries" }, found.entries.map((entry) => {
      const path = folder ? `${folder}/${entry.name}` : entry.name;
      const usable = entry.type === "folder" || entry.type === "file";
      return h("li", {}, h("button", { type: "button", disabled: !usable,
        onclick: () => (entry.type === "folder" ? showFolder(path) : showFile(path)) },
        h("span", {}, entry.type === "folder" ? `${entry.name}/` : entry.name),
        h("span", { className: "hint" }, entry.type === "file" ? size(entry.size) : usable ? "" : t("files.link"))));
    })) : h("p", { className: "hint pad" }, t("files.empty")),
    found.more && h("p", { className: "hint pad" }, t("files.more")));
  }

  async function showFile(path) {
    if (!(await leave())) return;
    where.clear();
    let file;
    try {
      file = await get("file", { task: name, path });
    } catch (error) {
      where.fail(error);
      return;
    }
    const state = h("span", { className: "hint", role: "status" });
    const editor = h("textarea", { spellcheck: "false", "aria-label": path, readOnly: file.readOnly });
    editor.value = file.text;
    // The browser turns line ends into \n, so compare with what the editor holds
    open = { path, version: file.version, editor, saved: editor.value, state, readOnly: file.readOnly,
      crlf: file.text.includes("\r\n") };
    const save = action(t("files.save"), saveFile, { className: "small primary", where });
    editor.addEventListener("input", () => { state.textContent = dirty() ? t("files.unsaved") : ""; });
    editor.addEventListener("keydown", (event) => {
      if ((event.ctrlKey || event.metaKey) && event.key === "s") { event.preventDefault(); save.click(); }
    });
    folder = path.split("/").slice(0, -1).join("/");
    drawCrumbs(path, h("span", { className: "row" }, state, !file.readOnly && save));
    fill(body, file.readOnly && h("p", { className: "hint pad" }, t("files.read_only")), editor);
  }

  async function saveFile() {
    const file = open, value = file.editor.value;
    const text = file.crlf ? value.replace(/\n/g, "\r\n") : value;
    try {
      file.version = (await post("file", { task: name, path: file.path, text, version: file.version })).version;
    } catch (error) {
      if (error.code !== "file_changed") throw error;
      conflict(file);
      return;
    }
    file.saved = value;
    file.state.textContent = dirty() ? t("files.unsaved") : t("files.saved");
  }

  function conflict(file) {
    where.fail(new Failure("file_changed"));
    where.append(action(t("files.reload"), async () => { file.saved = file.editor.value; await showFile(file.path); },
      { className: "small", where }));
  }

  async function newFile() {
    const input = textInput();
    const inside = folder ? `${folder}/` : "";
    if (!(await ask({ title: t("files.new"), confirm: t("files.create"),
      body: field(t("files.new_path", { path: `${workspace}/${inside}` }), input) })) || !input.value.trim()) return;
    const path = inside + input.value.trim();
    where.clear();
    try {
      await post("file", { task: name, path, text: "", version: null });
      await showFile(path);
    } catch (error) {
      where.fail(error);
    }
  }

  // The agent edits the same files: follow it, but never overwrite what the user typed
  async function update() {
    if (!open) return drawFolder();
    const file = open, latest = await get("file", { task: name, path: file.path });
    if (open !== file || latest.version === file.version) return;
    if (dirty()) {
      if (!where.childNodes.length) conflict(file);
      return;
    }
    const top = file.editor.scrollTop;
    file.editor.value = latest.text;
    file.saved = file.editor.value;
    file.version = latest.version;
    file.editor.scrollTop = top;
  }

  showFolder("").then(() => startFile && showFile(startFile));
  return { node, update, leave, dirty, showFile };
}
