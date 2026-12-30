# Using GitHub

Use `gh api` with the REST API, in both modes. Claude Code's cloud sessions reject GitHub's GraphQL API, and with it `gh pr`, `gh issue` and `gh repo view`. They also only reach the repositories attached to the session. If `gh` is missing, use the built-in GitHub tools for the same operations.

`gh` fills in `{owner}` and `{repo}` from the git remote. If it cannot, take them from `git remote get-url origin`. Send text through a file (`-F body=@<file>`), so that the shell does not interpret it.

**Lists in cloud mode:** `--paginate` can stop after the first page there without an error. Leave it out, add `per_page=100` and `page=1`, `page=2` and so on to the request, and go on until a page has fewer than 100 entries. Count the entries before any `--jq` filter. This applies to every command with `--paginate` in these files.

| To do | Command |
| --- | --- |
| Default branch | `gh api "repos/{owner}/{repo}" --jq .default_branch` |
| List open pull requests | `gh api --paginate "repos/{owner}/{repo}/pulls?state=open"` |
| Read a pull request | `gh api "repos/{owner}/{repo}/pulls/<number>" --jq '{state, base: .base.ref, head: .head.ref, sha: .head.sha, fork: (.head.repo.full_name != .base.repo.full_name)}'` |
| Diff | `gh api "repos/{owner}/{repo}/pulls/<number>" -H "Accept: application/vnd.github.diff"` |
| Open a pull request | `gh api -X POST "repos/{owner}/{repo}/pulls" -f title=... -f head=<branch> -f base=<base> -F body=@<file>` |
| Change its body | `gh api -X PATCH "repos/{owner}/{repo}/pulls/<number>" -F body=@<file>` |
| Comments on the pull request | `gh api --paginate "repos/{owner}/{repo}/issues/<number>/comments"` |
| Add a comment | `gh api -X POST "repos/{owner}/{repo}/issues/<number>/comments" -F body=@<file>` |
| Reviews | `gh api --paginate "repos/{owner}/{repo}/pulls/<number>/reviews"` |
| Inline comments | `gh api --paginate "repos/{owner}/{repo}/pulls/<number>/comments"` |
| Add an inline comment | `gh api -X POST "repos/{owner}/{repo}/pulls/<number>/comments" -f commit_id=<sha> -f path=<file> -F line=<line> -f side=RIGHT -F body=@<file>` |
| Reply to an inline comment | `gh api -X POST "repos/{owner}/{repo}/pulls/<number>/comments/<comment ID>/replies" -F body=@<file>` |
| Add a label | `gh api -X POST "repos/{owner}/{repo}/issues/<number>/labels" -f 'labels[]=verified'` |
| Remove a label | `gh api -X DELETE "repos/{owner}/{repo}/issues/<number>/labels/verified"` (404 means it was not there) |

## CI

Look at both kinds of result for the head commit:

```bash
gh api --paginate "repos/{owner}/{repo}/commits/<sha>/check-runs" --jq '.check_runs[] | {id, name, status, conclusion}'
gh api "repos/{owner}/{repo}/commits/<sha>/status" --jq '{state, total_count}'
```

- **Running:** a check run that is not `completed`, or `state` is `pending` with a `total_count` above 0. With a `total_count` of 0, `pending` only means that nothing uses commit statuses.
- **Passed:** `success`, `neutral` or `skipped`. Any other conclusion is a failure.
- **No CI:** both are empty. Right after a push, wait a minute before you conclude that.
- **Log of a failed GitHub Actions check:** `gh api "repos/{owner}/{repo}/actions/jobs/<check run ID>/logs"`. If it cannot be downloaded, use `gh api "repos/{owner}/{repo}/check-runs/<ID>/annotations"`.

## Waiting

A command in the foreground is stopped after 2 minutes by default, and after 10 minutes at most. To wait for CI or the review bot, look every 30 seconds in a command that ends after 5 minutes at most, and start it again until the result is there or the configured limit is reached. Set the timeout of the command to more than 5 minutes, or it is cut off early. The limit counts for all of these commands together.

## Review threads and hidden comments

GitHub itself offers these only through GraphQL, which works in local mode only.

- **Whether a review thread is resolved.** In cloud mode, use `gh api "repos/{owner}/{repo}/pulls/<number>/ccr/review_threads"`, which Claude Code's cloud sessions add to the REST API. A thread is settled if it is resolved **or** its last reply settles it: the stages reply to threads but do not resolve them. If the call fails, go by the last reply alone.
- **Hiding a comment.** In cloud mode, skip it.
