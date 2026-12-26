# 2f: a command that needs a code

Status: plan, not started. Working name. Updated 2026-12-26.

> **Put `2f` in front of a command. It runs only after the right people enter a code
> from their authenticator app.**

```
$ 2f -- systemctl restart payments
Command:  /usr/bin/systemctl restart payments
Run as:   root on server1
Needs:    1 code (default: anna)
Code for anna: ******
Approved. Running.
```

It uses the ordinary 6-digit codes of apps such as Google Authenticator or Aegis.

**Changed in this version:** the code comes first, for any command. The earlier design,
which ran a command on a safe copy and previewed its changes, is now a later option. It
was harder to build, worked only on Linux and could not cover network or database
commands.

## How it works

1. `2f` sends the command to a small service that runs as root.
2. The service fixes the exact program, arguments, folder and user. None of these can
   change afterwards.
3. It looks up the rule for this command, or uses the default rule.
4. It asks for the codes, checks them, and runs the command itself.

**The service is what makes it real protection.** If users can run the command without
`2f`, they can skip the code. So protected commands must need rights that normal users
lack, and only the service has them.

## Rules file

`/etc/2f/rules.toml` belongs to root and can be changed only with `sudo`:

```toml
[default]                        # used when no other rule fits
approvers = ["anna"]
codes = 1

[[rule]]
command = "/usr/bin/systemctl"
args = ["restart", "payments"]
approvers = ["anna", "bela"]
codes = 1                        # either of them

[[rule]]
command = "/usr/sbin/userdel"
approvers = ["anna", "bela", "csaba"]
codes = 2                        # two different people
```

- `codes = 2` means two different people. One person with two devices counts once.
- If several rules fit, the strictest one applies.
- `args` must match exactly. Without `args`, the rule covers every use of the command.
- A broken or missing rules file blocks everything.
- `userdel` and similar rules match one program. A shell or Python can do the same
  thing in another way, so the default rule must be at least as strict as you would want
  for those.

## Administrators and override

| Action | Needs |
|---|---|
| Add a person or change a rule | `sudo`, plus a code from an existing approver |
| First setup | `sudo` |
| Lost phone | One-time recovery code, printed at setup |
| Emergency: `sudo 2f override --reason "..." -- COMMAND` | `sudo`. Always logged, and all approvers are told |

Someone with full `sudo` rights can always get around `2f`, because they control the
machine. The extra code prevents mistakes and makes changes visible; it cannot stop a
hostile administrator. Send the log to another machine if that matters.

## Programs and APIs

A program asks first, and a person approves separately:

```
$ 2f request --json -- systemctl restart payments
{"id": "k7m2q", "status": "waiting", "needs": 1, "expires_in": 300}

$ 2f approve k7m2q        # a person, in their own login
$ 2f wait k7m2q           # the program gets the result
```

- **The program must never hold the authenticator secret.** If it could make its own
  codes, the check would mean nothing.
- **The code should not pass through the program.** A 6-digit code is not tied to one
  command, so a dishonest program could use it for a different request. In
  `2f approve`, the person sees the exact command first.
- `2f` does not accept a code as an argument, because arguments can appear in shell
  history and the process list.

## Safety rules

1. Each code works once, and only within about 30 seconds either side of its time.
2. After 5 wrong codes, that approver is locked for 15 minutes. Without this, 6 digits
   can be guessed.
3. A request expires after 5 minutes and can run only once.
4. The command starts without a shell, with a clean environment and a fixed `PATH`.
5. If the program file or a script it was given changes before approval, the request is
   cancelled.
6. Hidden and control characters in the command are shown escaped, so the approver sees
   what really runs.
7. Secrets are readable only by root and never logged. Encrypting them on the same
   machine adds little, because the service must be able to read them.
8. If the service or clock is not working, nothing runs.

## Limits to state clearly

- It approves a command, not its result. `python3 cleanup.py` may do more than it says.
- A person can be tricked into typing a code on a fake prompt. Security keys resist
  this better.
- Too many prompts make people approve without reading. Protect only what matters.

## Versions

**v0.1: one machine**
- [ ] Service, `2f -- COMMAND`, default rule, authenticator setup with QR code
- [ ] Per-command rules and several approvers
- [ ] All safety rules above, recovery codes, override and log
- [ ] Linux

*Done when* every test below passes and an outsider has tried to get around it.

**v0.2: programs and agents**
- [ ] `request`, `approve` and `wait`, with JSON
- [ ] Phone notification, hook for AI coding agents, macOS

**v0.3: stronger checks**
- [ ] Security keys
- [ ] Preview on a safe copy for commands that only change files (Linux). Tested once by
      hand: it captured every change and left the originals alone

## Test plan

| Test | Expected |
|---|---|
| Correct code | Runs exactly the shown command |
| Wrong, expired or reused code | Does not run |
| Sixth guess after five wrong codes, even if correct | Refused until the lock ends |
| Rule needs 2, same person enters two codes | Does not run |
| Command not in any rule | Default rule applies |
| Same program through a symlink, `./` or another `PATH` | Same rule applies |
| Normal user edits rules, reads secrets or contacts the service directly | Refused |
| Script changed between request and approval | Cancelled |
| Two approvals at the same moment | Runs once |
| Clock moved, service stopped, rules file broken | Does not run |
| Spaces, newlines and hidden characters in arguments | Shown escaped, passed on exactly |
| Override | Runs, logged with its reason, approvers told |

Codes are checked against the published examples in RFC 6238.

## Similar tools

| Tool | Overlap | Difference |
|---|---|---|
| `sudo` with a PAM one-time-code add-on | Closest: asks for a code before a command | Made for one person per login. No "two of three people", and no separate approval for programs |
| [telepathy](https://github.com/TaylorBurke/telepathy) | Approves an agent's exact root command from a phone | Uses phone approval; no codes or multi-person rules found |
| agent-permit, psh-now, handup | Phone approval for AI agents | Aimed at agents, not at admins on a server |
| [try](https://github.com/binpash/try) | Previews file changes | Useful for v0.3 |

If you only need a code for yourself, `sudo` with PAM is enough. `2f` is worth building
for **rules per command, codes from several people, and requests from programs**. The
comparison comes from short searches and general knowledge; none were tested.

**With `safearg`:** in `2f -- safearg ... -- rm {files}`, the approval shows `{files}`,
not the final list. Until the two can work together, use exact filenames in commands
that need approval.
