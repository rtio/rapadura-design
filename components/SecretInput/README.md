# SecretInput

A secret input is write-only: an empty password field that never shows, copies or restores a saved value.

## Anatomy

A ContextStrip naming the exact app, a name Field, a value field (`type="password"`, `autocomplete="new-password"`, so the browser never fills a saved login password into it), the submit button that repeats the target, the outcome Notice, and Facts with key, fingerprint, setter and time.

## States

Required, error, submitting, cleared.

## You provide

The app identifier, the server validation (uppercase letter first, then uppercase letters, digits or underscores, 64 at most; value required, 4096 at most) and the real outcome returned by the server.

## Rules

- No reveal, no copy-value, no download. A replacement never pre-fills the old value.
- The exact app identifier sits in the h1 and beside the submit action.
- After submit, clear the value and say what really happened: "Waiting for approval; nothing changed", "Applied and checked", "Included in the current publish" or "Saved for the next publish". Never a green "Applied" by default.
- On a validation failure keep the key name, clear the value.
- Removing or replacing asks for a Confirmation that names the target; removal is never presented as reversible.
- The preview's script only clears the field and shows the notice. It sends and stores nothing.
