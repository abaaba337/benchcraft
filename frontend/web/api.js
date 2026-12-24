// Talks to the local server. The token comes with the address, after #, and stays in this tab.
import { t } from "/strings.js";

const KEY = "flow2bench-token";
const given = new URLSearchParams(location.hash.slice(1)).get("token");
if (given) {
  sessionStorage.setItem(KEY, given);
  history.replaceState(null, "", "/");
}
const token = sessionStorage.getItem(KEY);

export const hasToken = () => Boolean(token);

export class Failure extends Error {
  constructor(code, detail, params) {
    super(t(`error.${code}`, params));
    this.code = code;
    this.detail = detail;
  }
}

async function call(path, options = {}) {
  let response;
  try {
    response = await fetch(path, {
      ...options, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    });
  } catch {
    throw new Failure("offline");
  }
  const value = await response.json();
  if (!response.ok) throw new Failure(value.error, value.detail, value.params);
  return value;
}

export const get = (action, values = {}) => call(`/api/${action}?${new URLSearchParams(values)}`);
export const post = (action, values = {}) =>
  call(`/api/${action}`, { method: "POST", body: JSON.stringify(values) });

export function openSocket(session) {
  const socket = new WebSocket(`ws://${location.host}/api/terminal/${session}`, ["flow2bench", `token.${token}`]);
  socket.binaryType = "arraybuffer";
  return socket;
}
