# Facts

Facts are label and value pairs for the details a decision depends on.

## Classes

`rp-facts` on a `dl`: each `dt` is the label in `rp-text-secondary`, each `dd` the value. Use `rp-code-inline` for keys, hosts, digests and fingerprints.

## Rules

- Two columns (8rem and the rest); one column below 32rem.
- Values wrap anywhere. Never truncate a digest, a domain or a fingerprint.
- A secret appears as a reference or fingerprint, never a value.
- A return host is a label, not a link.
- Missing is "Not available" or "Never published", not an empty cell or a zero.
