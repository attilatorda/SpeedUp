# safearg: plan v2 and command risk report

Data collected on 2026-12-24. Replaces `safearg-plan.md`.

> **Filenames are never options, and options only come from your list.**

**What changed from the first plan**

- Four settings are now mandatory in every call (section 7).
- Names can be passed at the end of the line, after `--data` (section 8).
- `--each` and `--where` replace simple loops (section 8).
- A new section compares `safearg` with similar tools (section 12).
- `safearg scan` and `safearg fix` check existing scripts (section 8).
- An optional filter limits which characters filenames may contain (section 7).
- A bad filename can stop the job or be skipped; the caller must say which.
- The first commands to support were chosen from the evidence below.

# Part A: Command risk report

## 1. Main findings

1. **The problem is real.** With 21 of the 22 commands, a hostile filename
   changed what the command did. In five of them (`tar`, `rsync`, `zip`,
   `split`, `sed`) it ran the attacker's script.
2. **`./` stopped all 21 test attacks.** `rm` was not run; its risk is documented
   in a [2014 paper](https://www.exploit-db.com/papers/33930).
3. **Command CVE counts mostly measure something else.** They cover memory
   errors, unsafe extraction and symlink races. In our review, no CVE filed
   against the listed packages was one that `./` would clearly have prevented.
4. **The matching CVEs are filed against the programs that call these commands.**
   Evince, Atril and Xreader each let a filename inside a comic-book archive
   become a `tar` option that ran code.
5. **Reports of this type are rising.** A keyword search of Debian's CVE data
   found 38 option-injection entries, 15 of them published in 2026. Better
   reporting may explain part of that.

**What this means for the pitch:** do not claim that `safearg` prevents the CVEs
in section 2. Claim that it stops filenames from becoming options, and use the
cases in section 4 as proof.

## 2. The 22 commands

### How to read the table

- **Family:** GNU commands usually run on Linux. macOS and the BSDs often ship
  different programs with the same name, which this report does not count.
- **CVEs:** entries in Debian's data for the package. For coreutils commands,
  only entries naming that command are counted.
- **First / latest:** publication dates of known vulnerabilities. They are not
  dates of attacks. "First" is the earliest we found, not proof that none came
  before.
- **In scripts:** share of 1,508 shell scripts that use the command (section 5).

| Command | Package | CVEs | First | Latest | In scripts |
|---|---|---|---|---|---|
| `tar` | tar | 17 | 1997 [a] | 2026-08-03 | 0.2% |
| `rsync` | rsync | 70 | 2003-12-15 | 2026-11-03 | 0.2% |
| `zip` | zip | 3 | 2005-03-01 | 2026-11-17 | 0.1% |
| `unzip` | unzip | 19 | 2001-07-12 [a] | 2022-08-24 | 0% |
| `gzip` | gzip | 16 | 1999-12-31 | 2026-06-29 | 0.2% |
| `bzip2` | bzip2 | 9 | 2005-05-02 | 2026-05-28 | 0% |
| `xz` | xz-utils | 4 | 2022-08-31 | 2026-04-02 | 0% |
| `rm` | coreutils | 1 | 2002-07-26 [a] | 2017-09-20 | 18.5% |
| `cp` | coreutils | 1 | 2008-01-31 | 2008-01-31 | 3.1% |
| `mv` | coreutils | 0 | 2002-07-26 [a] | 2002-07-26 [a] | 2.2% |
| `ln` | coreutils | 0 | none found | none found | 1.8% |
| `chmod` | coreutils | 0 | none found | none found | 4.2% |
| `chown` | coreutils | 1 | 2018-01-04 | 2018-01-04 | 1.8% |
| `cat` | coreutils | 0 | none found | none found | 12.5% |
| `ls` | coreutils | 2 | 2003-11-17 | 2003-11-17 | 1.8% |
| `sort` | coreutils | 1 | 2025-05-27 | 2025-05-27 | 0.8% |
| `split` | coreutils | 1 | 2024-02-06 | 2024-02-06 | 0% |
| `grep` | grep | 2 | 2013-01-03 | 2015-02-12 | 6.2% |
| `sed` | sed | 1 | 2026-04-20 | 2026-04-20 | 18.2% |
| `awk` | gawk | 5 | 2023-09-25 | 2026-07-13 | 1.7% |
| `file` | file | 41 | 2003-03-18 | 2023-08-22 | 0.5% |
| `diff` | diffutils | 1 | 2026-07-22 | 2026-07-22 | 2.3% |

[a] Taken from NVD because Debian's data starts later: CVE-1999-0202 (`tar`),
CVE-2001-1268 (`unzip`) and CVE-2002-0435 (`rm` and `mv`, then in GNU fileutils).
These are not in the CVE count. NVD gives CVE-1999-0202 the date 1997-01-01,
which looks like a placeholder.

**Notes**

- **rsync** has 45 entries published in 2026, including four that look like
  duplicates. The 70 above leaves those out, but includes four inherited from
  zlib.
- **Rust coreutils** (uutils) is a separate rewrite with its own CVEs, published
  2026-04-22. They include entries for `rm`, `cp`, `mv`, `ln`, `chmod`, `chown`,
  `sort` and `split`. Test it as its own command family.
- **BusyBox** also has its own code and a long CVE list, including `tar` and
  `awk` problems in 2026.
- **xz:** CVE-2024-3094 (2024-03-29) was a deliberate backdoor in the released
  source files. `safearg` cannot help with that kind of problem.

## 3. Option injection tests

Each command was given a hostile filename in a new temporary folder, first bare
and then with `./`. Every bare attack below worked, and every `./` version was
harmless.

| Command | Version tested | Hostile filename | Effect without `./` |
|---|---|---|---|
| `tar` | 1.35 | `--checkpoint-action=exec=sh evil.sh` [b] | **Runs code** |
| `rsync` | 3.2.8 | `-e sh evil.sh` | **Runs code** |
| `zip` | 3.0 | `-TTsh evil.sh` [b] | **Runs code** |
| `split` | 9.4 | `--filter=sh evil.sh` | **Runs code** |
| `sed` | 4.9 | `-e1e sh evil.sh` | **Runs code** |
| `sort` | 9.4 | `-ob.txt` | Overwrites another file |
| `chmod` | 9.4 | `--reference=sub` | Sets the wrong permissions |
| `chown` | 9.4 | `--reference=sub` | Sets the wrong owner |
| `cp` `mv` `ln` | 9.4 | `--target-directory=sub` | Sends files to the wrong folder |
| `grep` | 3.11 | `-fsecret` | Uses another file as its patterns |
| `file` | 5.45 | `-fsecret` | Shows another file's contents |
| `xz` | 5.4.5 | `--files=secret` | Shows another file's contents |
| `diff` | 3.10 | `--to-file=secret` | Shows another file's contents |
| `gzip` | 1.12 | `-c` | Prints output, creates no archive |
| `bzip2` | 1.0.8 | `-c` | Prints output, creates no archive |
| `unzip` | 6.00 | `-dsub` | Does not open the archive |
| `awk` | mawk 1.3.4 | `FS=x` [c] | Skips the file, changes a setting |
| `cat` | 9.4 | `-n` | Changes the output |
| `ls` | 9.4 | `-l` | Changes the output |
| `rm` | not run | `-rf` | Deletes folders (2014 paper) |

[b] Needs a second file as well: `--checkpoint=1` for `tar`, `-T` for `zip`.
[c] Not an option: `awk` reads `name=value` as a variable. `./` fixes this too.

**Limits:** Ubuntu 24.04 only, with one attack per command. macOS, BusyBox and
Rust coreutils are untested.

## 4. Incidents that match safearg

| Published | Program | CVE | What happened | Would `./` help? |
|---|---|---|---|---|
| 2017-09-05 | Evince, Atril | CVE-2017-1000083 | Name in an archive became a `tar` option and ran code | Yes, for this mechanism |
| 2024-01-12 | Atril | CVE-2023-51698 | Command injection through a crafted comic-book archive | Likely |
| 2024-05-03 | Xreader | CVE-2023-44452 | Argument injection through a crafted comic-book archive | Likely |

These programs would have had to call `tar` through `safearg`, or apply the same
rule. Names inside an archive are also not files on disk, so v0.1 would reject
them. Supporting archive member names is an open question.

**Where `./` does not help**

| CVE | Command | Why not |
|---|---|---|
| CVE-2005-0758, CVE-2022-1271 | `zgrep` (gzip); the second also affects xz | The script mishandles special characters inside the name |
| CVE-2026-130335 | `zip -T` | Shell characters in the name reach a shell. One simple attempt on Ubuntu did not trigger it |
| CVE-2026-53790 | `rsync` before 3.5.0 | Bad input in hostnames and environment variables |

Keep `zgrep` and `xzgrep` off the supported list, and warn about `zip -T`.

**Known exploitation:** none of the CVEs in section 2's package data is in CISA's
list of exploited vulnerabilities (version 2026.12.23, 1,867 entries). Absence
does not prove that nobody was attacked. Five entries there are tagged as
argument injection (CWE-88), all in other products. The clearest is
CVE-2026-24061 in GNU telnetd, added 2026-01-26, where a value starting with
`-f` allowed a login bypass.

## 5. How often the commands are used

There is no count of how often people run each command. These are three partial
measures.

**Shell scripts.** We scanned 1,508 unique shell scripts from 2,359 randomly
chosen Ubuntu 24.04 packages under 400 KB. Packaging scripts are mostly
generated, which raises `rm` and `sed`; `tar`, `zip` and `rsync` are probably
more common in backup and deployment scripts. `find` (12.2%) and `xargs` (10.7%)
were also common, which supports the `stdin0` feature.

**Debian popularity contest**, 297,832 volunteer systems, 2026-12-23:

| Package | Installed | Used regularly |
|---|---|---|
| coreutils | 100% | 92% |
| tar | 100% | 92% |
| gzip | 100% | 91% |
| diffutils | 100% | 91% |
| grep | 100% | 80% |
| sed | 100% | 79% |
| xz-utils | 98% | 33% |
| file | 98% | 31% |
| bzip2 | 97% | 16% |
| unzip | 74% | 13% |
| rsync | 54% | 22% |
| zip | 35% | 5% |
| gawk | 29% | 25% |

"Used regularly" is Debian's estimate from file access times.

**Homebrew installs**, 2025-12-24 to 2026-12-24. These include installs pulled in
by other packages, and exclude the versions built into macOS: xz 4,062,543;
coreutils 978,488; bzip2 922,277; unzip 457,397; gnu-tar 311,230;
rsync 162,360; gnu-sed 114,223; zip 66,835; gawk 58,556; grep 46,106;
diffutils 15,984; gzip 7,521; file 5,508.

## 6. Versions

"Open" counts CVEs that Debian's tracker lists as unfixed in its development
release (sid). Some are minor or disputed.

| Package | Homebrew | Debian 13 | Debian sid | Open |
|---|---|---|---|---|
| tar | 1.35 | 1.35 | 1.35 | 4 |
| rsync | 3.5.2 | 3.5.0 | 3.5.2 | 0 |
| zip | 3.0 | 3.0 | 3.0 | 0 |
| unzip | 6.0 | 6.0 | 6.0 | 1 |
| gzip | 1.15 | 1.13 | 1.14 | 0 |
| bzip2 | 1.0.8 | 1.0.8 | 1.0.8 | 0 |
| xz | 5.8.5 | 5.8.1 | 5.8.5 | 0 |
| coreutils | 9.13 | 9.7 | 9.12 | 4 |
| sed | 4.10 | 4.9 | 4.9 | 0 |
| grep | 3.12 | 3.11 | 3.12 | 0 |
| gawk | 5.4.2 | 5.2.1 | 5.3.2 | 4 |
| diffutils | 3.12 | 3.10 | 3.12 | 1 |
| file | 5.48 | 5.46 | 5.47 | 0 |

Distributions fix security bugs without changing the main version number, so an
older number does not mean an unpatched package.

# Part B: Implementation plan

## 7. Mandatory settings

Every call must state all four. If one is missing, nothing runs. There are no
defaults, so a script always shows what it will do.

| Setting | Values | Meaning |
|---|---|---|
| `--rules` | `1` | Rules version the caller expects. Unsupported numbers are blocked |
| `--on-bad` | `stop`, `skip` | On a bad filename, run nothing, or leave it out and continue |
| `--log` | `quiet`, `stderr`, `syslog` | Where `safearg` reports problems |
| `--exit` | `command`, `strict` | Return the command's exit code, or 123 if names were skipped and the command itself succeeded |

```bash
safearg --rules 1 --on-bad skip --log syslog --exit strict \
  'files=glob:*' -- tar czf /backups/uploads.tgz {files}
```

**Why names, not one number made of bits:** a value such as `5` is unreadable in a
script and easy to get wrong, and bits allow contradictions such as quiet and
loud logging together. Each named setting takes exactly one value. New settings
can be added in a later rules version.

**Details**

- `skip` covers bad filenames only. Mistakes in the call itself, such as an
  unknown placeholder, always stop.
- If every name is skipped, nothing runs.
- `quiet` hides `safearg`'s messages, not the command's. With `skip` and
  `--exit command`, skipped files leave no trace, so the README must warn about
  that combination.
- A name that merely looks like an option is not bad. It gets `./` and is used.

### Name filter (optional)

`--names` sets which characters a filename may contain. A name that fails is a bad
name, so `--on-bad` decides what happens.

| Level | Allows |
|---|---|
| `any` | Every name the system allows |
| `text` (default) | Valid UTF-8 without control characters (newline, tab, terminal codes), invisible characters or text-direction controls |
| `portable` | Only `A-Z a-z 0-9 . _ -` |

This adds a second layer where `./` does not help. `text` blocks the multi-line
names behind CVE-2022-1271, and `portable` also blocks shell characters, as in
CVE-2026-130335. It does not make those commands safe in general.

- It checks every part of an `env:`, `stdin0` or `args` path, and the parts of a path
  that a `glob:` pattern filled in. Text typed by the admin is not checked.
- `text` allows accents, other alphabets, emoji and spaces. Some emoji and
  scripts need invisible joining characters, so the exact list must be tested
  with real names and then fixed as part of rules version 1.
- It does not detect look-alike letters, such as Latin and Cyrillic `a`.
- There is no length setting. Systems already limit names, usually to 255 bytes,
  and a second limit would mostly reject valid files.

## 8. Design

### Placeholders

```
safearg SETTINGS [OPTION]... NAME=SOURCE... -- COMMAND [ARG | {NAME}]... [--data VALUE...]
```

| Source | Meaning | Version |
|---|---|---|
| `glob:PATTERN` | Files matching a pattern typed by the admin | 0.1 |
| `stdin0` | Filenames from stdin, separated by zero bytes | 0.1 |
| `env:VAR` | One existing file, named in an environment variable | 0.1 |
| `args` | Existing files, listed after `--data` at the end of the line | 0.1 |
| `choice:VAR:key=ARG,...` | One argument from the admin's list, selected by key | 0.2 |
| `new:VAR` | One path that may not exist yet, for output files | 0.3 |

### How names reach safearg

`safearg` must not become a victim itself. Untrusted names should not be on its
command line at all: use `glob:`, `stdin0` or `env:`. If a script already has them in
a list, they go last, after a fixed marker:

```bash
safearg SETTINGS 'files=args' -- rm {files} --data "$@"
```

- Everything after the first `--data` is a filename, even `--log`, `--` or another
  `--data`. Nothing after it can change a setting or the command.
- The marker has this meaning only when a placeholder uses `args`. Only one may.
  A command that needs its own `--data` option must use another source.
- A missing marker or an empty list is an error.
- `"$@"` needs its quotes, or the shell splits names that contain spaces.
- The marker must be typed by the admin. If it is forgotten, a hostile list could
  supply its own `--data`, and the names before it would be read as part of the
  command. `safearg` cannot detect this, so `scan` should.
- Placing names last does not stop shell injection. If a program pastes untrusted
  text into a shell command, the shell acts on it before `safearg` starts. Programs
  should start `safearg` directly with a list of arguments.

### Rules version 1

1. A relative filename gets `./` in front, unless it already has it. Absolute
   paths stay as they are.
2. Each filename becomes exactly one argument, never split or expanded again.
3. A placeholder must be a whole argument after the command name.
4. Undeclared, duplicate and unused placeholders are errors. `{{print}}` passes a
   literal `{print}`.
5. Paths from `env:`, `stdin0` and `args` must resolve, symlinks included, to somewhere
   inside `--root` (default: the current folder). Otherwise the name is bad.
6. An empty name, a missing file or a name that fails `--names` is a bad name. No matches or an unset variable
   is an error.
7. Patterns skip hidden files unless they start with a dot. Matches are sorted by
   byte value.

### Running the command

- Find the program in `PATH` and call `execve` directly. Do not use `execvp`,
  which can fall back to `/bin/sh`.
- Handle names as raw bytes, and escape control characters in messages.
- With `stdin0`, give the command `/dev/null` as its stdin.
- With `--exit strict` or `--each`, stay running so the exit code can be set. If
  names were skipped and a run also failed, report the failure.
- If the argument list is too long, fail before running anything.

| Exit code | Meaning |
|---|---|
| 123 | Command succeeded, but names were skipped (`--exit strict`) |
| 124 | At least one run failed (`--each --on-fail continue`) |
| 125 | `safearg` blocked the call or had an error |
| 126 | Command found but could not be started |
| 127 | Command not found |
| Other | The command's own exit code |

A command can return 123-127 itself, so callers that need certainty should also
read the log.

### Replacing loops

Two options cover the most common script loop: pick some files, then run a command
on each one.

```bash
# Common, but breaks on spaces and lets a filename become an option
for f in $(find . -name '*.log' -size +100M -mtime +30); do gzip $f; done

# Similar job in the current folder, without the loop
safearg --rules 1 --on-bad skip --log stderr --exit strict \
  --where 'size > 100M and age > 30d' --each --on-fail continue \
  'files=glob:*.log' -- gzip {files}
```

**`--each` (v0.2)** runs the command once per file.

- It needs `--on-fail stop` or `--on-fail continue`, which says what happens when
  one run fails. Like the mandatory settings, it has no default.
- With `stop`, the failing command's exit code is returned. With `continue`, the
  result is 124 if any run failed.
- Runs happen one at a time, in sorted order.
- Only one placeholder may hold several files, and `--batch` cannot be combined
  with it.

**`--where` (v0.3)** keeps only the files that match a query.

| Part | Allowed |
|---|---|
| Fields | `name`, `size`, `age` (since last change), `type`, `owner` |
| Comparisons | `=` `!=` `<` `>` `<=` `>=`, and `like` for name patterns |
| Joining | `and`, `or`, `not`, brackets |

- The query only filters. It cannot run code, read file contents or use variables.
- The list is fixed before the first run, and `--dry-run` shows it.
- A symlink is judged as a link, not by the file it points to.
- If no file matches, that is an error, as with any empty list.
- A file can still change between the check and its run.

There will be no nesting, no `if` and no user variables. Anyone who needs more
should use a real programming language.

### Checking existing scripts

Two subcommands help people adopt `safearg` in scripts they already have. They
read scripts but never run them.

| Command | What it does | Version |
|---|---|---|
| `safearg scan PATH...` | Lists risky lines and says why. Changes nothing | 0.2 |
| `safearg fix PATH...` | Shows suggested changes as a diff. Changes nothing | 0.3 |
| `safearg fix --write PATH...` | Applies the changes and keeps a backup of each file | 0.3 |

```
$ safearg scan /opt/scripts
/opt/scripts/backup.sh:12: risky: tar czf /backups/uploads.tgz *
  A filename starting with "-" can become a tar option and run code.
```

- `scan` looks for supported commands given a bare `*` or an unquoted variable,
  for `ls` or `find` output piped to `xargs` without zero-byte separators, and for
  `safearg` calls that use `args` without a typed `--data`.
- `fix` rewrites only simple patterns it fully understands. It reports everything
  else for a person to check, because a wrong rewrite could quietly break a
  working script.
- `fix` needs `--on-bad`, `--log` and `--exit` from the user, and writes them into
  each new `safearg` call. It never chooses them itself.
- `--write` keeps the file's owner and permissions, and does not follow symlinks.
- Use an existing shell parser. If a file cannot be parsed, report it and leave it
  alone. This parser is never used when `safearg` runs a command.
- `scan` exits with 0 if it finds nothing, 1 if it finds risky lines and 125 on an
  error, so it can be used in CI.
- A clean scan does not prove that a script is safe.
- To run a program that is itself called `scan` or `fix`, put it after `--` as
  usual. Only the first word after `safearg` is read as a subcommand.

### Out of scope

- Windows, and parsing shell syntax when running a command.
- Making the command itself safe: `sh {file}` still runs the script.
- Text pasted into the shell line that calls `safearg`.
- Bugs inside the command, which includes most CVEs in section 2.
- Badly placed placeholders, such as `cp {files}` with no destination.
- Another process swapping files between the check and the run.

**Technology:** Rust, as one binary with few dependencies.

## 9. Command order

The first ten are the ones where a hostile name does the most damage.

| Version | Commands added | Total |
|---|---|---|
| 0.1 | `tar` `rsync` `zip` `sed` `sort` `rm` `cp` `mv` `chmod` `chown` | 10 |
| 0.2 | `split` `ln` `grep` `file` `xz` `diff` `gzip` `bzip2` `unzip` `awk` `cat` `ls` | 22 |
| 0.3 | `touch` `chgrp` `head` `tail` `wc` `stat` `du` `mkdir` `rmdir` `readlink` `realpath` `cut` `uniq` `cmp` `sha256sum` `cksum` `tee` `zstd` | 40 |

Other commands still run, but the project makes no claim about them. Keep `env`,
`xargs`, `sudo`, `sh`, `zgrep` and `xzgrep` off the list.

## 10. Releases

**v0.1: prove the idea**
- [ ] Mandatory settings, rules version 1, `--names`, `--root`, `--dry-run`
- [ ] `glob:`, `stdin0`, `env:`, `args`
- [ ] 10 commands tested on Ubuntu, Alpine and macOS
- [ ] README with the attacks from section 3 and the limits from section 8

*Done when* all tests pass on the three systems and an outsider has tried to break
it. *Then stop:* publish, ask for bypasses and real uses, and continue only if
people have them.

**v0.2: options and all 22 commands**
- [ ] `choice:`, `--batch` for long lists, `--supports` as JSON
- [ ] `safearg scan`
- [ ] `--each` and `--on-fail`
- [ ] FreeBSD and Rust coreutils tests

*Done when* no caller-supplied text can reach the command through `choice:`, and
`scan` has been checked by hand against a set of real scripts.

**v0.3: output files and small devices**
- [ ] `new:`, 40 commands, OpenBSD tests
- [ ] `safearg fix`, only if `scan` proved accurate in v0.2
- [ ] `--where`
- [ ] ARM and MIPS builds tested on OpenWrt, Homebrew and Linux packages

*Done when* the commands present on an OpenWrt device pass their tests.

**v0.4: pipelines, only if users ask**
- [ ] `:::` between steps, checking every step before starting any

**v1.0: stable promise**
- [ ] Rules version 1 frozen, outside security review, no known bypass open
- [ ] Signed releases and a man page

## 11. Test plan

**Hostile names:** options (`-rf`, `--`, `-`), every name in section 3, shell
characters, spaces, tabs, newlines, `host:file`, `a=b`, `@list`, `{files}`,
invalid UTF-8, terminal codes and very long names.

**Layers**

1. **Unit tests** for every rule, allowed and blocked.
2. **Argument tests** with a helper program that prints what it received, compared
   byte for byte. This is the main proof of the promise.
3. **Property tests:** any filename becomes one argument, never starts with `-`,
   and still refers to the same file.
4. **Attack tests** from section 3. Run each attack without `safearg` first and
   check that it works, so a pass means something.
5. **Fuzzing** of the command line and `stdin0`.

**Settings**

| Case | Expected |
|---|---|
| Any one of the four settings missing, repeated or unknown | 125, nothing runs |
| `--rules 99` | 125, nothing runs |
| One bad name of three, `--on-bad stop` | 125, nothing runs |
| Same, `skip` and `--exit command` | Runs with two files, command's exit code |
| Same, `skip` and `--exit strict`, command succeeds | Runs with two files, 123 |
| Same, but the command fails | The command's exit code |
| Every name bad, `skip` | 125, nothing runs |
| `--log quiet`, `stderr`, `syslog` | Message only in the chosen place |
| Newline or terminal code in a logged name | Escaped, one log line |

**Name filter**

| Name | `any` | `text` | `portable` |
|---|---|---|---|
| `photo-1.jpg` | Good | Good | Good |
| `árvíztűrő fotó.jpg` | Good | Good | Bad |
| `a;id`, `$(id)` | Good | Good | Bad |
| Contains a newline or terminal code | Good | Bad | Bad |
| Contains a text-direction control | Good | Bad | Bad |
| Invalid UTF-8 | Good | Bad | Bad |
| `--checkpoint=1` | Good | Good | Bad, because of `=` |
| `-rf` | Good, gets `./` | Good, gets `./` | Good, gets `./` |

**Blocking**

| Case | Expected |
|---|---|
| Undeclared, unused or duplicate placeholder, even with `skip` | 125 |
| `rm -{files}`, or a placeholder as the command | 125 |
| `env:` value `/etc/passwd` or `../../etc/passwd` | 125 |
| `env:` value that is a symlink leading outside `--root` | 125 |
| Unknown `choice:` key, or a raw option such as `-R` | 125 |
| Executable text file with no `#!` line | 126, no shell started |

**Names after `--data`**

| Case | Expected |
|---|---|
| Files named `--log`, `--on-bad`, `--` or `--data` after the marker | Used as filenames; settings and command unchanged |
| `args` without `--data`, or with no names after it | 125, nothing runs |
| Two placeholders using `args` | 125, nothing runs |
| `--data` in a command when no placeholder uses `args` | Passed to the command unchanged |
| Name outside `--root` | Bad name |

**Each and where**

| Case | Expected |
|---|---|
| `--each` without `--on-fail` | 125, nothing runs |
| Three files, the second run fails, `stop` | Two runs, failing command's code |
| Same, `continue` | Three runs, 124 |
| `--each` with two multi-file placeholders, or with `--batch` | 125, nothing runs |
| Hostile names with `--each` | One argument per run, never an option |
| Unknown field, bad unit or broken query | 125, nothing runs |
| Shell text in a query, such as `name = '$(id)'` | Compared as plain text |
| Sizes and ages exactly on the limit | Follow the comparison exactly |
| No file matches | 125, nothing runs |

**Scan and fix**

| Case | Expected |
|---|---|
| Known risky lines | Each one reported, with the right line number |
| Safe lines, such as `tar czf x.tgz ./*` | Not reported |
| Risky text inside a comment or quoted string | Not reported |
| Loops, functions, here-documents, `eval` | Never rewritten; reported if risky |
| `fix` without `--write` | No file changes |
| `fix --write` | Backup matches the original; owner and permissions kept |
| `fix --write` run twice | The second run changes nothing |
| File that cannot be parsed | Reported and unchanged |

Also run each original and fixed script on ordinary files and compare the results,
then on the hostile names and check that the attack fails. Measure false alarms
and missed lines on real scripts, and publish both numbers.

**Systems:** Ubuntu, Alpine and macOS on every change. FreeBSD and Rust coreutils
from v0.2, OpenBSD and OpenWrt from v0.3, nightly and before each release.

## 12. Similar tools

Parts of this idea already exist. We found no tool that combines them, but this was
a short search, not a full survey.

| Tool | What it does | Difference from `safearg` |
|---|---|---|
| `--` and `./*` | Stop names from being read as options | Built in and free, but easy to forget, and not every command accepts `--` |
| `find -exec`, `xargs -0` | Run a command on many files | Handle spaces and newlines; option safety depends on how they are written |
| GNU Parallel | Runs jobs from a list, many at once | Focused on speed; it builds commands for a shell |
| [fselect](https://github.com/jhspetersson/fselect) | Finds files with SQL-like queries | Very close to `--where`, with many more fields, but focused on finding files |
| [Nushell](https://www.nushell.sh/commands/docs/where.html), PowerShell | Shells with LINQ-like filters and loops | Powerful, but scripts must move to a new shell |
| [ShellCheck](https://www.shellcheck.net) | Finds risky shell code | Close to `scan`, with far more rules. Gives no protection while running |
| [Shellharden](https://github.com/anordal/shellharden) | Rewrites scripts with safer quoting | Close to `fix`. Quoting alone does not stop a name from becoming an option |
| `sudo` rules, `rbash` | Limit which commands may run | Control who runs what, not what a filename can do |

**What to do about it**

- Test ShellCheck and Shellharden on the same scripts before building `scan` and
  `fix`. If they already catch these problems, contribute to them or build on them.
- Compare `--where` with fselect before building it. Users can already pipe
  another tool's list into `stdin0`, so `--where` must be clearly easier.
- Name these tools in the README. It is honest, and it shows what is new:
  filename protection while the command runs, in scripts people already have.

## 13. Open questions

- Should `safearg` accept names inside an archive, which was the Evince case?
- Four mandatory settings are long to type by hand. Is a short preset worth it,
  or does that hide too much?
- Which licence?
- The name was unused on crates.io, npm and PyPI on 2026-12-23. Homebrew, Linux
  packages and trademarks were not checked.

## 14. Sources and method

- CVEs: [OSV](https://osv.dev) Debian export, cross-checked with the
  [Debian security tracker](https://security-tracker.debian.org/tracker/) and
  [NVD](https://nvd.nist.gov). Where the two Debian sources differ, the tracker
  also lists entries that do not affect Debian; section 2 leaves those out.
- Exploitation: [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog).
- Similar tools: project pages found by web search, plus general knowledge for
  GNU Parallel, PowerShell, `sudo`, `rbash` and the standard tools. None were
  tested here.
- Usage: [Debian popcon](https://popcon.debian.org),
  [Homebrew analytics](https://formulae.brew.sh/analytics/), and our own scan of
  3,000 sampled packages. 641 were not read, because of failed downloads or the
  time limit.
- The 38 option-injection entries come from a keyword search. They leave out
  about 20 near-identical 2017-2018 entries about the `BROWSER` variable. Treat
  the number as a rough guide.
