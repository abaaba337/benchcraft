// Small helpers to build the page. Text is always set as text, never as HTML.
import { t } from "/strings.js";

const present = (children) => children.flat(3).filter((c) => c !== null && c !== undefined && c !== false);

export function h(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else if (value === true) node[name] = true;
    else node.setAttribute(name === "className" ? "class" : name, value);
  }
  node.append(...present(children));
  return node;
}

export const fill = (node, ...children) => node.replaceChildren(...present(children));

export const link = (href, text, className) =>
  h("a", { href, target: "_blank", rel: "noopener noreferrer", className }, text);

let counter = 0;
export function field(label, input, hint) {
  input.id = `field-${++counter}`;
  const note = hint && h("p", { className: "hint", id: `${input.id}-hint` }, hint);
  if (note) input.setAttribute("aria-describedby", note.id);
  return h("div", { className: "field" }, h("label", { for: input.id }, label), input, note);
}

export const textInput = (props = {}) =>
  h("input", { type: "text", autocomplete: "off", spellcheck: "false", ...props });

// A place for the outcome of an action
export function notice() {
  const node = h("div", { role: "status" });
  node.clear = () => { fill(node); node.className = ""; };
  node.fail = (error) => {
    node.className = "notice bad";
    fill(node, h("p", {}, error.message), error.detail && h("pre", {}, error.detail));
  };
  return node;
}

// A button that runs an action once at a time and reports failures in `where`
export function action(label, run, { className = "", where, disabled = false } = {}) {
  const button = h("button", { type: "button", className, disabled }, label);
  button.addEventListener("click", async () => {
    button.disabled = true;
    where.clear();
    try {
      await run();
    } catch (error) {
      where.fail(error);
    } finally {
      button.disabled = false;
    }
  });
  return button;
}

export function command(text) {
  const button = h("button", { type: "button", className: "small" }, t("common.copy"));
  button.addEventListener("click", async () => {
    await navigator.clipboard.writeText(text);
    button.textContent = t("common.copied");
    setTimeout(() => { button.textContent = t("common.copy"); }, 1500);
  });
  return h("div", { className: "command" }, h("code", {}, text), button);
}

// Resolves to true if the user confirms
export function ask({ title, body, confirm }) {
  return new Promise((resolve) => {
    const dialog = h("dialog", { "aria-label": title },
      h("h2", {}, title), h("div", { className: "stack" }, body),
      h("div", { className: "actions" },
        h("button", { type: "button", onclick: () => dialog.close("no") }, t("common.cancel")),
        h("button", { type: "button", className: "primary", onclick: () => dialog.close("yes") }, confirm)));
    dialog.addEventListener("close", () => { dialog.remove(); resolve(dialog.returnValue === "yes"); });
    dialog.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && event.target.tagName === "INPUT") dialog.close("yes");
    });
    document.body.append(dialog);
    dialog.showModal();
  });
}
