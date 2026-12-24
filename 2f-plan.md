# 2f: approve what a command does, not what it says

Status: plan, not started. Build third, after `safearg` and `snapcheck`. Working
name. Written 2026-12-24.

> **Run it safely first, see what it really changes, and ask a human only when it
> matters.**

```
$ 2f -- python3 cleanup.py
Ran in a safe copy. Real files are unchanged.
  12 files created
  340 files deleted in /srv/customers      <- needs level 2
Enter your 6-digit code to apply, or press Enter to discard:
```

## Why this version

Many tools already let you approve an AI agent's commands from a phone.
[telepathy](https://github.com/TaylorBurke/telepathy) even ties approval to one
exact command. They share a weakness: **you approve text**. Nobody can tell from
`python3 cleanup.py` that it deletes 340 files.

`2f` runs the command in a temporary layer over the real files, with no network. It
then looks at the actual result and picks the security level. This solves two
problems from the first design:

- Commands can no longer hide. A delete inside Python looks the same as `rm`.
- Most commands turn out harmless and need no approval, so prompts stay rare.

**Checked on Linux:** a Python script that deleted, changed and created files was
run this way using standard kernel features (user namespaces and overlayfs). All
three changes were captured, the network was blocked and the originals were intact.

## Levels

| Level | What the command actually did | Default check |
|---|---|---|
| 0 | Changed nothing, or only created files in the project folder | Apply automatically, log it |
| 1 | Changed a few existing files | Show the changes and confirm |
| 2 | Deleted files, changed many, or touched protected folders | 6-digit code |
| 3 | Changed users, keys, backups or `2f` settings | 6-digit code from a second person |

The owner sets limits and protected folders in one short file. Anything `2f` cannot
classify gets level 2 or higher.

## Rules

1. The approval covers one exact set of changes, once, for a few minutes.
2. If the real files changed in the meantime, nothing is applied and the command
   must be run again.
3. Codes are typed at a prompt, never given as an argument, because arguments can
   appear in shell history and the process list.
4. A separate service holds the secret and applies the changes. The user or agent
   must not be able to read the secret or write to protected files directly.
   Without that separation, `2f` prevents accidents but not attacks.
5. If the service is unavailable, nothing is applied.

## Limits to state clearly

- **Only file changes can be previewed.** Emails, databases, cloud services and
  containers cannot be undone. Commands that need the network are blocked unless the
  owner allows them, and then the exact command must be approved.
- Reading is not a change. Folders with secrets must be hidden from the command.
- Applying many changes is not one instant step, so a crash halfway must be
  recoverable.
- Linux only. The method depends on Linux kernel features.

## Versions

**v0.1: preview and confirm**
- [ ] Run in a layer without network, show a summary and full list, apply or discard
- [ ] Levels 0-2, with limits in one settings file
- [ ] 6-digit codes that work with ordinary authenticator apps
- [ ] README that says it prevents accidents, not attacks

*Done when* 50 common commands give the same result with and without `2f`, and no
discarded run changes a real file.

**v0.2: AI agents**
- [ ] Separate service that holds the secret and applies changes
- [ ] Hook for coding agents, with approval from a phone
- [ ] Level 3, log of every request and decision

**v0.3: teams**
- [ ] Shared rules, second-person approval, security keys

## Test plan

| Test | Expected |
|---|---|
| Delete through `rm`, `find -delete`, Python and a shell script | Same level each time |
| Command that only reads | Level 0, no prompt |
| Wrong, expired or reused code | Nothing applied |
| Real file changed between preview and approval | Nothing applied |
| Network connection, open or hidden in a script | Blocked and reported |
| Command that tries to reach files outside the layer | Blocked |
| Crash while applying | Finished or undone on restart, never half done |
| Links, permissions, owners, large files, odd filenames | Applied exactly |

Before v0.2, an outsider should try to escape the layer and forge an approval.

## Similar tools

| Tool | Overlap | Difference |
|---|---|---|
| [try](https://github.com/binpash/try) | Runs a command in a layer, shows changes, then applies them | Closest. No risk levels or codes found; network is not blocked |
| trai | Plugin that uses `try` with Claude Code | Its listing says it is not a security sandbox |
| [ai-bwrap](https://github.com/didvc/ai-bwrap) | Shows an agent's changes before writing them back | No risk levels found |
| telepathy, agent-permit, psh-now, handup | Phone approval for agents | Approve the request, not its result |
| CAPER (2026 paper) | Runs commands ahead of approval | Research, not a ready tool |

What is new is the combination: **preview, automatic risk level and strong approval
only when needed**. We found no tool that does all three, but this was a short
search and none were tested. Look at building on `try` before writing the layer code
from scratch.

**Who would use it:** people running AI agents on real machines, and admins who run
risky scripts on servers.

**With `safearg`:** `2f -- safearg ... -- rm {files}` checks the filenames first,
then shows exactly which files would go.
