# CodeBlock

A code block separates copyable input (commands, prompts) from non-copyable output.

## Classes

| Class | Use |
|---|---|
| `rp-code` | The block, on `rp-surface-code`. |
| `rp-code__bar` | The caption and, for input, the copy button (`rp-button--secondary rp-button--compact`). |
| `rp-code--output` | Output: transparent ground, no copy action. |
| `rp-code-inline` | Inline code in prose, facts and tables. |

## States

Idle, copying, copied, copy failed.

## You provide

The caption, the exact text, and a polite live region (`role="status"`) for the copy result.

## Rules

- Copy only the executable text, with its line breaks. Never the caption, the button label or a disclosure label.
- Output-only blocks have no copy action.
- Announce success only after the clipboard write resolves. On failure, say so and leave the text selectable.
- The text stays readable if JavaScript fails. A collapsed prompt still offers its copy control.
- Monospace is for commands, digests, keys and fingerprints only. Do not translate commands, API codes or env names.
- Long lines wrap; the block never forces the page to scroll sideways.
