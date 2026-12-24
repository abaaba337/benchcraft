// Step 3: checks and trial runs, with their output.
import { get, post } from "/api.js";
import { action, command, field, fill, h, link, notice, textInput } from "/dom.js";
import { startRun } from "/run.js";
import { openTerminal } from "/terminal.js";
import { t } from "/strings.js";

const AGENTS = ["claude-code", "codex", "antigravity-cli", "gemini-cli", "terminus-2"];
const HARBOR_DOCS = "https://github.com/harbor-framework/harbor";
const DOCKER_DOCS = "https://docs.docker.com/get-started/get-docker/";
const UV_INSTALL = "curl -LsSf https://astral.sh/uv/install.sh | sh";

export function testStep({ name, task: first }) {
  const where = notice(), tools = h("div", { className: "stack" }), packageLine = h("div");
  const output = h("div", { className: "output" }, h("p", { className: "hint pad" }, t("check.output_empty")));
  const states = {}, runButtons = [];
  let task = first, terminal = null, shown = "";

  const isRun = (s) => s.kind === "check" && s.task === name;
  const sessionOf = (check) => task.sessions.filter((s) => isRun(s) && s.label === check).at(-1);

  function follow(session) {
    if (terminal?.session !== session.id) {
      terminal?.close();
      terminal = openTerminal(session.id);
      fill(output, h("div", { className: "bar" }, h("strong", { className: "grow" }, t(`check.${session.label}`)),
        action(t("common.stop"), () => post("stop", { session: session.id }), { className: "small stop", where })), terminal.node);
    }
    drawStates();
  }

  async function run(check, options) {
    const session = await startRun(name, check, options);
    if (!session) return;
    task = { ...task, sessions: [...task.sessions.filter((s) => s.id !== session.id), session] };
    follow(session);
  }

  function drawStates() {
    for (const [check, node] of Object.entries(states)) {
      const session = sessionOf(check);
      if (!session) { fill(node); continue; }
      const text = session.running ? t("check.running") : session.exitCode !== 0
        ? t("check.failed", { code: session.exitCode }) : t(check === "static" ? "check.all_passed" : "check.finished");
      const look = session.running ? "tag live-tag" : session.exitCode ? "tag bad" : check === "static" ? "tag good" : "tag";
      fill(node, h("span", { className: look }, text),
        h("button", { type: "button", className: "small", onclick: () => follow(session) }, t("check.show")));
    }
    const stop = output.querySelector(".stop");
    if (stop) stop.hidden = !task.sessions.some((s) => s.id === terminal?.session && s.running);
    const busy = task.sessions.some((s) => s.kind === "check" && s.running);
    for (const button of runButtons) button.disabled = busy;
  }

  async function drawTools() {
    fill(tools, h("p", { className: "hint" }, t("common.working")));
    const found = await get("tools");
    const chip = (key) => h("li", { className: found[key].ready ? "tag good" : "tag bad" },
      `${t(`tool.${key}`)}: ${found[key].ready ? found[key].version || t("test.ready")
        : t(found[key].found ? "test.not_running" : "test.missing")}`);
    fill(tools, h("div", { className: "row" },
      h("ul", { className: "chips" }, ["upstream", "tasks", "harbor", "docker"].map(chip)),
      action(t("common.again"), drawTools, { className: "small", where })),
    !(found.upstream.ready && found.tasks.ready) && h("div", { className: "fix" }, h("p", {}, t("tool.upstream.fix")),
      action(t("tool.upstream.get"), () => run("fetch"), { className: "small", where })),
    !found.harbor.ready && h("div", { className: "fix" },
      !found.uv.ready && [h("p", {}, t("tool.uv.fix")), command(UV_INSTALL)],
      h("p", {}, t("tool.harbor.fix")), command("uv tool install --python 3.12 harbor==0.30.0"), link(HARBOR_DOCS, t("tool.docs"))),
    !found.docker.ready && h("div", { className: "fix" },
      h("p", {}, t(found.docker.found ? "tool.docker.start" : "tool.docker.fix")), link(DOCKER_DOCS, t("tool.docs"))));
  }

  const number = () => h("input", { type: "number", min: "1", max: "50", value: "1", className: "count-input" });
  function row(check, paid, inputs, values) {
    const button = action(t(paid ? "check.run_paid" : "check.run"), () => run(check, values?.()), { where });
    runButtons.push(button);
    states[check] = h("div", { className: "row state" });
    return h("li", {}, h("h3", {}, t(`check.${check}`)), h("p", { className: "hint" }, t(`check.${check}.what`)),
      h("div", { className: "row end" }, inputs, button), states[check]);
  }
  const oracleRuns = number(), nopRuns = number(), trialRuns = number(), job = h("select");
  const rubricModel = textInput(), trialModel = textInput(), judge = textInput();
  const trialAgent = textInput({ list: "harbor-agents" });

  function drawTask() {
    const now = JSON.stringify([task.package, task.jobs]);
    if (now === shown) return;
    shown = now;
    fill(packageLine, task.package
      ? h("p", {}, `${t("test.package")}: `, h("code", {}, `${task.workspace}/${task.package.path}/`))
      : h("p", { className: "notice" }, t("test.no_package", { path: `${task.workspace}/${name}/` })));
    const before = job.value;
    fill(job, task.jobs.length ? task.jobs.map((j) => h("option", { value: j }, j))
      : h("option", { value: "" }, t("check.no_jobs")));
    if (task.jobs.includes(before)) job.value = before;
  }

  const node = h("div", { className: "test" },
    h("div", { className: "test-list stack" }, h("h1", {}, t("test.title")), packageLine,
      h("section", { className: "stack" }, h("h2", {}, t("test.tools")), tools), where,
      h("ul", { className: "runs" },
        row("static", false, []),
        row("oracle", false, field(t("check.runs"), oracleRuns), () => ({ runs: oracleRuns.valueAsNumber })),
        row("nop", false, field(t("check.runs"), nopRuns), () => ({ runs: nopRuns.valueAsNumber })),
        row("rubric", true, field(t("check.model"), rubricModel), () => ({ model: rubricModel.value.trim() })),
        row("trial", true, [field(t("check.agent"), trialAgent), field(t("check.model"), trialModel),
          field(t("check.runs"), trialRuns)],
        () => ({ agent: trialAgent.value.trim(), model: trialModel.value.trim(), runs: trialRuns.valueAsNumber })),
        row("analyze", true, [field(t("check.job"), job), field(t("check.model"), judge)],
          () => ({ job: job.value, model: judge.value.trim() }))),
      h("p", { className: "hint" }, t("check.keys")),
      h("datalist", { id: "harbor-agents" }, AGENTS.map((value) => h("option", { value })))),
    output);

  function update(latest) {
    const fetching = sessionOf("fetch")?.running;
    task = latest;
    if (fetching && !sessionOf("fetch")?.running) drawTools().catch((error) => where.fail(error));
    drawTask();
    drawStates();
  }
  update(first);
  const last = task.sessions.filter((s) => isRun(s) && s.label !== "review").at(-1);
  if (last) follow(last);
  drawTools().catch((error) => where.fail(error));
  return { node, update, close: () => terminal?.close() };
}
