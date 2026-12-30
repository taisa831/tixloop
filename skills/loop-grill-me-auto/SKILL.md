---
name: loop-grill-me-auto
description: The proposal stage of the tixloop development loop, without waiting for a human decision. Use when asked to run tixloop's grill-me-auto stage, from a scheduled task or locally. Handles tickets (GitHub Issues or Linear) labeled queue:grill-me-auto.
argument-hint: "[local] [round=<n>] [user=<name>]"
---

# Proposal (Grill Me Auto)

Review each ticket critically, post a recommendation for every open question, and go straight on to implementation with those recommendations.

Labels: `queue:grill-me-auto` -> `in-progress:grill-me-auto` -> `queue:codegen`, or `needs:human-decision` if a person has to do something first

Read [common.md](../../references/common.md) first. This stage reads code but does not change it, so it needs no worktree.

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
5. **Release:**
   - **A person has to do something before the work can start,** such as looking something up in production, providing credentials or getting an approval: replace `in-progress:grill-me-auto` with `needs:human-decision`. There is no handoff for this ticket.
   - **The "Trust" section of the ticket platform asks for a decision,** because an outsider wrote the ticket: the same. Under "Next Step", ask a person to check the plan and then change the label to `queue:codegen`.
   - **Otherwise:** replace it with `queue:codegen` and hand off to `CODEGEN` (local: `tixloop:loop-codegen`).

At the end, list the tickets you processed and the label each one has now.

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
- Going ahead with the recommendations, without waiting for a decision.
```

If a person has to act first, write this under "Next Step" instead:

```markdown
## Next Step
- Before the work can start: (what has to be done, and by whom)
- When it is done, write the result in this ticket and change the label to `queue:codegen`.
```
