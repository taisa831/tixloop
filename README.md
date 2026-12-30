# tixloop

**A development loop for Claude Code, driven by issue labels.** Put a label on a GitHub issue, and Claude proposes a plan, implements it, reviews it, fixes it and verifies it. You make the decisions and merge the pull requests. If your tickets are in Linear, [that works too](#use-linear-instead).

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
  R -->|clean| V[verify]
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
- A GitHub repository with issues turned on, and the `gh` CLI logged in
- For cloud mode: a Claude plan with [scheduled tasks](https://code.claude.com/docs/en/routines), which are in research preview

## Install

```text
/plugin marketplace add taisa831/tixloop
/plugin install tixloop@tixloop
```

## Quick start (local)

1. Create the labels. `/tixloop:loop-setup` does this for you: tell it you only want local mode.
2. Open a small issue, assign it to yourself and add the label `queue:grill-me-auto`. `/tixloop:create-github-issue` can [write it with you](#create-tickets).
3. In a clone of your repository, run:

   ```text
   /tixloop:loop-grill-me-auto local
   ```

It goes through every stage in one session, in separate worktrees, so your working tree is not touched. It processes **every** ticket assigned to you with that label, so label only the ones you mean.

To decide on the plan yourself, use `queue:grill-me` with `/tixloop:loop-grill-me local`. Answer in the issue, change the label to `queue:codegen`, and run `/tixloop:loop-codegen local`.

## Create tickets

The loop is only as good as its tickets. Describe what you want, or run the skill at the end of a conversation:

```text
/tixloop:create-github-issue export the call list as CSV
/tixloop:create-linear-issue export the call list as CSV
```

It looks for duplicates, asks for what is missing, and shows you a draft with a summary, the background and acceptance criteria that can be checked. You approve the draft and choose in the same step whether the loop starts with `queue:grill-me`, with `queue:grill-me-auto`, or not yet. Nothing is created before that.

Use the one that matches `tickets.platform` in your `.tixloop.yml`. The loop does not see tickets on the other platform.

## Run it in the cloud

`/tixloop:loop-setup` also creates the cloud environments and one scheduled task per stage. The stages then run overnight and start each other through API triggers. If the session can send push notifications, you get one when a ticket needs you, is blocked or is stuck. The tasks check out this repository next to yours and read the skills from it, so the plugin does not have to be on in claude.ai, but your GitHub connection there needs access to `taisa831/tixloop`.

You add the API triggers by hand, because their tokens are secret. To do only that part, for example later, run `/tixloop:loop-setup triggers`.

## Use it in several repositories

Install the plugin once, then run `/tixloop:loop-setup` in each repository. Every repository has its own labels, its own `.tixloop.yml` and, for cloud mode, its own two environments and set of scheduled tasks. Do not share environments between repositories: the API triggers in them start the stages of one repository only.

## Stages

| Skill | Picks up | Passes on to |
| --- | --- | --- |
| `loop-grill-me` | `queue:grill-me` | `needs:human-decision` |
| `loop-grill-me-auto` | `queue:grill-me-auto` | `queue:codegen` |
| `loop-codegen` | `queue:codegen` | `queue:ai-review` |
| `loop-review` | `queue:ai-review` | `queue:fix`, `queue:verify` or `needs:human-review` |
| `loop-fix` | `queue:fix` | `queue:ai-review` |
| `loop-verify` | `queue:verify` | `needs:human-review` or `queue:fix` |

All labels, including the `blocked:*` ones, are listed in [labels.md](skills/loop-setup/references/labels.md).

## Configure

tixloop works without configuration, but it can only run your app if you tell it how. Copy [examples/tixloop.yml](examples/tixloop.yml) to `.tixloop.yml` in your repository. [config.md](references/config.md) explains every key.

The file is always read from the default branch, so a pull request cannot change the commands that tixloop runs until it is merged.

## Use Linear instead

1. Connect Linear to Claude Code.
2. Put this into `.tixloop.yml` and get it onto the default branch:

   ```yaml
   tickets:
     platform: linear
     team: Backend # or project: ...
   ```

3. Run `/tixloop:loop-setup` to create the labels in Linear.

Pull requests stay on GitHub, and everything else works the same. Set `team` or `project` if you have Linear tickets for more than one repository, so that each clone only picks up its own.

## Safety

- Only tickets assigned to you are processed.
- On GitHub, only text by owners, members and collaborators counts as instructions. The plan for an issue that anyone else opened always waits for your decision.
- Pull requests from forks are skipped.
- In a public repository, the plans and reports that tixloop posts are public too.
- These are instructions to a language model, not a sandbox. Verification runs the code of the pull request. Give the environments only the access they need, and protect your main branch.

## Development

```bash
python3 -m unittest discover -s tests
claude plugin validate . --strict
```

CI runs both commands on every pull request and on every push to `main`. The Claude Code version it uses is pinned in [ci.yml](.github/workflows/ci.yml), so that a new release cannot break an unrelated pull request. Nothing updates it automatically: raise it there by hand.

## License

[MIT](LICENSE)
