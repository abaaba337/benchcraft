# AGENTS.md — web

## Scope

The page, as plain JavaScript modules without a build step.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `index.html`, `style.css` | Shell and styles |
| `strings.js` | All texts of the interface |
| `app.js` | Header, steps and shared state |
| `import.js`, `develop.js`, `test.js`, `submit.js` | The four steps |
| `files.js`, `terminal.js`, `run.js` | File browser and editor; terminal; starting a run and confirming a paid one |
| `api.js`, `dom.js` | Requests to the server; building elements |
| [`vendor/`](vendor/AGENTS.md) | Third-party files |

## Rules

1. **Every text is in `strings.js`** and is used through `t(key, values)`, so that a translation is one more table.
2. **Text from files and commands is inserted as text**, never as HTML.
3. **Colours come from the logo** and are defined once at the top of `style.css`, for light and dark. Nothing may be wider than a 390 px screen.
4. Nothing is loaded from other hosts. The content security policy blocks it.
