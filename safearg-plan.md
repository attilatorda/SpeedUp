# safearg: implementation and test plan

> **Replaced by [safearg-plan-v2.md](safearg-plan-v2.md)**, which adds mandatory
> settings and a command risk report.

> **Filenames are never options, and options only come from your list.**

`safearg` runs a command with untrusted filenames. What the admin types is the
command. What fills a placeholder is only ever data.

```bash
# Unsafe: a file named "--checkpoint-action=exec=sh evil.sh" runs code
tar czf /backups/uploads.tgz *

# Safe: tar receives "./--checkpoint-action=exec=sh evil.sh", a plain filename
safearg --rules 1 'files=glob:*' -- tar czf /backups/uploads.tgz {files}
```

This attack and the `./` fix were both confirmed with GNU tar 1.35. Other
commands and systems still need the tests described below.

## 1. Scope

**Platforms:** Linux (GNU and BusyBox) and macOS first, then FreeBSD, OpenBSD
and embedded Linux. Windows is not supported.

**safearg does not:**

- Make the command itself safe. `sh {file}` still runs the script.
- Protect text pasted into the shell line that calls it. The shell reads that
  line before `safearg` starts, so untrusted values must come from `env:` or
  `stdin0`.
- Parse shell syntax, or supervise a pipeline built with `|`.
- Fix a badly placed placeholder. In `cp {files}` with no destination, the last
  file becomes the destination, as it would with `cp *`.
- Protect against another process swapping files between the check and the run.

## 2. Design

### Syntax

```
safearg [--rules N] [--root DIR] [--dry-run] NAME=SOURCE... -- COMMAND [ARG | {NAME}]...
```

| Source | Meaning | Version |
|---|---|---|
| `glob:PATTERN` | Files matching a pattern typed by the admin | 0.1 |
| `stdin0` | Filenames from stdin, separated by zero bytes | 0.1 |
| `env:VAR` | One existing file, named in an environment variable | 0.1 |
| `choice:VAR:key=ARG,...` | One argument from the admin's list, selected by key | 0.2 |
| `new:VAR` | One path that may not exist yet, for output files | 0.3 |

The source is always written out. With a shorthand such as `files=*`, a pattern
could be mistaken for a source name.

```bash
find . -name '*.log' -print0 | safearg --rules 1 'files=stdin0' -- rm {files}

UPLOAD='photo.jpg' safearg --rules 1 'file=env:UPLOAD' -- chmod 640 {file}

SORT=largest safearg --rules 1 'files=glob:*' \
  'order=choice:SORT:newest=-t,largest=-S' -- ls -ld {order} {files}
```

### Rules version 1

1. A relative filename gets `./` in front, unless it already starts with `./`.
   Absolute paths stay as they are.
2. Each filename becomes exactly one argument. It is never split or expanded
   again.
3. A placeholder must be a whole argument after the command name.
   `{files} x` and `rm -{files}` are blocked.
4. Undeclared, duplicate and unused placeholders are errors. `{{print}}` passes
   a literal `{print}`, which `awk` programs need.
5. Paths from `env:` and `stdin0` must resolve, symlinks included, to somewhere
   inside `--root` (default: the current folder). `glob:` patterns are typed by
   the admin, so this check does not apply to them.
6. No matches, an empty name, an unset variable or a missing file is an error.
7. Patterns skip hidden files unless they start with a dot. Matches are sorted
   by byte value.
8. If anything is blocked, nothing runs.

### Running the command

- Find the program in `PATH`, then call `execve` directly. Do not use `execvp`:
  it can fall back to `/bin/sh` for a file it does not recognise.
- Handle filenames as raw bytes, because Unix names need not be valid UTF-8.
- With `stdin0`, give the command `/dev/null` as its stdin.
- Escape control characters in messages, so a filename cannot affect the
  terminal.
- If the argument list is too long, fail before running anything.

| Exit code | Meaning |
|---|---|
| 125 | `safearg` blocked the call or had an error |
| 126 | Command found but could not be started |
| 127 | Command not found |
| Other | The command's own exit code |

A command can also return 125-127 itself, so callers should read stderr too.

### Version agreement

`--rules N` states which rules the caller expects. An unsupported number is
blocked, with no fallback. The number changes only when existing behaviour
changes, separately from the release version. It is optional when typing by
hand (the newest is used); scripts and APIs should always include it.

### Technology

Rust, as one binary with few dependencies and static Linux builds. Suggested
modules: `cli`, `template`, `source`, `path`, `exec`, `message`.

## 3. Commands

These are **tested** commands, not separate rule sets. Other commands still run,
but the project makes no claim about them.

| Version | Commands added | Total |
|---|---|---|
| 0.1 | `tar` `rm` `cp` `mv` `chmod` `chown` `cat` `grep` `ls` `gzip` | 10 |
| 0.2 | `ln` `touch` `chgrp` `head` `tail` `wc` `sort` `diff` `stat` `file` `du` `bzip2` `xz` `zip` `unzip` `rsync` | 26 |
| 0.3 | `mkdir` `rmdir` `readlink` `realpath` `cut` `uniq` `cmp` `sed` `awk` `sha256sum` `cksum` `tee` `split` `zstd` | 40 |

Where a system lacks a command, record it as "not available", not as passed.

**Needs care:**

- `uniq`, `cp`, `mv`, `ln`, `zip`: position decides which file is written to.
- `env`, `xargs`, `sudo`, `sh` and other launchers: keep off the list, because
  they treat arguments as commands or settings.
- `curl`, `git`: leave for later, because many arguments are not filenames.

