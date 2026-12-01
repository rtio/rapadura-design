# Breadcrumb

A breadcrumb shows where a page sits, ending in the current page as plain text.

## Classes

`rp-breadcrumb` on a `nav` with an `ol`. The last `li` has `aria-current="page"` and no link.

## Rules

- Every item but the last is a real destination.
- The current page is `rp-text-primary`, unlinked.
- It wraps; it never truncates the current page.
- Links are 0.875rem with a target at least 24px tall.
- Use it in the reading shell. The workspace uses the rail instead.
