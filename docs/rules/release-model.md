<!-- agent-rules:synced from agent-rules@3.1.0+2 (1ab8493) sha256:2f136c3fd1b7. Edit agent-rules/docs/rules/release-model.md, then run `make rules`; local edits here are not kept. -->
## Release Model

Every repo picks one release model in `docs/project/settings.md` (see [project-settings.md](project-settings.md)): how changes reach main, when CI runs, and how a release is cut and deployed. If the setting is missing, or agent-rules has just been added to the repo, ask the user which model they prefer and record it, using `trunk` until they answer. Otherwise change the setting only when the user asks.

| | 1. `trunk` (default) | 2. `pull-requests` | 3. `continuous` |
| --- | --- | --- | --- |
| Where work lands | Commits go straight to main | Feature branches, merged through pull requests | Commits go straight to main |
| CI runs on | Release branches and release tags | Pull requests that are ready for review, and release tags | Every push to main |
| CI on main pushes | No | No | Yes: test, build and deploy |
| Release | After each change, ask the user to release; then cut a release branch, CI passes, bump, tag, deploy | Once CI passes, ask the user to release; releasing merges the branch, then bump, tag, deploy | None: every commit on main ships |

`trunk` and `pull-requests` version releases with semver (`vX.Y.Z` tags; see [versioning.md](versioning.md)), and only the flow around a release differs; `continuous` has no releases (see below). All three share the rules in [conventions.md](conventions.md) (rebase merges, deleting merged branches, when to commit), [versioning.md](versioning.md) (which part to bump; the version is bumped and tagged only by `make release`), and [deployment.md](deployment.md) (deploy only a commit whose checks passed). Backlog tasks keep the branch workflow in [backlog-mode.md](backlog-mode.md) in every model. With [prototyping mode](prototyping-mode.md) on, ordinary changes go straight to main in every model, and native apps keep the CI rules in [native.md](native.md) (CI on release tags only, tests only), which take precedence over the CI triggers below.

### 1. Trunk-based with tagged releases (`trunk`)

- **No feature branches, no pull requests.** Each commit goes to main. Run the tests locally (`make test`) before every push, and never push a commit whose tests fail, since main has no CI to catch it.
- **Main doesn't run CI.** Workflows don't trigger on pushes to main or on pull requests. They trigger on release branches and release tags:

  ```yaml
  on:
    push:
      branches: ['release/**']
      tags: ['v*']
  ```

- **Ask to release after a change.** Once a change is committed and pushed to main, ask the user whether to release it. Don't release without their yes; if they say no, the change waits on main for the next release.
- **Cutting a release.** When the user says to release:
  1. Create `release/<next semver>` (e.g. `release/1.4.0`) from up-to-date `origin/main` and push it. CI runs on it.
  2. If CI fails, commit fixes to the release branch until it passes.
  3. Once CI passes, run `make release` (or the project's release command) on the release branch: it bumps the version, commits it, and pushes the `v*` tag.
  4. The tag runs the tests again and then deploys that exact commit.
  5. Wait for the deploy to finish and verify it (see [deployment.md](deployment.md)). If it fails, or production shows a problem, fix it on the release branch and release again as a patch.
- **Bringing the release back to main.** When the release is done, fast-forward main to the release branch if main hasn't moved; otherwise cherry-pick the release branch's commits (fixes and the release commit) onto main in order. Never merge-commit or force-push main. Then delete the release branch on `origin` and locally; the tag keeps the release.

### 2. Pull requests for features (`pull-requests`)

- **Feature branches.** Each feature or fix gets its own branch from up-to-date `origin/main`, pushed and opened as a pull request.
- **CI runs only when a pull request is ready.** Open work-in-progress as a **draft** pull request; drafts don't run CI. Marking it "Ready for review" runs CI, and every later push to a ready pull request runs it again. Converting it back to draft stops new runs. Don't trigger on pushes to feature branches or on pushes to main:

  ```yaml
  on:
    pull_request:
      types: [opened, synchronize, reopened, ready_for_review]
    push:
      tags: ['v*']

  jobs:
    test:
      if: github.event_name == 'push' || github.event.pull_request.draft == false
  ```

  `ready_for_review` isn't one of the default `pull_request` types, so list it. GitHub won't merge a draft pull request, so a skipped draft run never lets unchecked code in.
- **Ask to release once CI passes.** When the pull request is ready and CI passes, ask the user to release it. Releasing is what merges the branch: don't merge before the user says to release.
- **Releasing merges, then tags.** When the user says to release: rebase the branch onto the latest `origin/main`, let CI pass, rebase merge it and delete the branch (see [conventions.md](conventions.md)), then run `make release` (or the project's release command) on up-to-date main: it bumps the version, commits it, and pushes the `v*` tag. The tag runs the tests and then deploys that exact commit. Wait for the deploy to finish and verify it. If it fails, or production shows a problem, fix it in a new pull request and release again as a patch.

### 3. Continuous deployment (`continuous`)

The noisy option: every commit to main is tested, built and deployed, and nobody maintains releases.

- **No feature branches, no pull requests.** Each commit goes to main. Run the tests locally (`make test`) before every push.
- **Every push to main deploys.** Workflows trigger on pushes to main; the deploy job depends on the test and build jobs and deploys that exact commit:

  ```yaml
  on:
    push:
      branches: [main]
  ```

- **Pushing main is a production deploy.** So push main only when the user asks (or with [prototyping mode](prototyping-mode.md) on, which authorizes it), and after each push wait for the deploy to finish and verify it (see [deployment.md](deployment.md)). If it fails, or production shows a problem, fix it with a new commit on main, which deploys again.
- **No releases.** No release branches, no `v*` tags and no `make release`. A deploy is identified by its commit SHA (tag images and artifacts with it). If the project has a `VERSION` file, leave it alone unless the user asks to bump it; then follow [versioning.md](versioning.md) (semver).
- **Feature flags for unfinished work.** Since every commit ships, work that isn't ready for users can go out hidden behind a feature flag (trunk-based with feature flags). Use the project's existing flag mechanism; adding a flag service is new infrastructure, so ask first. Remove a flag and its dead branch once the feature is fully on.
- **Serialized deploys.** Pushes arrive faster than deploys finish, so serialize them (see [deployment.md](deployment.md)): a newer push waits for the running deploy rather than interrupting it.

### Models we don't offer

Other common models, and why they aren't options here. Don't set a repo up with one of them; if the user asks for one, point out the closest model above.

- **GitHub Flow** (short-lived feature branches and pull requests, and main deploys on every merge): it's `pull-requests` and `continuous` combined. Use `pull-requests` when work needs review, or `continuous` when it doesn't.
- **Git Flow** (long-lived `develop` and `main` branches, plus feature, release and hotfix branches): built for boxed software with several versions in support. The extra long-lived branches add merges and drift without helping apps that ship one version.
- **Environment branches / GitLab Flow** (merging into `staging` or `production` deploys there): an environment isn't a line of development, it's a point in time: whatever is deployed there. That's a tag, not a branch. Deploy a tag (or commit) to each environment and promote the same tested tag from one to the next; never keep a branch per environment.

### Applying a model to a repo

When a repo's workflows don't match its release model (including a repo that has just adopted the `trunk` default), list the differences and ask before changing the CI triggers. Once agreed, update the workflows and the project's deployment doc together.
