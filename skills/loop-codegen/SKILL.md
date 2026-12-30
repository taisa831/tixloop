---
name: loop-codegen
description: The implementation stage of the tixloop development loop. Use when asked to run tixloop's codegen stage, from a scheduled task or locally. Handles tickets (GitHub Issues or Linear) labeled queue:codegen and opens GitHub pull requests.
argument-hint: "[local] [round=<n>] [user=<name>]"
---

# Implementation (Codegen)

Implement each ticket according to what was agreed in its comments, make the checks pass, and open the pull request.

Labels: `queue:codegen` -> `in-progress:codegen` -> `queue:ai-review`, or `blocked:failed-codegen` if the checks cannot be made to pass, or `needs:human-decision` if something is missing

Read [common.md](../../references/common.md) first.

## Steps

For each ticket, picked up as section 7 of the common rules describes:

### 1. Lock the ticket

### 2. Read the agreed spec

- Read the title, the description and all comments. A person's decision comes first, then the recommendations of the grill-me stage, then the description. The "Trust" section of the ticket platform says when the description does not count.
- **If the work depends on something only a person can do** and the ticket does not show that it is done, do not implement. Write in the ticket what is missing, replace `in-progress:codegen` with `needs:human-decision`, and go on to the next ticket. Do not use `blocked:failed-codegen` for this: that label means the code failed its checks.
- **Decide the number of pull requests** from the "PR Plan". If there is none, or if there are several, follow [stacked-prs.md](../../references/stacked-prs.md). For a stack, repeat steps 4 to 6 for each pull request, from the bottom up.
- **If the ticket already has an open pull request** from an earlier run, continue on its branch instead of opening a second one.

### 3. Prepare a clean branch

- **Cloud mode:** check that the working tree is clean, `git fetch origin`, then `git checkout --no-track -b <branch> origin/<base_branch>`. To continue an open pull request, use `git checkout -B <PR branch> origin/<PR branch>`.
- **Local mode:** create a worktree as section 3 of [local-mode.md](../../references/local-mode.md) describes, and do everything below inside it.
- **Branch name:** `<branch_prefix><ISSUE-ID>-<short-summary>`. Always push with the full target, in cloud mode too: `git push origin HEAD:refs/heads/<branch>`.

### 4. Implement

- Write the code and its tests. Follow the repository's own conventions.
- Stay within the ticket. For a problem outside it, follow [follow-up-issues.md](../../references/follow-up-issues.md).

### 5. Check

- Run `checks`. If something fails, find the cause and fix it, up to 3 times. Do not skip, delete or weaken a test to make it pass.
- **If it still fails:** comment on the ticket with the cause and a short extract of the log, and replace `in-progress:codegen` with `blocked:failed-codegen`. In cloud mode, discard the changes with `git reset --hard` and `git clean -fd` so that they do not leak into the next ticket. In local mode, keep the worktree and report its path. Go on to the next ticket.

### 6. Open the pull request

- Commit, push, and open a pull request against `base_branch`. Follow the repository's pull request template. In local mode, use a skill for creating pull requests if there is one.
- Write the body as [pr-writing.md](../../references/pr-writing.md) describes. Include `Closes <TICKET-REF>`. In a stack, only the top one closes the ticket.
- If `bot_review.enabled` is true, end the body with `bot_review.request`.

### 7. Release and hand off

- Post the pull request URL in a comment on the ticket. The later stages find the pull request through it.
- Replace `in-progress:codegen` with `queue:ai-review` and hand off to `REVIEW` (local: `tixloop:loop-review`).
- Local mode: remove the worktree.

## Final report

- **Pull requests opened:** ticket and URL, in order for a stack
- **Follow-up issues:** links, if any
- **Blocked:** ticket and reason
- **Waiting for a person:** ticket and what is missing
