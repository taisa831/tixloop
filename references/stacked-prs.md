# Stacked pull requests

How to split one ticket into several pull requests. Each one is based on the branch of the one below it. One run builds the whole stack and hands it over together. The ticket still has a single loop label. If a ticket has one pull request, ignore this file.

## 1. Whether to split (grill-me, grill-me-auto, codegen)

Split only if both are true:

- There are at least two parts that can be reviewed separately, for example schema, then logic, then API.
- When they are merged from the bottom up, the tests pass and nothing breaks at any point.

Use four pull requests at most. The grill-me stages write the split under "PR Plan" and codegen follows it. A person's comment overrides the plan. If there is no plan, codegen decides with the two conditions above.

## 2. Building (codegen)

Work from the bottom up. Implement, check, push and open one pull request before you start the next.

- **Branches:** `<branch_prefix><ISSUE-ID>-1-<summary>`, `<branch_prefix><ISSUE-ID>-2-<summary>` and so on. The first starts from `base_branch`, each later one from the branch below it.
- **PR base:** `base_branch` for the first, the branch below for the others.
- **Title:** starts with the position, such as `[1/3]`.
- **Ticket link:** `Closes <ISSUE-ID>` in the top pull request only, and `Part of <ISSUE-ID>` in the others. Otherwise merging the first one would complete the ticket.
- **Stack list:** the first lines of every body, with the real `base_branch` instead of `main`. GitHub only changes the base of the next pull request when the merged branch is deleted. Otherwise the next one would be merged into the old branch and never reach `base_branch`. Once all of them exist, update every list with the real numbers.

  ```markdown
  **Stack:** 1. #101 Schema -> 2. #102 Logic (this PR) -> 3. #103 API
  Merge from the bottom up. After each merge, delete the merged branch and check that the next PR's base is now `main`.
  ```

- **Linear:** one comment with all the URLs in order. Set `queue:ai-review` once, after the last pull request is open.
- **If the checks fail for good partway through:** stop there and set `blocked:failed-codegen`. Keep the finished pull requests and write in Linear how far you got.
- **If the ticket already has open pull requests from an earlier run:** do not start over. Continue from the branch of the top one.

## 3. Finding the stack (review, fix, cloud-verify)

Collect every open pull request linked to the ticket and follow the bases (`gh pr view <number> --json number,baseRefName,headRefName,state`). The bottom one is the one whose base is not another pull request's branch.

## 4. Reviewing

- Go from the bottom up and post one summary per pull request. `gh pr diff` compares with the base, so it shows only that pull request's part.
- Do not report something as missing if a higher pull request adds it.
- Wait for the review bot once for the whole stack, not once per pull request.
- The ticket gets one result: `needs:human-review` if any pull request needs a person's decision, else `queue:fix` if any needs a change, else `queue:cloud-verify`.

## 5. Fixing

- Fix each finding on the branch of the pull request that added the code, from the bottom up.
- After you push to a branch, bring it into the one above with `git merge origin/<branch below>`, run the checks and push. Repeat up to the top. Do not rebase or force-push: that detaches review comments from the code.
- Resolve a conflict so that the intent of both pull requests survives. If the agreed spec does not say which side wins, run `git merge --abort` and set `blocked:needs-human`.
- If a lower pull request is already merged and the rest conflict with `base_branch`, merge `origin/<base_branch>` in the same way.
- Set `queue:ai-review` once, after every branch is pushed.

## 6. Verifying

- Choose the affected areas from the combined diff of the stack.
- Check CI on every pull request. A check that did not run because the base is not `base_branch` is not a failure. Name it in the comment.
- Run the app once, on the top branch, which contains everything below it.
- Always post the result on the top pull request, so that failures are counted in one place. If the cause is in a lower one, give its number.
- Put the `cloud-verified` label on all of them, and only if nothing is "Not verified".

## 7. Worktrees in local mode

Use one worktree per ticket and move between the branches inside it: `git checkout -b <next branch>` for codegen, `git checkout --detach origin/<branch>` for fix and cloud-verify.
