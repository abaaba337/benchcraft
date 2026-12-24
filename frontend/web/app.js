// The frame of the page: task, steps, and the regular refresh.
import { get, hasToken } from "/api.js";
import { fill, h } from "/dom.js";
import { t } from "/strings.js";
import { importStep } from "/import.js";
import { developStep } from "/develop.js";
import { testStep } from "/test.js";
import { submitStep } from "/submit.js";

const STEPS = { import: importStep, develop: developStep, test: testStep, submit: submitStep };
const REFRESH = 3000;

let state = { tasks: [], sessions: [], skill: true };
let view = null; // What a step returns ({ node, update, leave, dirty, close }), with its step and task name

const main = h("main");
const banner = h("p", { className: "banner", role: "alert", hidden: true });
const picker = h("select", { "aria-label": t("app.task"),
  onchange: () => go(picker.value ? "develop" : "import", picker.value) });
const steps = h("nav", { "aria-label": t("app.steps") });

function place() {
  const [, name = "", step = "import"] = location.hash.split("/");
  return { name: state.tasks.includes(name) ? name : "", step: step in STEPS ? step : "import" };
}

// `file` is a file of the workspace to open in the step Develop
async function go(step, name, file) {
  if (view?.leave && !(await view.leave())) {
    picker.value = view.name;
    return;
  }
  history.pushState(null, "", `#/${name}/${step}`);
  await show(file);
}

async function show(file) {
  await refreshState();
  const { name, step: wanted } = place();
  const step = name ? wanted : "import";
  view?.close?.();
  view = null;
  fill(picker, h("option", { value: "" }, t("app.new_task")),
    state.tasks.map((task) => h("option", { value: task }, task)));
  picker.value = name;
  fill(steps, Object.keys(STEPS).map((key, index) =>
    h("button", { type: "button", "aria-current": key === step ? "step" : null, disabled: !name && key !== "import",
      onclick: () => go(key, name) }, h("span", { className: "count" }, String(index + 1)), t(`step.${key}`))));
  document.title = name ? `${name} - ${t("app.name")}` : t("app.name");
  try {
    const task = name ? await get("task", { task: name }) : null;
    view = { ...STEPS[step]({ name, task, go, file }), step, name };
    fill(main, view.node);
  } catch (error) {
    fill(main, h("p", { className: "page" }, error.message));
  }
}

async function refreshState() {
  try {
    state = await get("state");
    banner.hidden = state.skill;
    banner.textContent = t("app.skill_missing");
  } catch (error) {
    banner.hidden = false;
    banner.textContent = error.code === "offline" ? t("app.lost") : error.message;
  }
}

async function refresh() {
  if (!document.hidden) {
    await refreshState();
    const current = view;
    if (current?.name && current.update) {
      try {
        const task = await get("task", { task: current.name });
        if (view === current) await current.update(task);
      } catch { /* The banner already says so, or the next refresh succeeds */ }
    }
  }
  setTimeout(refresh, REFRESH);
}

const logo = h("picture", {},
  h("source", { media: "(prefers-color-scheme: dark)", srcset: "/images/flow2bench-wide-dark.svg" }),
  h("img", { src: "/images/flow2bench-wide-light.svg", alt: t("app.name"), className: "logo" }));

if (hasToken()) {
  document.body.append(h("header", {}, logo, picker, steps), banner, main);
  window.addEventListener("popstate", () => show());
  window.addEventListener("beforeunload", (event) => { if (view?.dirty?.()) event.preventDefault(); });
  show().then(() => setTimeout(refresh, REFRESH));
} else {
  document.body.append(h("header", {}, logo), h("main", {}, h("div", { className: "page narrow stack" },
    h("h1", {}, t("app.no_token")), h("p", {}, t("app.no_token_help")))));
}
