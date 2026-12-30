---
name: loop-verify
description: The verification stage of the tixloop development loop. Use when asked to run tixloop's verify stage, from a scheduled task or locally. Handles tickets (GitHub Issues or Linear) labeled queue:verify by checking CI and running the app.
argument-hint: "[local] [round=<n>] [user=<name>]"
---

# Verification

Check CI, run the app with the change in it, and report what was really confirmed.

Labels: `queue:verify` -> `in-progress:verify` -> `needs:human-review` if it passes, `queue:fix` if it fails. `blocked:verify-environment` means the environment is broken, `blocked:verify-failed` means three failures in a row.

Read [common.md](../../references/common.md) first, and the `verify` section of [config.md](../../references/config.md).

## Before the first ticket

Only if `verify.docker` is true, and only once you know that there is a ticket to process:

- **Cloud mode:** start the Docker daemon if it is not running.

  ```bash
  if ! docker info >/dev/null 2>&1; then
    dockerd >/var/log/dockerd.log 2>&1 &
    for _ in $(seq 1 30); do docker info >/dev/null 2>&1 && break; sleep 1; done
  fi
  docker info >/dev/null
  ```

  If it does not start, set `blocked:verify-environment` on the first ticket with the reason, leave the others in the queue, and stop.

- **Local mode:** never start the daemon. If `docker info` fails, ask the user to start Docker and run the skill again, and stop. The tickets keep their labels.

## Steps

For each ticket, picked up as section 7 of the common rules describes:

### 1. Lock the ticket and find its pull requests

For more than one, follow [stacked-prs.md](../../references/stacked-prs.md): CI on all of them, the app once on the top branch. If there is none, comment on the ticket, set `needs:human-review`, and go on.

### 2. Wait for CI

Look at the CI results of the latest commit, as [github-api.md](../../references/github-api.md) describes. If checks are still running, wait for them, as "Waiting" in [github-api.md](../../references/github-api.md) describes, for `ci_wait_minutes` at most. If they are still not done, put `queue:verify` back and go on to the next ticket. In cloud mode the next scheduled run looks again. In local mode, tell the user which command to run once CI is done.

If the repository has no CI at all, say so in the comment. That is "Not verified", not a pass.

### 3. Run the app

**If there is no `verify.start`,** skip this step and record the runtime as "Not verified: no `verify` settings in `.tixloop.yml`". Do not guess how to start the app. The same goes if the change cannot affect behavior, such as documentation or tests only: CI is enough, and nothing is "Not verified".

1. Check out the pull request's branch.
   - **Cloud mode:** make sure the working tree is clean, `git fetch origin`, `git checkout --detach origin/<PR branch>`, then run `prepare_cloud`.
   - **Local mode:** see "Local mode" below.
2. Run `start` (in cloud mode `start_cloud`, if set), then `seed`.
3. Find every entry in `areas` whose `paths` match the diff, and do what its `how` says. For changed behavior that no area covers, work out from the code how to exercise it: one normal case, and at least one error case that the change affects.
4. Look beyond the response: check the side effects, such as database rows, and the logs.
5. Record each area as **Passed**, **Failed** or **Not verified**.
6. Once you have run `start`, **always** run `stop` and end anything else you started, whatever the result. Never stop something that this run did not start.

Rules:

- An area whose `requires_env` is not set is "Not verified". Test whether a variable is set without printing it. Run the automated tests for that area and mention the result.
- Respect `never`. Do not connect to production or shared environments, and do not use a paid service unless an area's `how` asks for it. What cannot be checked without that is "Not verified".
- Never write "Passed" for something you did not check.

**If the environment fails** and you could not exercise anything (an image cannot be pulled, a port is taken, `start` or `seed` breaks for a reason that has nothing to do with the change), it is not a code failure. Do not count it as one. Run `stop`, and write the reason on the pull request. In cloud mode set `blocked:verify-environment`, in local mode put `queue:verify` back and tell the user what to fix and which command to run again. If `start` or `seed` breaks **because of** the change, that is a failure.

### 4. Release and hand off

**Not verified:** nothing failed, but nothing was confirmed either: there is no CI, and no area passed. Post the "passed" comment with the heading `## Verification: Not verified`, set `needs:human-review`, and do not add `verified`. No handoff.

