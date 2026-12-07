# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues in
**`MattGyverLee/flexicon`**. Use the `gh` CLI for all operations.

**Always pass `--repo MattGyverLee/flexicon`.** This clone has a second remote,
`upstream` (`cdfarrow/flexlibs`, the fork parent), and with no default set `gh`
prefers it. Its issue numbers top out near #17, so every issue this project
cites returns "Could not resolve to an issue" there (see `CLAUDE.md`, "Confirm
which repo `gh` is talking to").

## Conventions

- **Create an issue**: `gh issue create --repo MattGyverLee/flexicon --title "..." --body-file <file>`. Write multi-line bodies to a file first.
- **Read an issue**: `gh issue view <number> --repo MattGyverLee/flexicon --json number,title,body,labels,comments`.
- **List issues**: `gh issue list --repo MattGyverLee/flexicon --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Make an issue a sub-issue of a parent**: the installed `gh` (2.89) predates `--parent`, so use `gh api --method POST repos/MattGyverLee/flexicon/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>` (database id, as in **Blocking** below). Without sub-issues, put `Part of #<parent>` at the top of the child body.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. With `gh` 2.89, add an edge with `gh api --method POST repos/MattGyverLee/flexicon/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric **database id** (`gh api repos/MattGyverLee/flexicon/issues/<n> --jq .id`, _not_ the `#number` or `node_id`). Also put a `Blocked by: #<n>, #<n>` line in the child body, so the edge is readable without the API. A ticket is unblocked when every blocker is closed.
- **Count open blockers**: `gh api repos/MattGyverLee/flexicon/issues/<n> --jq .issue_dependencies_summary.blocked_by` (open blockers only; 0 means startable).
- **Comment on an issue**: `gh issue comment <number> --repo MattGyverLee/flexicon --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --repo MattGyverLee/flexicon --add-label "..."` / `--remove-label "..."`
- **Close**: post the explanation with `gh issue comment`, then `gh issue close <number> --repo MattGyverLee/flexicon`. On an already-closed issue, `gh issue close --comment` drops the comment and still exits 0.

Bug issues also carry exactly one priority label, `P0`–`P3`, applied at
creation (`CLAUDE.md`, "Every bug issue carries exactly one priority label").

Commit messages must not put close/fix/resolve before an issue number unless
the commit really resolves it; the `commit-msg` hook in `.githooks/` enforces
this (`CLAUDE.md`, "NEVER write close/fix/resolve immediately before an issue
number").

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

## When a skill says "publish to the issue tracker"

Create a GitHub issue in `MattGyverLee/flexicon`.

## When a skill says "fetch the relevant ticket"

Read it as in **Read an issue** above.
