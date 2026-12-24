"""Start the workbench and print its address."""
import argparse
import signal
import sys

if sys.platform == "win32":
    sys.exit("The workbench needs a Unix terminal. On Windows, run it inside WSL.")

from .app import App, Server


def main():
    parser = argparse.ArgumentParser(prog="frontend/workbench", description="The Flow2Bench workbench.")
    parser.add_argument("--port", type=int, default=8737, help="port on 127.0.0.1 (default: %(default)s; 0: any)")
    port = parser.parse_args().port
    app = App()
    try:
        server = Server(app, port)
    except (OSError, OverflowError) as error:
        sys.exit(f"Port {port} cannot be used ({error}). Try: frontend/workbench --port 0")

    print(f"Flow2Bench workbench\n\n  {server.address}#token={app.token}\n\n"
          "Open this address in your browser. It gives full access to your account on this computer,\n"
          "so do not share it. Press Ctrl+C to stop.", flush=True)

    def stop(*_):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGHUP, stop)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping the agents and test runs that are still open.", flush=True)
        app.sessions.stop_all()


if __name__ == "__main__":
    main()
