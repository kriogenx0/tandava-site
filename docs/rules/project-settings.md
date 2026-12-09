<!-- agent-rules:synced from agent-rules@3.1.0+2 (1ab8493) sha256:f1bf40eb6c2e. Edit agent-rules/docs/rules/project-settings.md, then run `make rules`; local edits here are not kept. -->
## Project Settings

Every repo keeps a short settings file at `docs/project/settings.md`, in this shape (the agent-rules repo keeps a copy in `templates/settings.md`). Read it before anything else; the shared rules depend on it.

```markdown
## Project Settings

- **Platforms:** frontend, backend
- **Release model:** trunk
- **Prototyping mode:** off
```

### Platforms

One or more of:

- `frontend`: UI that runs in a browser, whether a SPA or pages rendered by the server.
- `backend`: a server or API, including one that renders pages.
- `mac`: a native macOS app.
- `iOS`: a native iOS app.
- `audio-plugin`: an audio plugin (effect or instrument) and any host app that tests it. Listed alongside the platform it runs on, such as `mac`.
- `marketing-site`: a public site that sells or explains a product, app or company. Listed alongside `frontend` when the same repo holds the app too.
- `game`: a game. Listed alongside the platform it runs on, such as `frontend`, `mac` or `iOS`.

Apply only the rules for the listed platforms: [backend.md](backend.md) for `backend`, [frontend.md](frontend.md) and [design-principles.md](design-principles.md) for `frontend`, and [native.md](native.md) plus the platform's own conventions (and the design principles, where they make sense natively) for `mac` and `iOS`, [audio-plugins.md](audio-plugins.md) for `audio-plugin`, and [marketing-sites.md](marketing-sites.md) plus the code standards in [frontend.md](frontend.md) for `marketing-site` (marketing pages are exempt from the design principles), and [games.md](games.md) for `game`. Platforms not listed are out of scope here; for example, don't add a backend to a `frontend`-only repo, and don't assume an iOS app lives in a `frontend` repo.

### Release model

`trunk`, `pull-requests` or `continuous` (default `trunk`). How changes reach main, when CI runs, and how releases are cut and deployed; see [release-model.md](release-model.md). When agent-rules is added to a repo, or the line is missing, ask the user which one they prefer (see below). Otherwise change the file only when the user asks.

### Prototyping mode

`on` or `off` (default `off`). When `on`, [prototyping-mode.md](prototyping-mode.md) applies for every session in the repo: ordinary changes go directly to main without PRs; backlog tasks use branches, automatically merging completed tasks while keeping incomplete work on its branch. The user can also switch it on or off for one session by saying so; that overrides the file for that session only. Change the file only when the user asks.

### When agent-rules is added to a repo

Do this when the rules are installed into a repo that has no `docs/project/settings.md` yet. Re-syncing a repo that already has one doesn't count. Before any other work:

1. Ask the user which release model they prefer (`trunk`, `pull-requests` or `continuous`, each with a one-line summary from [release-model.md](release-model.md)) and record the answer in `docs/project/settings.md`; the `trunk` the installer writes is only a placeholder. Ask the same whenever a repo's settings file has no `Release model` line. Until the user answers, use `trunk`.
2. Audit the existing code against every rule that applies to the repo's listed platforms, including the design principles for `frontend` (but not for marketing pages).
3. Fix every violation you find. Rules that can be checked objectively (sizes, durations, class names, make targets, file locations) must all be fixed; for judgment rules (such as minimal UI), fix what is clearly wrong.
4. Run the repo's tests and checks to confirm nothing broke.
5. Don't leave violations for later, and don't turn them into backlog tasks instead of fixing them.
6. If a fix needs a decision from the user, or would change more than about 20 files, stop, list what remains, and ask.

When an update to the rules adds or changes a requirement, audit only against the changed rules.
