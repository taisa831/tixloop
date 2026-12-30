# Cloud environments

Two per person **and repository**. `<user>` is the assignee: a GitHub login, or a Linear user name. `<repo>` is the repository name without the owner. If you use two repositories with the same name, write `<owner>-<repo>` for the second one, here and in the task names.

Do not share an environment between repositories. The `TIXLOOP_*_URL` variables point to the tasks of one repository, so a stage would start the next stage of the wrong one.

| Environment | Used by | Setup script | Network access |
| --- | --- | --- | --- |
| `tixloop-<repo>-<user>` | grill-me, grill-me-auto, codegen, review, fix | Whatever `checks` needs | Default, plus what `checks` needs |
| `tixloop-<repo>-verify-<user>` | verify | Whatever `verify` needs | See below |

Anyone who can use an environment can read its variables, so keep these two personal and do not share them.

## Variables

| Variable | Value | `tixloop-<repo>-<user>` | `tixloop-<repo>-verify-<user>` |
| --- | --- | --- | --- |
| `TIXLOOP_USER` | GitHub login, or Linear user name or display name | Yes | Yes |
| `TIXLOOP_CODEGEN_URL`, `TIXLOOP_CODEGEN_TOKEN` | API trigger of `tixloop(<repo>): Code Gen` | Yes | No |
| `TIXLOOP_REVIEW_URL`, `TIXLOOP_REVIEW_TOKEN` | API trigger of `tixloop(<repo>): Review` | Yes | No |
| `TIXLOOP_FIX_URL`, `TIXLOOP_FIX_TOKEN` | API trigger of `tixloop(<repo>): Fix` | Yes | Yes |
| `TIXLOOP_VERIFY_URL`, `TIXLOOP_VERIFY_TOKEN` | API trigger of `tixloop(<repo>): Verify` | Yes | No |

The token is shown only once, when the API trigger is created. The user pastes it in.

## Setup script

It only has to install the tools that `checks` and `verify` use and the cloud image lacks. For example, for [Task](https://taskfile.dev):

```bash
#!/bin/bash
GOBIN=/usr/local/bin go install github.com/go-task/task/v3/cmd/task@latest || true
```

If builds inside containers fail on TLS certificates, the project may have to pass the environment's CA certificates into the build. Put that variant in `verify.start_cloud`.

## Network access for verification

If `verify` pulls container images, allow the registries they come from. For Docker Hub and GitHub:

```text
registry-1.docker.io
auth.docker.io
index.docker.io
production.cloudflare.docker.com
ghcr.io
pkg-containers.githubusercontent.com
```

This list has not been tested for every image. If a pull is blocked, add the host from the error message. Full access also works, but lets the session reach any host, so leave that choice to the user.
