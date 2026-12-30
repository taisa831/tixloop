---
name: create-github-issue
description: Turns an idea or the current conversation into a GitHub issue that the tixloop development loop can work on, with a summary, background and checkable acceptance criteria. Looks for duplicates and shows a draft for approval first. Use when asked to create or file a GitHub issue or ticket in a repository that uses tixloop.
argument-hint: "[what the issue is about]"
---

# Create a GitHub issue

Follow [writing-tickets.md](../../references/writing-tickets.md) step by step. This file only says how to do it on GitHub. Read [github-api.md](../../references/github-api.md) before your first call, and "The assignee" in [tickets-github.md](../../references/tickets-github.md).

## Where

The issue goes into the repository of the current directory, unless the user names another one. If it is another one, read the settings, labels and templates there.

```bash
gh api "repos/{owner}/{repo}" --jq '{full_name, visibility, has_issues}'
```

- **`has_issues` is `false`:** stop and tell the user to turn on issues in the repository's settings.
- **`visibility` is `public`:** say in the draft that everyone will be able to read the issue. Leave out internal links and names. **Never describe a security vulnerability in it.** Point the user to the repository's private vulnerability reporting instead.

## Template

Look in `.github/ISSUE_TEMPLATE/` for one that fits, and do not count `config.yml`. For a form (`.yml`), use the `label` of each field as a heading. Do not add the labels that a template sets, unless the user approves them with the draft.

## Duplicates

Search open and closed issues. Write the repository's real name here, because `gh` does not fill it in inside a search:

```bash
gh api -X GET search/issues -f q='repo:<owner>/<repo> is:issue <terms>' \
  --jq '.items[] | {number, title, state, html_url}'
```

## Create

Check the label first. GitHub may create a missing label by itself, without the right color and description. A 404 means that it does not exist:

```bash
gh api "repos/{owner}/{repo}/labels/queue:grill-me" --jq .name
```

Write the text to a file outside the repository, and send everything in one request. Leave out the `labels[]` part if no label was chosen:

```bash
gh api -X POST "repos/{owner}/{repo}/issues" -f title='<title>' -F body=@<file> \
  -f 'assignees[]=<login>' -f 'labels[]=queue:grill-me' \
  --jq '{number, html_url, title, assignees: [.assignees[].login], labels: [.labels[].name]}'
```

If the title contains a single quote, write it to a file too, and use `-F title=@<file>`.

GitHub drops the assignee and labels **without an error** if the user has no write access. If they are missing in the answer, tell the user that the issue exists but the loop will not take it.
