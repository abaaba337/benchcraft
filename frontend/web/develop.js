// Step 2: the gates, the user's own agent in a terminal, and the files.
import { get, post } from "/api.js";
import { action, ask, command, field, fill, h, link, notice, textInput } from "/dom.js";
import { filePanel } from "/files.js";
import { openTerminal } from "/terminal.js";
import { t } from "/strings.js";

const CHOSEN = "flow2bench-agent";

function gatePanel(openRecord) {
  const body = h("div");
  let shown = "";
  const node = h("section", { className: "panel gates", "aria-label": t("gates.title") },
    h("div", { className: "panel-head" }, h("h2", {}, t("gates.title")),
      h("button", { type: "button", className: "small", onclick: openRecord }, t("gates.edit"))), body);

  function update({ gates }) {
    const now = JSON.stringify(gates);
    if (now === shown) return;
    shown = now;
    fill(body,
      h("p", { className: "hint pad" }, t(gates.consistent && !gates.open ? "gates.all" : "gates.explain")),
      !gates.consistent && h("div", { className: "notice bad" }, h("p", {}, t("gates.problems")),
        h("ul", {}, gates.problems.map((problem) => h("li", {}, problem)))),
      h("ol", { className: "ruler" }, gates.rows.map((row) => {
        const passed = row.status === "passed", current = row.number === gates.open;
        return h("li", { className: passed ? "passed" : current ? "current" : "", "aria-current": current ? "step" : null },
          h("span", { className: "number" }, String(row.number)),
          h("div", {}, h("span", { className: "gate-name" }, row.name.replace(/^\d+-/, "")),
            h("span", { className: "gate-state" }, passed ? t("gates.passed", { date: row.date, who: row.closedBy })
              : t(current ? "gates.open_now" : "gates.waiting")),
            row.evidence && h("details", {}, h("summary", {}, t("gates.evidence")), h("p", {}, row.evidence))));
      })));
  }
  return { node, update };
}

