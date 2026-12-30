# Scheduled tasks

Claude Code scheduled tasks were formerly called routines, and some tools and URLs still say so. They are in research preview and may change: see the [documentation](https://code.claude.com/docs/en/routines).

## List

The default times let one full cycle run overnight. If the user picks others, keep the order.

| Skill | Task name | Environment | Time | API trigger |
| --- | --- | --- | --- | --- |
| `loop-grill-me` | `tixloop: Grill Me` | `tixloop-<user>` | 18:30 | No |
| `loop-grill-me-auto` | `tixloop: Grill Me Auto` | `tixloop-<user>` | 19:30 | No |
| `loop-codegen` | `tixloop: Code Gen` | `tixloop-<user>` | 21:30 | Yes, called by grill-me-auto |
| `loop-review` | `tixloop: Review` | `tixloop-<user>` | 00:30 | Yes, called by codegen and fix |
| `loop-fix` | `tixloop: Fix` | `tixloop-<user>` | 02:30 | Yes, called by review and verify |
| `loop-verify` | `tixloop: Verify` | `tixloop-verify-<user>` | 05:30 | Yes, called by review |

Look for existing tasks by exact name. If a task with another name runs the same skill, ask before you create a second one.

## Body for `RemoteTrigger create`

Replace every `<...>`. The prompt only names the skill, so that plugin updates reach the task.

```json
{
  "name": "tixloop: Code Gen",
  "cron_expression": "CRON_TZ=<time zone, such as Europe/Berlin> 30 21 * * *",
  "enabled": true,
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
              "content": "Run the skill tixloop:loop-codegen."
            }
          }
        }
      ],
      "session_context": {
        "sources": [
          { "git_repository": { "url": "https://github.com/<owner>/<repo>" } }
        ],
        "allowed_tools": ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch"]
      }
    }
  }
}
```

- Leave out `mcp_connections`: the user's connected connectors are then included. If the tickets are on Linear, check in the run log that Linear is one of them.
- Set `session_context.model` only if the user names a model.
- Make a new UUID for each task: `python3 -c 'import uuid; print(uuid.uuid4())'`.
