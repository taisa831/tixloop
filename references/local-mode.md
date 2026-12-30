# Local mode

By default the stages run as Claude Code scheduled tasks in the cloud and start each other through API triggers. In local mode you run the same skills in Claude Code on your own machine, and the next stage runs in the same session.

## 1. Arguments

`local [round=<n>] [user=<name>]`, for example `/tixloop:loop-codegen local`.

The assignee is the first of these that is set:

1. The argument `user=<name>`
2. The environment variable `TIXLOOP_USER`
3. The user you are logged in as on the ticket platform. This is only safe locally, where the login is your own

Write one line in your first report that says who it is and where it came from. If none is set, report that and stop.

`TIXLOOP_*_URL` and `TIXLOOP_*_TOKEN` are not needed.

## 2. Handoff

- Finish all your tickets first. Then call the next stage **once** with the Skill tool, not once per ticket.
- Only call it if this run gave at least one ticket that stage's `queue:*` label.
- Pass `local round=<n+1> user=<name>`. A missing `round` means 1. Always pass `user`, so that the next stage picks the same person.
- If the next round would be above 10, do not call it. Report the tickets that still have a `queue:*` label and stop. This ends a review and fix cycle that does not converge.
- Order: `grill-me-auto -> codegen -> review -> (fix <-> review) / verify`. A `needs:*` or `blocked:*` label ends the chain for that ticket.
- If a ticket goes back to a `queue:*` label because something outside the code was not ready, such as slow CI, Docker or a port in use, nothing runs it again by itself. End the report with the command to run, for example `/tixloop:loop-verify local`.
- The next stage picks up **every** ticket of the assignee with its label, including ones from before this run.

## 3. Worktrees

`loop-codegen`, `loop-fix` and `loop-verify` do all their work in a separate worktree, one per ticket. Never switch branches, reset or edit files in the user's own working tree.

- **Path:** `../tixloop-<repo>-<ISSUE-ID>`, next to the clone. `<repo>` is the repository name without the owner. It keeps clones of different repositories in the same folder apart, because their issue numbers overlap.
- **codegen, new branch:** `git fetch origin`, then `git worktree add --no-track -b <branch> ../tixloop-<repo>-<ISSUE-ID> origin/<base_branch>`. Without `--no-track`, a plain `git push` could go to the base branch.
- **codegen, continuing an open pull request:** the same as fix.
- **fix:** `git fetch origin`, then `git worktree add --detach ../tixloop-<repo>-<ISSUE-ID> origin/<PR branch>`. Push with `git push origin HEAD:<PR branch>`. Stay detached: a local branch with the same name may hold commits that the user has not pushed.
- **verify:** uses Claude Code's own worktree tools, so that ignored files such as `.env` are copied. See that skill.

**Leftover worktrees.** An earlier stage may have left one at the same path. Look for it with `git worktree list`, then run `git -C <path> status --porcelain`. If the output is empty, and every commit in it is on the remote (`git -C <path> log HEAD --not --remotes` prints nothing), remove it with `git worktree remove` and create it again. Otherwise stop work on this ticket and report the path.

**If creating a worktree fails,** do not use `--force`. Report the reason, put the original `queue:*` label back, and go on to the next ticket.

**Cleaning up.** On success, run `git worktree remove ../tixloop-<repo>-<ISSUE-ID>`. If codegen created local branches for this ticket and they are fully pushed, delete them too (`git branch -D <branch>`), or a later run cannot use the names. If removing fails, report the path and the reason. If the ticket failed, keep the worktree for inspection and report its path. Say that the user has to remove the worktree and its branch before they queue the ticket again, and give the two commands.
