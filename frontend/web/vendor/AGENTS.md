# AGENTS.md — vendor

## Scope

Third-party files, unchanged: the terminal emulator xterm.js and two of its add-ons.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `vendor.lock.json` | Version, npm address and integrity of each package, and the SHA-256 of each file |
| `xterm.js`, `xterm.css` | Terminal emulator |
| `addon-fit.js`, `addon-web-links.js` | Fit the terminal to its box; clickable links |
| `LICENSE-*.txt` | Licences, one per package |

## Rules

1. Do not edit these files by hand.
2. To upgrade a package:
   1. Download the tarball of the new version from the npm registry and check it against the `integrity` value published there.
   2. Copy the same files as before out of it.
   3. Update the version, address, integrity and SHA-256 values in `vendor.lock.json`. A test compares them with the files.
