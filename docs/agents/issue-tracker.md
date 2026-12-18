# Issue tracker: Local Markdown

Issues and specs live under `.scratch/<feature>/` in this project.

- Spec: `spec.md` in the feature directory.
- Issues: one numbered file per issue at `issues/NN-<slug>.md`.
- Triage: a `Status:` field using the labels in `triage-labels.md`.
- Comments: append under `## Comments`; preserve existing conversation history.
- Publishing/fetching an issue means writing/reading that local file.

## Wayfinding operations

- Map: `.scratch/<effort>/map.md`; one child file per ticket under `issues/`.
- Ticket fields: `Type:` (`research`, `prototype`, `grilling`, `task`),
  `Status:` (`open`, `claimed`, `resolved`), and `Blocked by: NN, NN`.
- Frontier: open, unclaimed tickets whose blockers are all resolved; lowest
  number first unless the user chooses a named ticket.
- Claim: write `Status: claimed` and the agent name before beginning.
- Resolve: append an `## Answer`, mark resolved, and add a named link/gist to
  the map's Decisions-so-far index. Refer to tickets by title, not bare number.
