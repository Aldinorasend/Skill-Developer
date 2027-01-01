---
name: mode-slicing
description: Slicing mode for UI-only work, such as building or restyling a screen, section, or component from a design, in English or Indonesian ("slicing", "UI", "tampilan", "match the Figma", "sesuai desain"). Changes layout, styles, copy, and assets only, and keeps business logic exactly as it was. Use with mode-plan, which handles the plan and approval.
---

# Slicing: UI only

The screen must match the design, and everything behind it must behave exactly as before.

## What you may change

- Screens, sections, components, styles, and assets.
- In a file that mixes UI and logic: only the markup, the styles, and purely visual state, such as whether a sheet is open.
- Values that existing hooks or props already return, such as a loading or error flag, may be read. The hooks themselves stay unchanged.

## What you must not change

Code that fetches, computes, validates, or stores data, or that decides navigation: API calls, data hooks, query keys, stores, mappers, DTOs, presenters, validation, price or date logic, route targets and params, auth, and payment. If the project lists its own forbidden folders, those apply too.

## Steps

1. Open the design. If the link cannot be opened, ask for a screenshot; never guess the design.
2. Read the project's design tokens and shared components, such as the Tailwind config, the theme, or the design system docs. Use only tokens and classes that exist.
3. Reuse an existing component before creating one. Before changing a shared component, list every screen that uses it in the plan.
4. Keep every existing state: loading, empty, error, partial data, and offline. Do not drop one because the design omits it.
5. New UI takes data through typed props. Sample data for a section with no real data yet goes in a fixtures file and renders only in development builds.
6. Write user-facing text, alerts, and accessibility labels in the app's language.
7. Make every action reachable with a screen reader, with a label, a role, and a touch target of about 44 to 48 points.
8. If the design needs a new field, endpoint, or logic change, stop at the UI boundary and list it as Integration work.

## Before the hand-off

- `git diff --stat` shows no forbidden file.
- Each existing handler, hook call, and condition is still in place.
- "Cek manual" names the screen to open and each state to look at, including error and empty.
- "Di luar plan" lists the Integration work the design needs.
