# Scheduled tasks

Claude Code scheduled tasks were formerly called routines, and some tools and URLs still say so. They are in research preview and may change: see the [documentation](https://code.claude.com/docs/en/routines).

## List

Each repository has its own set. `<repo>` and `<user>` mean the same as in [environments.md](environments.md).

The default times let one full cycle run overnight. If the user picks others, keep the order.

| Skill | Task name | Environment | Time | API trigger |
| --- | --- | --- | --- | --- |
| `loop-grill-me` | `tixloop(<repo>): Grill Me` | `tixloop-<repo>-<user>` | 18:30 | No |
| `loop-grill-me-auto` | `tixloop(<repo>): Grill Me Auto` | `tixloop-<repo>-<user>` | 19:30 | No |
| `loop-codegen` | `tixloop(<repo>): Code Gen` | `tixloop-<repo>-<user>` | 21:30 | Yes, called by grill-me-auto |
| `loop-review` | `tixloop(<repo>): Review` | `tixloop-<repo>-<user>` | 00:30 | Yes, called by codegen and fix |
| `loop-fix` | `tixloop(<repo>): Fix` | `tixloop-<repo>-<user>` | 02:30 | Yes, called by review and verify |
| `loop-verify` | `tixloop(<repo>): Verify` | `tixloop-<repo>-verify-<user>` | 05:30 | Yes, called by review |

Look for existing tasks by exact name, and check that its prompt says "Work on the repository" with this one. If a task with another name runs the same skill on this repository, ask before you create a second one. Tasks for other repositories do not count: leave them alone.

## Body for `RemoteTrigger create`

Replace every `<...>`. The task does not use the installed plugin, because a plugin that is on in claude.ai does not reliably reach cloud sessions. Instead, it checks out `taisa831/tixloop` next to the project and reads the skill from there, so updates reach the task as soon as they are on that repository's default branch.

```json
{
  "name": "tixloop(<repo>): Code Gen",
  "cron_expression": "CRON_TZ=<time zone, such as Europe/Berlin> 30 21 * * *",
  "enabled": true,
  "clear_mcp_connections": true,
  "job_config": {
    "ccr": {
      "environment_id": "<environment ID, starts with env_>",
      "events": [
        {
          "data": {
            "uuid": "<new UUID v4>",
            "session_id": "",
            "type": "user",
            "parent_tool_use_id": null,
            "message": {
              "role": "user",
              "content": "<prompt, see below>"
            }
          }
        }
      ],
      "session_context": {
        "sources": [
          { "git_repository": { "url": "https://github.com/<owner>/<repo>" } },
          { "git_repository": { "url": "https://github.com/taisa831/tixloop" } }
        ],
        "allowed_tools": ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch"]
      }
    }
  }
}
```

The prompt, with the skill's folder name for `<skill>`:

```text
Work on the repository <owner>/<repo>. Read skills/<skill>/SKILL.md in the checkout of taisa831/tixloop, as it is on the default branch, and follow it in cloud mode. Use the checkout of <owner>/<repo> as the current directory. Resolve links in the skill relative to the skill file, also as they are on the default branch. Do not use a skill with a similar name from any plugin. Do not change or push to taisa831/tixloop unless it is the repository you work on. If the skill file is missing, report that and stop.
```

- If the project is `taisa831/tixloop` itself, list it in `sources` only once.
- If the user has a fork of tixloop, use its name instead of `taisa831/tixloop`, in `sources` and in the prompt.
- The task can write to every repository in `sources`. That the tixloop checkout is read-only is an instruction, not a technical limit. Tell the user.
- **Connectors, tickets on GitHub Issues:** keep `clear_mcp_connections`. Without it, the task gets all of the user's connectors, such as mail and chat, which the loop does not need. Connectors that an organization admin set up can still reach the runs.
- **Connectors, tickets on Linear:** remove `clear_mcp_connections`. If the `schedule` skill lists the Linear connector, attach only that one with `mcp_connections`. If not, leave `mcp_connections` out, tell the user that the task gets all their connectors, and check in the run log that Linear is one of them.
- Set `session_context.model` only if the user names a model.
- Make a new UUID for each task: `python3 -c 'import uuid; print(uuid.uuid4())'`.
