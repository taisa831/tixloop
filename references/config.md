# `.tixloop.yml`

An optional file at the root of the repository you develop in. It takes effect once it is on the default branch. [examples/tixloop.yml](../examples/tixloop.yml) is a filled-in example.

| Key | Default | Meaning |
| --- | --- | --- |
| `base_branch` | The repository's default branch | The branch that new work starts from and pull requests target |
| `branch_prefix` | `feature/` | Prefix for new branches |
| `language` | `English` | Language for comments and pull request text |
| `tickets.platform` | `github` | Where the tickets are: `github` for the issues of this repository, or `linear` |
| `tickets.team`, `tickets.project` | None | Linear only: take tickets from this team or project only. Set one of them if the assignee has Linear tickets for more than one repository |
| `checks` | Worked out from the repository | Commands that must pass before a push: lint, type check, tests |
| `bot_review.enabled` | `false` | Whether to ask for and wait for a review bot |
| `bot_review.login` | `claude[bot]` | GitHub login of the bot |
| `bot_review.request` | `@claude review this pull request` | Text added to the end of the pull request body. Set it to an empty string if the bot starts by itself |
| `bot_review.wait_minutes` | `10` | Longest time to wait for the bot |
| `max_fix_rounds` | `5` | After this many fix rounds without a person stepping in, review stops and asks for one |
| `ci_wait_minutes` | `15` | Longest time that verify waits for running CI checks |
| `verify` | None | How to run the app for real. Without it, only CI is checked |

If `checks` is missing, look in `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, the CI workflows and the package scripts, in that order. If you find no way to check the code, say so in the pull request instead of claiming that it was tested.

## `verify`

| Key | Meaning |
| --- | --- |
| `docker` | `true` if the commands need a Docker daemon |
| `env_files` | Files that git ignores but the app needs, such as `.env`. In local mode, they must also be listed in `.worktreeinclude` |
| `prepare_cloud` | Command run before `start`, in cloud mode only. Usually creates the env files from a template |
| `start` | Starts the app. It must return once the app is ready |
| `start_cloud` | Used instead of `start` in cloud mode, if the cloud needs other flags |
| `seed` | Loads sample data. It must only write to a database that `start` brought up |
| `stop` | Stops everything that `start` started. Required if `start` is set |
| `areas` | List of areas, each with `name`, `paths` (globs), `how` (what to do, in plain words) and optionally `requires_env` (variables that must be set) |
| `never` | Things that must not be done, in plain words |

In local mode, the commands run with `COMPOSE_PROJECT_NAME` set to a name of their own, so that Docker Compose does not touch the stack you develop with. Do not override it with `-p`. A fixed `container_name` or host port still clashes with a running stack: stop yours first, or make them configurable.

Do not put secrets in this file. Use environment variables, and name them in `requires_env`.
