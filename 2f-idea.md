# 2f: approval for risky commands

Status: idea, not started. Working name. Separate project from `safearg`.
Written 2026-12-24.

> **People and AI agents work freely, but risky actions need the right level of
> human approval.**

`safearg` makes sure a command receives its data safely. `2f` decides whether the
command may run at all.

```
$ 2f -- rm -r /srv/old-data
Approval needed (level 2): rm -r /srv/old-data
Challenge: 482 913
Response:
```

## Security levels

| Level | Example | Check |
|---|---|---|
| 0 | `ls`, `cat` on ordinary files | None, only logged |
| 1 | Creating or copying files | Approved once, valid for 10 minutes |
| 2 | `rm`, overwriting, network connections | Approve this exact command |
| 3 | Deleting backups, changing users or `2f` itself | Security key, or a second person |

The level depends on **what** runs (command and options), **where** (files or
server) and **who** asks (person, script or agent). The command name alone is not
enough: `cp` can overwrite an important file, and `cat` can read a password file.

## Rules

1. **Anything not recognised gets a high level.** `python`, `sh`, `find` and `ssh`
   can delete files or open connections without `rm` appearing.
2. **It must not be possible to go around it.** If the user can run `rm` directly,
   `2f rm` protects nothing. A separate service must hold the permissions and run
   the command.
3. **An approval fits one exact command,** including its arguments, folder and
   user. It works once and expires.
4. **The approving device shows the full command.** With `safearg`, it shows the
   final list of files, not `{files}`.
5. **Keep prompts rare.** People who see 50 a day approve without reading.
6. **If the service or phone is unavailable, the command does not run.** There
   must be a separate, logged emergency route.

## Ways to approve

| Method | Verdict |
|---|---|
| Six-digit code as an argument | Avoid: can show up in shell history and the process list |
| Challenge and response on a device | Good, and can work offline |
| API request that waits for approval | Best for agents and automated jobs |

**Storing the secret:** encrypting it is not enough. If the user's account can
decrypt it, the user can approve their own requests. Keep the key on the phone or
in a service the user cannot read.

**Enforcement:** run the user or agent in a restricted environment, with no
network and read-only folders, and open access only after approval. A delete
hidden in a Python script is then blocked too.

## Similar tools

This area is already busy. These were found in one web search and not tested.

| Tool | What it does |
|---|---|
| [telepathy](https://github.com/TaylorBurke/telepathy) | Closest match: approve an agent's exact root command from a phone, single use, expires in minutes |
| [agent-permit](https://github.com/farrebutterfly-rgb/agent-permit) | Approves exact agent actions through Telegram, with an audit log |
| [psh-now](https://github.com/passy-ai/psh-now) | Self-hosted approval service for agents |
| [handup](https://github.com/gethandup/handup) | Approval inbox for several coding agents |
| `sudo` with PAM add-ons, polkit | One-time codes, and different rules for different actions |

The approval step is therefore not new. What might be: **levels based on what,
where and who**, enforced by the operating system.

## Next step

Try telepathy and agent-permit first. Continue only if they lack risk levels or
real enforcement, or consider contributing to one of them.