## 4. Releases

### v0.1: prove the idea

- [ ] Command line, placeholders and all version 1 rules
- [ ] `glob:`, `stdin0` and `env:`
- [ ] `--rules 1`, `--root` and `--dry-run`
- [ ] Direct execution and exit codes
- [ ] 10 commands tested on Ubuntu, Alpine and macOS
- [ ] README with three real attacks, the limits above and how to report a bypass

**Done when:** every v0.1 test passes on all three systems, and someone outside
the project has tried to break it.

**Then stop and ask:** publish it, invite bypasses, and ask admins where they
would use it. Continue if people describe specific uses.

### v0.2: options and more commands

- [ ] `choice:` for options. Each key maps to exactly one argument.
- [ ] `--batch`, to split long file lists over several runs as `xargs` does
- [ ] 26 commands tested
- [ ] `--supports`, printing rules versions, sources and tested commands as JSON
- [ ] FreeBSD tests

**Done when:** no caller-supplied text can reach the command through `choice:`.

### v0.3: output files and small devices

- [ ] `new:` for paths that do not exist yet. The parent folder must be inside
      `--root`.
- [ ] 40 commands tested
- [ ] ARM and MIPS builds, tested on OpenWrt, with a binary size target
- [ ] OpenBSD tests
- [ ] Homebrew and Linux packages

**Done when:** the commands present on an OpenWrt device pass their tests.

### v0.4: safe pipelines, only if users ask

- [ ] `:::` between steps, with no shell involved
- [ ] Check every step before starting any
- [ ] Return failure if any step fails

```bash
safearg --rules 1 'files=glob:*.log' -- cat {files} ::: grep error ::: sort
```

This solves one problem with `|`: when `safearg` blocks the first step, the
shell still runs the later ones with empty input. A step that fails after
starting can still leave partial output.

### v1.0: stable promise

- [ ] Rules version 1 frozen
- [ ] Independent security review, with findings fixed
- [ ] No known bypass open
- [ ] Signed releases, man page and shell completion

## 5. Test plan

### Hostile filenames

Use one shared set in every layer:

| Group | Examples |
|---|---|
| Options | `-rf`, `--help`, `--`, `-` |
| tar attack | `--checkpoint=1`, `--checkpoint-action=exec=sh evil.sh` |
| Shell characters | `a;id`, `$(id)`, `` `id` ``, `a&b`, `a\|b`, `*`, quotes |
| Whitespace | spaces, tabs, newlines, leading and trailing spaces |
| Special meaning | `host:file`, `a=b`, `@list`, `[ab].txt`, `{files}` |
| Encoding | invalid UTF-8, terminal escape codes, very long names |

macOS rejects some invalid UTF-8 names. Skip those there and say so in the
results.

### Test layers

1. **Unit tests:** every rule in section 2, both allowed and blocked.
2. **Argument tests:** run a small helper program that prints the arguments it
   received, and compare them byte for byte. This is the main proof of the
   promise.
3. **Property tests:** for random filenames, each one becomes exactly one
   argument, never starts with `-`, and still refers to the same file.
4. **Real command tests:** see below.
5. **Fuzzing:** random command lines, placeholders and `stdin0` input. No
   crashes, and nothing runs after an error.

### Testing each command

For every command on every system, in a new temporary folder:

1. Create the hostile files plus one marker file that must not change.
2. Run the command through `safearg`.
3. Check that the right files were affected, the marker is intact, and no
   attack ran.
4. Record the system and the command's version.

Where a real attack is known, **run it without `safearg` first and check that it
works**. Otherwise a passing test might only mean the attack was broken.

### Cases that must be blocked

| Case | Expected |
|---|---|
| `--rules 99` | 125, nothing runs |
| Pattern with no matches | 125, nothing runs |
| Undeclared, unused or duplicate placeholder | 125, nothing runs |
| `rm -{files}`, or a placeholder as the command | 125, nothing runs |
| `env:` value `../../etc/passwd` or `/etc/passwd` | 125, nothing runs |
| `env:` value that is a symlink leading outside `--root` | 125, nothing runs |
| One bad name among many in `stdin0` | 125, nothing runs |
| Unknown `choice:` key, or a raw option such as `-R` | 125, nothing runs |
| Executable text file with no `#!` line | 126, no shell started |

### Test systems

| System | Command family | From |
|---|---|---|
| Ubuntu | GNU | 0.1 |
| Alpine | BusyBox | 0.1 |
| macOS | BSD and Apple | 0.1 |
| FreeBSD | BSD | 0.2 |
| OpenBSD | BSD | 0.3 |
| OpenWrt | BusyBox on ARM or MIPS | 0.3 |

Run layers 1-4 on every change for Ubuntu, Alpine and macOS. Run fuzzing and the
other systems nightly and before each release. Every reported bypass becomes a
permanent test before it is fixed.

## 6. Risks

| Risk | Response |
|---|---|
| "I can just write `./*`" | Show the `stdin0`, `env:` and `choice:` cases, where that is not enough |
| A bypass is found | Narrow promise, clear limits, quick fix and a permanent test |
| People expect full injection protection | State the limits near the top of the README |
| Scope grows into a shell | No shell parsing, ever |

## 7. Open questions

- Should one bad name in `stdin0` block the whole run, as planned, or should a
  `--skip-blocked` option exist? Blocking is safer, but lets an attacker stop a
  job with one bad file.
- Which licence?
- Is the name still free? On 2026-12-23, `safearg` was unused on crates.io, npm
  and PyPI. Homebrew, Linux packages and trademarks were not checked.