**Passed:** nothing failed, and CI or at least one area passed. "Not verified" is not a failure, but must be visible.

- Post the "passed" comment and set `needs:human-review`. No handoff.
- Add the GitHub label `verified` to the pull request only if nothing is "Not verified". Otherwise remove it if it is there from an earlier run.

**Failed:** a check or an area failed.

- Get the error message, the stack trace and the test name (from the log of the check, or the endpoint and its log).
- Post the "failed" comment and remove `verified` if it is there.
- Count the failures in a row: the comments with the heading "Verification: Failed", including this one and hidden ones, since the last "Verification: Passed" comment or the last comment by a person, as section 6 of the common rules defines it.
- **Three or more:** set `blocked:verify-failed`. No handoff. Say in the comment that a comment on the pull request followed by the label `queue:fix` lets the loop continue.
- **Fewer:** set `queue:fix` and hand off to `FIX` (local: `tixloop:loop-fix`).

At the end, list each ticket with its pull requests, result and new label.

## Comment formats

Follow [pr-writing.md](../../references/pr-writing.md), and hide your earlier verification comments, both passed and failed.

If anything is "Not verified", the first heading is `## Verification: Passed (with gaps)`.

```markdown
## Verification: Passed
- **Commit:** `(sha)` / **CI:** (passed, or the checks that did not run)

| Area | Result | What was checked |
| --- | --- | --- |
| (area) | (Passed / Not verified) | (one sentence. If not verified: why, and how a person can check it) |

<details><summary>Details</summary>

(the requests you sent and the important parts of the responses)

</details>
```

```markdown
## Verification: Failed
- **Commit:** `(sha)`
- **Failure:** `(check or area)`: (short error message)
- **Next:** (back to the fix stage, or: a person has to look, after three failures in a row)

<details><summary>Details</summary>

(the relevant part of the log, and the same table as above)

</details>
```

## Local mode

Use Claude Code's worktree tools instead of `git worktree add`, because they copy the ignored files listed in `.worktreeinclude`, such as `.env`. This instruction is the explicit request that EnterWorktree needs.

1. Note the current branch (`git branch --show-current`) or, if there is none, the commit. If `git rev-parse --git-dir` contains `/worktrees/`, you are already in a worktree, for example through `claude -w`. If it is clean, use it, and do not remove it afterwards. If it is not clean, stop and report that.
2. Otherwise, call EnterWorktree with the name `tixloop-<ISSUE-ID>`, and note the name of the new branch it is on. If one with that name is left over, apply the rule for leftover worktrees in [local-mode.md](../../references/local-mode.md) first.
3. `git fetch origin`, then `git checkout --detach origin/<PR branch>`.
4. Check that each file in `env_files` exists, by listing names only and without reading the contents. If one is missing, treat it as a failed environment and tell the user to list it in `.worktreeinclude` at the root of the repository.
5. Do not run `prepare_cloud`, and use `start` rather than `start_cloud`.
6. Run `start`, `seed`, `stop` and every other command of the verification with `COMPOSE_PROJECT_NAME=tixloop-<repo>-<issue-id>` in its environment, in lower case and with every character other than letters, digits, `-` and `_` replaced by `-`. `<repo>` is the repository name without the owner. This variable takes priority over `name:` in the compose file and over `.env`, so the user's own stack is not touched. If `docker compose ls` already shows that project, a run is still active or was interrupted: treat it as a failed environment, and give the user the command to stop it.
7. Before `seed`, check from the settings, without printing secrets, that it writes to a database that `start` brought up. If you cannot tell, or it does not, skip `seed` and record what depends on it as "Not verified".

If a port or a container name is already in use, that is a failed environment. Do not stop whatever is using it.

When the ticket is done, run `stop` in the worktree, then go back to the branch you noted (`git checkout <branch>`, or `git checkout --detach <commit>` if there was none). Otherwise the pull request's commits count as unsaved work and the removal is refused. In a worktree you did not create, stop here. In one you created, call ExitWorktree with `action: "remove"`, or with `action: "keep"` if the verification failed, and report the path. If removal is refused because of changes, keep the worktree. Do not pass `discard_changes`.
