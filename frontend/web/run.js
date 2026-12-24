// Starts a check or a review. A paid one first shows its exact command and asks.
import { post } from "/api.js";
import { ask, command, h } from "/dom.js";
import { t } from "/strings.js";

// Returns the session, or null if the user declined
export async function startRun(task, check, options = {}) {
  const plan = await post("plan", { task, check, options });
  if (plan.costly && !(await ask({ title: t("paid.title"), confirm: t("paid.confirm"),
    body: [h("p", {}, t("paid.text", { runs: plan.runs })), check === "review" && h("p", {}, t("paid.review")),
      command(plan.command)].filter(Boolean) }))) return null;
  return post("run", { plan: plan.plan, confirmed: plan.costly });
}
