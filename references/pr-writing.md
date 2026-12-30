# Writing pull requests and comments

The reader is a busy human reviewer. What they see without expanding anything must tell them the conclusion and what they need to do.

## Shape

1. First line: the conclusion, meaning the verdict or what the pull request does
2. Next: what a person should look at or decide, two points at most
3. Everything else inside `<details><summary>Details</summary>` ... `</details>`, with a blank line after the `<summary>` line so that the Markdown renders

- One sentence per item. Leave out a section, heading included, if it has nothing in it.
- Put the mark from section 6 of [common.md](common.md) on a line of its own after the text of every comment. Only a footer may follow it.
- Do not repeat the diff or an earlier comment.
- Put remarks about a line in an inline comment. The summary only links to them.

## PR body

- Follow the repository's pull request template and keep all its headings. Do not hide a field that CI reads inside `<details>`.
- If the change affects a flow across three or more components, or a state transition, use one `mermaid` diagram instead of describing it.

## Hiding old comments

Local mode only, because it needs the GraphQL API. In cloud mode, skip it.

After you post a new summary, fix report or verification result, hide the earlier comments that **the same stage** posted. Recognize them by their mark (`<!-- tixloop:<stage> -->`), and check that the author is the account you are posting as. Never hide comments by people or by the review bot.

```bash
# List the node ID, author, first line and mark of each comment ("-" if it has no mark)
gh api --paginate "repos/{owner}/{repo}/issues/<number>/comments" --jq '.[] | [.node_id, .user.login, (.body | split("\n")[0]), (.body | split("\n") | map(rtrimstr("\r") | select(test("^<!-- tixloop:[a-z-]+ -->$"))) | .[0] // "-")] | @tsv'
# Hide one
gh api graphql -f id=<node ID> -f query='mutation($id: ID!) { minimizeComment(input: {subjectId: $id, classifier: OUTDATED}) { minimizedComment { isMinimized } } }'
```
