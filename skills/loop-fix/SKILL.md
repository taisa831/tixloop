---
name: loop-fix
description: The fix stage of the tixloop development loop. Use when asked to run tixloop's fix stage, from a scheduled task or locally. Handles tickets (GitHub Issues or Linear) labeled queue:fix by resolving review findings and failed verification on their pull requests.
argument-hint: "[local] [round=<n>] [user=<name>]"
---

# Fix

Resolve the review findings and verification failures on each ticket's pull requests, then send them back to review.

Labels: `queue:fix` -> `in-progress:fix` -> `queue:ai-review`, or `needs:human-review` if a person has to decide, or `blocked:needs-human` if you are stuck

Read [common.md](../../references/common.md) first.

## Steps

For each ticket, picked up as section 7 of the common rules describes:

### 1. Lock the ticket and find its pull requests

If there is more than one, follow [stacked-prs.md](../../references/stacked-prs.md): fix from the bottom up and merge upwards. If there is none, comment on the ticket, set `blocked:needs-human`, and go on.

### 2. Check out the code

- **Cloud mode:** check that the working tree is clean, `git fetch origin`, then `git checkout -B <PR branch> origin/<PR branch>`.
- **Local mode:** create a detached worktree as section 3 of [local-mode.md](../../references/local-mode.md) describes, and do everything below inside it. For a stack, start with the lowest branch that has a finding.

### 3. Collect the feedback

- The agreed spec, and the reason the ticket was sent back
- The latest "AI Review Summary" and "Verification" comments
- Unresolved inline comments, with the replies to them
- The log of any failed CI check
- If `bot_review.enabled` is true and the bot has not reviewed at all: wait for it, as "Waiting" in [github-api.md](../../references/github-api.md) describes, for `bot_review.wait_minutes` at most and once per stack. If it does not come, carry on and mention it in the report.

Compare the feedback with the agreed spec. If a finding contradicts the spec, or two people disagree, it is a decision for a person.

### 4. Fix

- Resolve the findings, and add or change tests that would have caught them. Do not change anything else.
- Decide for each nit whether it is worth doing. If not, reply to it with the reason.
- For anything you leave to a separate issue, follow [follow-up-issues.md](../../references/follow-up-issues.md) first. Do the same if an earlier comment promises a separate issue but does not link one.

### 5. Check

- Run `checks`. If something fails, fix the cause, up to 3 times. Do not skip, delete or weaken a test to make it pass.
- **If you cannot resolve it:** explain in the pull request and in the ticket what blocks you, and set `blocked:needs-human`. In cloud mode, clean the working tree with `git reset --hard` and `git clean -fd`. In local mode, keep the worktree and report its path. Go on to the next ticket.

### 6. Push and report

- Commit with a message that says what was fixed, and push with `git push origin HEAD:refs/heads/<PR branch>`. Never force-push.
- Remove the GitHub label `verified` from every pull request you pushed to: the new commits have not been verified.
- Reply to each inline comment you handled with a link to the commit and one sentence on what changed.
- When you reply to a person, say that the reply comes from Claude.
- Post the report in the format below on the pull request, as [pr-writing.md](../../references/pr-writing.md) describes. In a stack, post it on each pull request that had findings.
- If `bot_review.enabled` is true and `bot_review.request` is not empty, post the request as a separate comment on each pull request you pushed to, so that the bot looks at the new commits.

### 7. Release and hand off

- **Done:** set `queue:ai-review` and hand off to `REVIEW` (local: `tixloop:loop-review`).
- **A person has to decide something:** set `needs:human-review`. No handoff.
- Local mode: remove the worktree once everything is pushed.

At the end, list each ticket with its pull requests and new label.

## Report format

"Follow-up issues" includes the ones that the review stage created.

```markdown
## Review Feedback Applied

**Fixed: (n) / Won't fix: (n) / Follow-up issues: (n)** - (what was fixed, in one sentence)

**For the human reviewer**
- (judgment calls you made, two at most)

**Follow-up issues:** (links, if any)

<details><summary>Details</summary>

- (one line per finding: the finding -> the commit, or why it was not fixed)
- Checks: (the commands you ran and their results)

</details>
```
