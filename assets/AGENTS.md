# AGENTS.md — assets

## Scope

Images for the project page.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `flow2bench-light.svg`, `flow2bench-dark.svg` | The logo for light and dark pages: streams with nodes flow into a bar chart, with the name Flow2Bench below |
| `flow2bench-wide-light.svg`, `flow2bench-wide-dark.svg` | The same logo with the name beside the mark, for the header of the workbench |
| `icon.svg` | The mark on a square tile, with only three streams, so that it stays clear at small sizes |
| `icon.png` | The icon at 512 × 512 with a transparent background |
| `workflow-<lang>-<mode>.svg` | The process diagram in the READMEs, 4 files: `en` or `zh`, `light` or `dark` |
| `social-preview.png` | Link preview card at 1280 × 640, uploaded by hand in the GitHub repository settings |

## Rules

1. The logos and the icon share one mark: change them together, then export both PNG files again.
2. The logo, the process diagram and the badges share one palette: green `#10B981`, cyan `#06B6D4`, dark blue `#1E293B`, and `#F1F5F9` in place of dark blue on dark pages.
3. The icon must stay readable at 32 pixels, on light and dark backgrounds, and in greyscale.
4. All text is converted to paths. Fonts: Inter Bold for the project name, Inter SemiBold and Noto Sans SC Medium for the process diagram.
5. Do not use Mermaid in the READMEs: GitHub puts zoom buttons on top of the diagram.
6. Keep the mark distinct from the Terminal-Bench-Science logo: this is an independent project.
