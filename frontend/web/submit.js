// Step 4: the review sandbox, then commit and push to the user's own repository.
import { get, post } from "/api.js";
import { action, ask, field, fill, h, link, notice, textInput } from "/dom.js";
import { startRun } from "/run.js";
import { openTerminal } from "/terminal.js";
import { t } from "/strings.js";

const NEW_REPOSITORY = "https://github.com/new?visibility=private";
const PARTS = ["gates", "review", "repo", "change", "commit", "push"];
const VERDICT_STATUS = [0, 1, 3]; // Exit statuses of the sandbox that come with a report
const LOOK = { passed: "tag good", failed: "tag bad", inconclusive: "tag bad" };

function diffView(text) {
  const kind = (line) => (/^(diff |index |new file|deleted file|\+\+\+|---|old mode|new mode)/.test(line) ? "meta"
    : line.startsWith("@@") ? "hunk" : line.startsWith("+") ? "added" : line.startsWith("-") ? "removed" : null);
  return h("pre", { className: "diff", tabindex: "0" },
    text.split("\n").map((line) => h("span", { className: kind(line) }, `${line}\n`)));
}

export function submitStep({ name, task: first, go }) {
  const spot = Object.fromEntries(PARTS.map((key) => [key, notice()]));
  const part = Object.fromEntries(PARTS.map((key) => [key, h("div", { className: "stack" })]));
  const url = textInput({ placeholder: "https://github.com/you/my-tasks" });
  const branch = textInput(), message = textInput();
  const terminals = {}; // One for each kind of session: check, clone, push
  let task = first, state = null, seen = null, shown = "";
  message.value = t("repo.message_default", { name });
  branch.addEventListener("input", () => { seen = null; draw(); });

  const latest = (kind) => task.sessions.filter((s) => s.kind === kind && s.task === name
    && (kind !== "check" || s.label === "review")).at(-1);
  const remember = (session) => { task = { ...task, sessions: [...task.sessions.filter((s) => s.id !== session.id), session] }; };

  async function reload() {
    state = await get("submit", { task: name });
    if (!branch.value) branch.value = state.repository.branch;
    if (!url.value) url.value = state.repository.url ?? "";
    draw();
  }

  // The output of a session, while it runs and after a failure. `results` are exit statuses that are no failure
  function outputOf(kind, results = [0]) {
    const session = latest(kind);
    const wanted = session && (session.running || !results.includes(session.exitCode));
    if (terminals[kind] && (!wanted || terminals[kind].session !== session.id)) {
      terminals[kind].close();
      delete terminals[kind];
    }
    if (!wanted) return null;
    terminals[kind] ??= openTerminal(session.id);
    return h("div", { className: "output short" }, terminals[kind].node);
  }

  async function review(scope) {
    const session = await startRun(name, "review", { scope });
    if (!session) return;
    remember(session);
    draw();
  }

  async function openResponse() {
    try {
      await post("file", { task: name, path: "review/response.md", text: "", version: null });
    } catch (error) {
      if (error.code !== "file_exists") throw error;
    }
    await go("develop", name, "review/response.md");
  }

  async function preview() {
    seen = null;
    seen = await post("preview", { task: name, branch: branch.value.trim() });
    await reload();
  }

  async function commit() {
    state.repository = await post("commit",
      { task: name, branch: branch.value.trim(), message: message.value, staged: seen.staged });
    seen = null;
    draw();
  }

  async function push() {
    const plan = await post("pushplan", { task: name });
    const sure = await ask({ title: t("repo.push_title"), confirm: t("repo.push_confirm"), body: [
      h("dl", { className: "facts" }, h("dt", {}, t("repo.push_to")), h("dd", {}, h("code", {}, plan.target)),
        h("dt", {}, t("repo.branch")), h("dd", {}, h("code", {}, plan.branch)),
        h("dt", {}, t("repo.commits")), h("dd", {}, commitList(plan.commits)),
        h("dt", {}, t("repo.change")), h("dd", {}, t("repo.push_files", { count: plan.files }))),
      h("p", { className: "notice" }, t("repo.push_warning")),
      plan.outside.length > 0 && h("div", { className: "notice bad" }, h("p", {}, t("repo.push_outside")),
        h("ul", {}, plan.outside.map((file) => h("li", {}, file))))].filter(Boolean) });
    if (!sure) return;
    remember(await post("push", { plan: plan.plan }));
    draw();
  }

  const commitList = (commits) => h("ul", { className: "plain" }, commits.map((c) => h("li", {}, h("code", {}, c))));

  function drawGates({ consistent, open, maySubmit }) {
    fill(part.gates, maySubmit ? h("p", { className: "notice good" }, t("submit.gates_ok"))
      : h("div", { className: "notice bad" }, h("p", {}, consistent
        ? t("submit.gates_open", { number: open ?? "?" }) : t("submit.gates_broken")),
      h("button", { type: "button", className: "small", onclick: () => go("develop", name) }, t("submit.to_gates"))));
  }

  function drawReview({ verdict, stages, current, accepted }, ready) {
    const session = latest("check"), running = session?.running;
    const busy = !ready || !task.package || task.sessions.some((s) => s.kind === "check" && s.running);
    const start = (label, scope, className) => action(t(label), () => review(scope), { className, where: spot.review, disabled: busy });
    fill(part.review, h("p", { className: "hint" }, t("review.hint")),
      !task.package && h("p", { className: "notice" }, t("test.no_package", { path: `${task.workspace}/${name}/` })),
      h("div", { className: "row" }, start("review.mechanical", "mechanical"), start("review.full", "full", "primary"),
        action(t("review.settings"), async () => go("develop", name, (await post("settings", { task: name })).path),
          { where: spot.review }),
        running && action(t("common.stop"), () => post("stop", { session: session.id }), { where: spot.review })),
      spot.review, outputOf("check", VERDICT_STATUS),
      !running && !verdict && h("p", {}, t("review.none"), " ", t("review.tools_hint")),
      !running && verdict && [
        h("p", { className: accepted ? "notice good" : verdict === "changes_requested" || !current ? "notice bad" : "notice" },
          current ? t(`verdict.${verdict}`) : t("review.outdated")),
        h("ul", { className: "stages" }, stages.map((stage) => h("li", {},
          h("code", {}, stage.name), h("span", { className: LOOK[stage.status] ?? "tag" }, t(`stage.${stage.status}`)),
          h("div", {}, stage.summary, stage.findings.length > 0 && h("details", {},
            h("summary", {}, t("review.findings", { count: stage.findings.length })),
            h("ul", {}, stage.findings.map((finding) => h("li", {}, finding)))))))),
        stages.some((stage) => stage.findings.length) && h("div", { className: "row" },
          action(t("review.response"), openResponse, { where: spot.review }),
          h("span", { className: "hint" }, t("review.response_hint")))]);
  }

  function drawRepository(repository, may) {
    fill(part.repo, repository.cloned ? h("p", {}, h("code", {}, repository.url ?? ""))
      : [h("p", { className: "hint" }, t("repo.hint")), h("p", {}, link(NEW_REPOSITORY, t("repo.make"))),
        h("div", { className: "row end" }, field(t("repo.url"), url), action(t("repo.clone"), async () => {
          remember(await post("repository", { task: name, url: url.value.trim() }));
          await reload();
        }, { where: spot.repo, disabled: Boolean(repository.busy) })), outputOf("clone")], spot.repo);

    fill(part.change, h("div", { className: "row end" }, field(t("repo.branch"), branch),
      action(t(seen ? "repo.preview_again" : "repo.preview"), preview,
        { where: spot.change, disabled: !repository.cloned || !task.package })), spot.change,
    seen && [seen.diff ? [h("pre", { className: "summary" }, seen.summary), diffView(seen.diff)]
      : h("p", {}, t("repo.no_change")),
    seen.cut && h("p", { className: "hint" }, t("repo.cut")),
    seen.ignored.length > 0 && h("div", { className: "notice" }, h("p", {}, t("repo.ignored")),
      h("ul", {}, seen.ignored.map((file) => h("li", {}, file))))]);

    fill(part.commit, h("div", { className: "row end" }, field(t("repo.message"), message),
      action(t("repo.commit_do", { branch: branch.value }), commit, { className: "primary", where: spot.commit,
        disabled: !may || !seen?.diff || !repository.author })),
    repository.cloned && h("p", { className: "hint" }, repository.author
      ? t("repo.author", { author: repository.author }) : t("repo.no_author")),
    h("p", { className: "hint" }, !may ? t("repo.accept_first") : !seen ? t("repo.commit_first") : ""), spot.commit);

    const { commits } = repository;
    fill(part.push, commits.length > 0 && [h("p", { className: "hint" }, t("repo.commits")), commitList(commits)],
      repository.pushed ? [h("p", { className: "notice good" }, t("repo.pushed")),
        repository.page && h("p", {}, link(repository.page, t("repo.page")))]
        : [!commits.length && h("p", { className: "hint" }, t("repo.push_none")),
          h("div", {}, action(t("repo.push_do"), push, { className: "primary", where: spot.push,
            disabled: !may || !commits.length || Boolean(repository.busy) })), outputOf("push")], spot.push);
  }

  function draw() {
    if (!state) return;
    const { gates } = task;
    const now = JSON.stringify([state, gates, task.package, seen?.staged, branch.value,
      task.sessions.filter((s) => s.kind === "check"), latest("clone"), latest("push")]);
    if (now === shown) return;
    shown = now;
    // Drawing again moves the inputs, which takes the focus away
    const active = document.activeElement;
    drawGates(gates);
    drawReview(state.review, gates.maySubmit);
    drawRepository(state.repository, gates.maySubmit && state.review.accepted);
    if (active !== document.activeElement && [branch, message, url].includes(active)) active.focus();
  }

  const titles = { gates: "submit.gates", review: "review.title", repo: "repo.title", change: "repo.change",
    commit: "repo.commit", push: "repo.push" };
  const node = h("div", { className: "page stack" }, h("h1", {}, t("submit.title")), h("p", {}, t("submit.intro")),
    h("ol", { className: "sections" }, PARTS.map((key) => h("li", {}, h("h2", {}, t(titles[key])), part[key]))));
  reload().catch((error) => { fill(part.review, spot.review); spot.review.fail(error); });

  const own = () => JSON.stringify(task.sessions.filter((s) => s.task === name));
  return { node, close: () => Object.values(terminals).forEach((terminal) => terminal.close()),
    async update(value) {
      const before = own();
      task = value;
      if (!state || before !== own()) await reload();
      else draw();
    } };
}
