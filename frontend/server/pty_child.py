"""Make the terminal on stdin the controlling terminal, then become the command.

The parent starts this file in a new session. Doing it here avoids forking the threaded server.
"""
import fcntl
import os
import sys
import termios

if __name__ == "__main__":
    fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    try:
        os.execvp(sys.argv[1], sys.argv[1:])
    except OSError as error:
        sys.exit(f"{sys.argv[1]}: {error.strerror}")
