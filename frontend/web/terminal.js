// A terminal connected to one session of the server.
import { openSocket } from "/api.js";
import { h } from "/dom.js";
import { t } from "/strings.js";

const THEME = {
  background: "#0b1f24", foreground: "#f4efe4", cursor: "#f2a93b", cursorAccent: "#0b1f24",
  selectionBackground: "#3a6069", black: "#12343b", red: "#ef8a74", green: "#86c99c", yellow: "#f2a93b",
  blue: "#86b4e6", magenta: "#d3a0dc", cyan: "#7fcaca", white: "#dcd8cd", brightBlack: "#8ba2a6",
};

export function openTerminal(session) {
  const screen = h("div", { className: "console-screen" });
  const status = h("p", { className: "console-status", role: "status", hidden: true }, t("terminal.reconnecting"));
  const node = h("div", { className: "console", role: "group", "aria-label": t("terminal.label") }, screen, status);
  const terminal = new Terminal({
    theme: THEME, fontSize: 13, scrollback: 10000, cursorBlink: true,
    fontFamily: "ui-monospace, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace",
  });
  const fit = new FitAddon.FitAddon();
  terminal.loadAddon(fit);
  terminal.loadAddon(new WebLinksAddon.WebLinksAddon());
  let socket, closed = false, timer;

  const send = (message) => { if (socket?.readyState === WebSocket.OPEN) socket.send(JSON.stringify(message)); };
  const sendSize = () => send({ type: "resize", rows: terminal.rows, cols: terminal.cols });

  function connect() {
    let finished = false;
    socket = openSocket(session);
    socket.onopen = () => {
      status.hidden = true;
      terminal.reset(); // The server sends the output so far again
      sendSize();
    };
    socket.onmessage = ({ data }) => {
      if (typeof data !== "string") terminal.write(new Uint8Array(data));
      else if (JSON.parse(data).type === "exit") {
        finished = true;
        terminal.options.cursorBlink = false;
      }
    };
    socket.onclose = () => {
      if (closed || finished) return;
      status.hidden = false;
      timer = setTimeout(connect, 1500);
    };
  }

  terminal.onData((data) => {
    // Long pastes go in pieces, below the size limit of the server
    for (let i = 0; i < data.length; i += 50000) send({ type: "input", data: data.slice(i, i + 50000) });
  });
  terminal.onResize(sendSize);
  // Copy with a selection, and paste, belong to the browser
  terminal.attachCustomKeyEventHandler((event) => {
    const key = event.key.toLowerCase();
    if (!(event.ctrlKey || event.metaKey) || event.altKey) return true;
    return !(key === "v" || (key === "c" && terminal.hasSelection()));
  });

  const observer = new ResizeObserver(() => {
    if (screen.clientWidth > 40 && screen.clientHeight > 20) fit.fit();
  });
  requestAnimationFrame(() => {
    if (closed) return;
    terminal.open(screen);
    observer.observe(screen);
    fit.fit();
    connect();
  });

  return {
    node, session,
    focus: () => terminal.focus(),
    close() {
      closed = true;
      clearTimeout(timer);
      observer.disconnect();
      socket?.close();
      terminal.dispose();
      node.remove();
    },
  };
}
