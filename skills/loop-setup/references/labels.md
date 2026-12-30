# Labels

## On the ticket platform

The names must match exactly.

- **GitHub Issues:** [create-labels.sh](../scripts/create-labels.sh) creates them in the repository, with a color and a description each. If you change a label here, change it there too.
- **Linear:** create them in the team, or in the workspace if several teams use the loop. Create plain labels, not label groups.

| Label | Set by | Meaning |
| --- | --- | --- |
| `queue:grill-me` | A person | Propose, then wait for a decision |
| `queue:grill-me-auto` | A person | Propose, then implement right away |
| `queue:codegen` | A person, grill-me-auto | Ready to implement |
| `queue:ai-review` | codegen, fix | Ready for AI review |
| `queue:fix` | review, verify, a person | Has something to fix |
| `queue:verify` | review | Ready to verify |
| `in-progress:grill-me` | grill-me | Locked by a run |
| `in-progress:grill-me-auto` | grill-me-auto | Locked by a run |
| `in-progress:codegen` | codegen | Locked by a run |
| `in-progress:ai-review` | review | Locked by a run |
| `in-progress:fix` | fix | Locked by a run |
| `in-progress:verify` | verify | Locked by a run |
| `needs:human-decision` | grill-me, grill-me-auto, codegen | A person decides, then sets `queue:codegen` |
| `needs:human-review` | review, fix, verify | A person reviews and merges, or sets `queue:fix` |
| `blocked:failed-codegen` | codegen | The checks could not be made to pass |
| `blocked:needs-human` | fix | The fix is stuck |
| `blocked:verify-environment` | verify | The environment is broken, not the code |
| `blocked:verify-failed` | verify | Verification failed three times in a row |

After dealing with a `blocked:*` ticket, a person replaces the label with the `queue:*` label of the stage that should run next. The same goes for a ticket that stays on `in-progress:*` because its run died. The next cloud run of that stage reports such a ticket after 6 hours, but does not change it.

## On pull requests

Always in the GitHub repository, whatever the ticket platform.

| Label | Meaning |
| --- | --- |
| `verified` | Verification passed, with nothing left unverified |
