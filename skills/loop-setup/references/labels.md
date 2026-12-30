# Labels

## Linear

Create them in the team, or in the workspace if several teams use the loop. The names must match exactly. Create plain labels, not label groups.

| Label | Set by | Meaning |
| --- | --- | --- |
| `queue:grill-me` | A person | Propose, then wait for a decision |
| `queue:grill-me-auto` | A person | Propose, then implement right away |
| `queue:codegen` | A person, grill-me-auto | Ready to implement |
| `queue:ai-review` | codegen, fix | Ready for AI review |
| `queue:fix` | review, cloud-verify, a person | Has something to fix |
| `queue:cloud-verify` | review | Ready to verify |
| `in-progress:grill-me` | grill-me | Locked by a run |
| `in-progress:grill-me-auto` | grill-me-auto | Locked by a run |
| `in-progress:codegen` | codegen | Locked by a run |
| `in-progress:ai-review` | review | Locked by a run |
| `in-progress:fix` | fix | Locked by a run |
| `in-progress:cloud-verify` | cloud-verify | Locked by a run |
| `needs:human-decision` | grill-me, grill-me-auto, codegen | A person decides, then sets `queue:codegen` |
| `needs:human-review` | review, fix, cloud-verify | A person reviews and merges, or sets `queue:fix` |
| `blocked:failed-codegen` | codegen | The checks could not be made to pass |
| `blocked:needs-human` | fix | The fix is stuck |
| `blocked:cloud-failure` | cloud-verify | The environment is broken, not the code |
| `blocked:cloud-test-failure` | cloud-verify | Verification failed three times in a row |

After dealing with a `blocked:*` ticket, a person replaces the label with the `queue:*` label of the stage that should run next. The same goes for a ticket that stays on `in-progress:*` because its run died.

## GitHub

| Label | Meaning |
| --- | --- |
| `cloud-verified` | Verification passed, with nothing left unverified |
