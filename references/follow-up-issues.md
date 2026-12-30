# Follow-up issues

Before you write "out of scope" or "in a separate issue" anywhere, create the issue. Then link it in the comment, for example: `Not in this PR. Tracked in [ABC-123](URL).`

**Create one** for a problem that is outside this ticket and worth fixing, whether you, the review bot or a person found it.

**Do not create one** for something you decided not to do, such as a matter of taste. Write "Won't fix" and the reason.

## Steps

1. **Look for a duplicate** among the issues related to this ticket and the team's open issues. If there is one, link it instead.
2. **Create the issue:**
   - Same team and project as the ticket, and related to it
   - State `Triage` if the team has it, otherwise `Backlog`
   - No assignee and no labels. A `queue:*` label would start work before a person has seen the issue
   - Description: a summary, the background with links to the ticket and the comment, and acceptance criteria that can be checked
   - No customer names, customer data or credentials. Quote only the log lines that matter
3. **Report it** in the "Follow-up issues" line of your PR comment and in your final report. codegen puts it in the PR body.

If creating it fails, carry on. Write "Not created: <title>" in that line and in your report.
