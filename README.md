# tixloop

**A development loop for Claude Code, driven by Linear labels.** Put a label on a ticket, and Claude proposes a plan, implements it, reviews it, fixes it and verifies it. You make the decisions and merge the pull requests.

```mermaid
flowchart LR
  A([You label a ticket]) --> G[grill-me]
  A --> GA[grill-me-auto]
  G --> D{{You decide}}
  D --> C[codegen]
  GA --> C
  C --> R[review]
  R -->|findings| F[fix]
  F --> R
  R -->|clean| V[cloud-verify]
  V -->|failed| F
  V -->|passed| H{{You review and merge}}
```

- **The ticket is the state.** Every stage picks up tickets by label and passes them on by label. You can see where everything is, and step in by changing a label.
- **People stay in charge.** tixloop never merges. It stops and asks when a decision is yours.
- **Honest verification.** What was not checked is reported as "Not verified", never as passed.
- **Reviewable size.** Larger tickets become a stack of up to four pull requests. Merge them from the bottom up, and delete each branch after merging so that GitHub points the next one at your base branch.
- **It stops by itself.** Five fix rounds without you, or three failed verifications in a row, hand the ticket back to you.

> [!WARNING]
> tixloop is new and experimental. It runs commands, pushes branches, and posts comments as you, without asking each time. Start with one small ticket in a repository with branch protection.

## Requirements

- Claude Code
- Linear, connected to Claude Code
- A GitHub repository, with the `gh` CLI logged in
- For cloud mode: a Claude plan with [scheduled tasks](https://code.claude.com/docs/en/routines), which are in research preview

## Install

```text
/plugin marketplace add taisa831/tixloop
/plugin install tixloop@tixloop
```

## Quick start (local)

1. Create the labels. `/tixloop:loop-setup` does this for you: tell it you only want local mode.
2. Assign a small ticket to yourself in Linear and add the label `queue:grill-me-auto`.
3. In a clone of your repository, run:

   ```text
   /tixloop:loop-grill-me-auto local
   ```

It goes through every stage in one session, in separate worktrees, so your working tree is not touched. It processes **every** ticket assigned to you with that label, so label only the ones you mean.

To decide on the plan yourself, use `queue:grill-me` with `/tixloop:loop-grill-me local`. Answer in the ticket, change the label to `queue:codegen`, and run `/tixloop:loop-codegen local`.

## Run it in the cloud

`/tixloop:loop-setup` also creates the cloud environments and one scheduled task per stage. The stages then run overnight and start each other through API triggers. Cloud sessions only load plugins that are enabled in your claude.ai account. The setup takes care of that too.

## Stages

| Skill | Picks up | Passes on to |
| --- | --- | --- |
| `loop-grill-me` | `queue:grill-me` | `needs:human-decision` |
| `loop-grill-me-auto` | `queue:grill-me-auto` | `queue:codegen` |
| `loop-codegen` | `queue:codegen` | `queue:ai-review` |
| `loop-review` | `queue:ai-review` | `queue:fix`, `queue:cloud-verify` or `needs:human-review` |
| `loop-fix` | `queue:fix` | `queue:ai-review` |
| `loop-cloud-verify` | `queue:cloud-verify` | `needs:human-review` or `queue:fix` |

All labels, including the `blocked:*` ones, are listed in [labels.md](skills/loop-setup/references/labels.md).

## Configure

tixloop works without configuration, but it can only run your app if you tell it how. Copy [examples/tixloop.yml](examples/tixloop.yml) to `.tixloop.yml` in your repository. [config.md](references/config.md) explains every key.

If you have tickets for more than one repository, set `linear.team` or `linear.project`, so that each clone only picks up its own.

The file is always read from the default branch, so a pull request cannot change the commands that tixloop runs until it is merged.

## Safety

- Only tickets assigned to you are processed.
- On GitHub, only comments by owners, members and collaborators count as instructions, and pull requests from forks are skipped.
- These are instructions to a language model, not a sandbox. Verification runs the code of the pull request. Give the environments only the access they need, and protect your main branch.

## Development

```bash
python3 -m unittest discover -s tests
claude plugin validate .
```

## License

[MIT](LICENSE)
