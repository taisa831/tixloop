---
name: create-linear-issue
description: Turns an idea or the current conversation into a Linear issue that the tixloop development loop can work on, with a summary, background and checkable acceptance criteria. Looks for duplicates and shows a draft for approval first. Use when asked to create or file a Linear issue or ticket for a repository that uses tixloop.
argument-hint: "[what the issue is about]"
---

# Create a Linear issue

Follow [writing-tickets.md](../../references/writing-tickets.md) step by step. This file only says how to do it on Linear. Read [tickets-linear.md](../../references/tickets-linear.md) first, for how to reach Linear and who the assignee is. The names of the Linear tools differ between connections, so look for the one that fits each step.

If you cannot reach Linear, show the draft, say what failed, and stop. Do not create a GitHub issue instead.

## Where

**Team,** the first of these that applies:

1. The one the user names
2. `tickets.team`
3. The team of a related issue from the conversation. Look it up, and do not guess it from the prefix
4. The team of `tickets.project`, if it has only one
5. Otherwise ask, with at most four suggestions

**Project:** the one the user names, then `tickets.project`, then the project of a closely related issue. Otherwise none. Show it in the draft.

If `tickets.team` or `tickets.project` is set and the issue goes somewhere else, tell the user that the loop in this repository will not take it.

**Repository:** if neither of the two is set, name the GitHub repository under "Background". The loop uses that to leave out issues that belong to another repository.

**State:** do not set one, so that the team's default applies.

## Template

Look at the team's issue templates and use one that fits. Text in it that explains how to fill in a section is an instruction, not content.

## Duplicates

Search the whole workspace first, then the team, including completed and canceled issues. The same issue may exist in another team.

## Create

- **Label:** look for it in the team and in the workspace. Use its exact name.
- **Text:** send real line breaks, not `\n`.
- Send the team, project, assignee and label in the same request as the text.
- Set related issues as relations, as well as linking them under "Background". Do not mark an issue as blocking or as a duplicate unless the user said so.