function agentPanel(name, workspace, first) {
  const where = notice();
  const tabs = h("div", { className: "tabs", role: "tablist", "aria-label": t("agent.title") });
  const body = h("div", { className: "agent-body" });
  const node = h("section", { className: "panel agent", "aria-label": t("agent.title") },
    h("div", { className: "panel-head" }, tabs), where, body);
  const put = new Set(); // Ended sessions the user has put away
  let agents = null, sessions = first.sessions, terminal = null, shown = "", budget = "";
  let chosen = localStorage.getItem(CHOSEN);

  function sessionOf(id) {
    const own = sessions.filter((s) => s.kind === "agent" && s.task === name && !put.has(s.id)
      && (s.label === id || s.label === `${id}-login`));
    return own.find((s) => s.running) ?? own.at(-1);
  }

  async function detect() {
    if (!terminal) fill(body, h("p", { className: "hint pad" }, t("agent.checking")));
    agents = await get("agents");
    // Without an earlier choice, begin with one that is installed
    if (!agents.some((a) => a.id === chosen)) chosen = (agents.find((a) => a.installed) ?? agents[0]).id;
    shown = "";
    draw();
  }

  async function start(mode) {
    const session = await post("agent", { task: name, agent: chosen, mode, budget });
    sessions = [...sessions.filter((s) => s.id !== session.id), session];
    draw();
    requestAnimationFrame(() => requestAnimationFrame(() => terminal?.focus()));
  }

  async function stop(agent, session) {
    if (await ask({ title: t("agent.stop_title", { name: agent.name }), confirm: t("common.stop"),
      body: h("p", {}, t("agent.stop_text")) })) await post("stop", { session: session.id });
  }

  function draw() {
    if (!agents) return;
    const agent = agents.find((a) => a.id === chosen), session = sessionOf(chosen);
    const now = JSON.stringify([chosen, session, agents.map((a) => sessionOf(a.id)?.running)]);
    if (now === shown) return;
    shown = now;
    fill(tabs, agents.map((a) => h("button", { type: "button", role: "tab", "aria-selected": String(a.id === chosen),
      onclick: () => { chosen = a.id; localStorage.setItem(CHOSEN, a.id); where.clear(); draw(); } },
      a.name, sessionOf(a.id)?.running && h("span", { className: "live", title: t("check.running") }))));
    if (terminal && terminal.session !== session?.id) { terminal.close(); terminal = null; }
    if (!session) {
      fill(body, card(agent));
      return;
    }
    terminal ??= openTerminal(session.id);
    const login = session.label.endsWith("-login");
    fill(body, h("div", { className: "bar" },
      h("span", { className: "grow" }, !session.running ? t("agent.ended", { code: session.exitCode })
        : login ? t("agent.login", { name: agent.name }) : agent.version || agent.name),
      session.running ? action(t("common.stop"), () => stop(agent, session), { className: "small", where })
        : action(t("agent.back"), () => { put.add(session.id); terminal.close(); terminal = null; return detect(); },
          { className: "small", where })),
    login && session.running && chosen === "codex" && h("p", { className: "hint pad" }, t("agent.login_help")),
    h("div", { className: "output" }, terminal.node));
  }

  function card(agent) {
    const again = action(t("common.again"), detect, { where });
    if (!agent.installed) {
      return h("div", { className: "card stack" }, h("h3", {}, t("agent.missing", { name: agent.name })),
        h("p", {}, t("agent.install")), command(agent.install),
        h("div", { className: "row" }, again, link(agent.docs, t("agent.docs"))));
    }
    const input = textInput({ maxlength: "200", placeholder: t("agent.budget_example") });
    input.value = budget;
    input.addEventListener("input", () => { budget = input.value; });
    return h("div", { className: "card stack" },
      h("h3", {}, agent.name),
      h("p", { className: "row" }, h("code", {}, agent.version), h("span", { className: agent.signedIn ? "tag good" : "tag" },
        t(agent.signedIn ? "agent.signed_in" : "agent.not_signed_in"))),
      agent.windowsCopy && h("div", { className: "notice bad" }, h("p", {}, t("agent.windows", { name: agent.name })),
        command(agent.install)),
      h("p", {}, t("agent.start_hint", { path: `${workspace}/` })),
      field(t("agent.budget"), input, t("agent.budget_hint")),
      h("div", { className: "row" },
        action(t("agent.start", { name: agent.name }), () => start("start"), { className: "primary", where }),
        !agent.signedIn && action(t("agent.sign_in"), () => start("login"), { where }), again),
      !agent.signedIn && h("p", { className: "hint" }, t("agent.sign_in_hint", { name: agent.name })));
  }

  detect().catch((error) => where.fail(error));
  return { node, update: (task) => { sessions = task.sessions; draw(); }, close: () => terminal?.close() };
}

export function developStep({ name, task, file }) {
  const files = filePanel(name, task.workspace, file);
  const gates = gatePanel(() => { choose("files"); files.showFile("gates.md"); });
  const agent = agentPanel(name, task.workspace, task);
  gates.update(task);

  // On narrow screens one panel is shown at a time
  const node = h("div", { className: "develop" });
  const switcher = h("div", { className: "switcher" }, ["gates", "agent", "files"].map((key) =>
    h("button", { type: "button", "data-key": key, onclick: () => choose(key) }, t(`${key}.title`))));
  function choose(key) {
    node.dataset.panel = key;
    for (const button of switcher.children) button.setAttribute("aria-pressed", String(button.dataset.key === key));
  }
  node.append(switcher, gates.node, agent.node, files.node);
  choose(file ? "files" : "agent");
  return {
    node, leave: files.leave, dirty: files.dirty, close: agent.close,
    async update(latest) {
      gates.update(latest);
      agent.update(latest);
      await files.update();
    },
  };
}
