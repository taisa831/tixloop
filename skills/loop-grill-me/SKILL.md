---
name: loop-grill-me
description: The proposal stage of the tixloop development loop, with a human decision. Use when asked to run tixloop's grill-me stage, usually from a scheduled task. Handles tickets (GitHub Issues or Linear) labeled queue:grill-me.
argument-hint: "[local] [user=<name>]"
---

# Proposal (Grill Me)

Review each ticket critically before anyone writes code, and post the open questions with a recommendation for each. A person then decides.

Labels: `queue:grill-me` -> `in-progress:grill-me` -> `needs:human-decision`

Read [common.md](../../references/common.md) first. There is no handoff in either mode, because a person decides what happens next. With `local`, only the way to find the assignee differs. It reads code but does not change it.

## Steps

For each ticket, picked up as section 7 of the common rules describes:

1. **Lock** the ticket.
2. **Investigate.**
   - Read the title, the description and all comments. Then find the related code, data schema and existing patterns in the repository.
3. **Review the plan.**
   - Challenge the ticket hard. Walk through each branch of the decision tree, and for each open point give a recommendation and the alternatives.
   - If the code can answer a question, look it up and decide. Only list what the code cannot answer.
   - If a `grill-me` skill is available, use it for the method, but do not stop to interview anyone: write the questions into the comment.
   - Decide how many pull requests the work needs, using section 1 of [stacked-prs.md](../../references/stacked-prs.md), and write it under "PR Plan".
4. **Post the comment** on the ticket, in the format below.
5. **Release:** replace `in-progress:grill-me` with `needs:human-decision`.

At the end, list the tickets you processed.

## Comment format

```markdown
## Requirements Critique
- **Edge cases and ambiguities:**
  - (what is unclear or not covered)
- **Assumptions and risks:**
  - (what is taken for granted, and what could break)

## Open Questions
- **Q1:** (question)
  - **Recommended:** (choice and reason)
  - **Alternatives:** (other choices)
- **Q2:** (go on until there are no open points)

## PR Plan
- (required: "One pull request", or the stack from the bottom up, such as "1. Schema -> 2. Logic -> 3. API")

## Next Step
- To go ahead with the recommendations, change the label to `queue:codegen`.
- To choose something else or add constraints, write a comment first, then change the label to `queue:codegen`.
```
