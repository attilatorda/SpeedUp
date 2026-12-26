# snapcheck: stop ransomware from destroying your backups

Status: plan, not started. Separate from [ransomtest](ransomtest-plan.md), which
tests a suspicious program. Working name, not yet checked
for availability. Written 2026-12-24.

> **Before you delete old backups, check that the new one is not ruined.**

Backup jobs delete old copies to save space. If ransomware encrypts your files, the
job backs up the ruined files and then deletes the last good copies. `snapcheck`
compares the new backup with the previous one and stops the cleanup if many files
have turned into unreadable data.

```bash
rsync -a /home/ /backups/new/
snapcheck /backups/previous /backups/new && delete-old-backups.sh
```

```
STOP: 1,204 of 1,310 changed files no longer match their file type
  photos/2024/beach.jpg    was JPEG, now unknown data
  docs/budget.xlsx         was ZIP/Office, now unknown data
```

## Why it does not search for encryption code

The first idea searched programs for encryption code. That needs heavy research,
and ordinary programs contain encryption too. `snapcheck` looks at the **damage**
instead. It does not matter whether the attacker used AES, elliptic curves or a
homemade cipher: a JPEG that no longer starts like a JPEG is ruined.

**Tested on 4,805 ordinary files** (26 file types from a Linux system). The first
4 KB of each was encrypted in memory with a strong cipher and with a homemade XOR
cipher:

| Check | Strong cipher found | Homemade cipher found | False alarms on clean files |
|---|---|---|---|
| File no longer matches its type | 100% | 100% | 17 files (0.4%) |
| Data looks random (entropy) | 100% | 45% | 539 files (11%) |

The type check is the better signal. Comparing with the previous backup should also
remove most false alarms, because those files already looked odd before. The test
had few photos and PDFs and no Office files or video, so those come next.

## How it decides

For each file that changed since the previous backup:

1. **Type lost:** it matched its type before and does not now. Main signal.
2. **Renamed in bulk:** many files gained the same new ending.
3. **Mass change or loss:** far more files changed or vanished than usual.
4. **Same new file in many folders,** as ransom notes often are.

It stops if type loss passes a limit, such as 20 files and 5% of changed files. The
other signals add detail and warnings. The limits are guesses until tested.

| Exit code | Meaning |
|---|---|
| 0 | Nothing suspicious |
| 1 | Suspicious: do not delete old backups |
| 2 | Check could not be completed: treat it as suspicious |

## Limits to state clearly

- It protects backups. It does not stop ransomware while it runs.
- An attacker who controls the backup server can remove `snapcheck`. Run it on the
  backup side, and keep one copy that cannot be changed.
- It can miss slow attacks, damage that skips the start of a file, and files that
  were deliberately given a valid start.
- Unknown file types get only the weaker checks.
- Stolen data is not detected.

## Versions

**v0.1: two folders**
- [ ] Compare two folders. Read only, never changes a file
- [ ] About 30 common types: photos, Office, PDF, video, archives, text
- [ ] Clear report, JSON output and the exit codes above
- [ ] Linux and macOS

*Done when* it catches every simulated attack below and stays quiet over 30 days of
normal backups on at least three real computers.

**v0.2: real backup tools**
- [ ] ZFS and Btrfs snapshots, and mounted restic and Borg backups
- [ ] Learn how much normally changes on this system
- [ ] Alerts by email or webhook

**v0.3: home servers**
- [ ] ARM builds and packages for common NAS systems
- [ ] Check the end and middle of files, not only the start

## Test plan

Attacks are simulated on **copies** in a temporary folder by a test script. No real
ransomware is needed.

| Test | Expected |
|---|---|
| All files encrypted, strong or homemade cipher | 1 |
| Only 5% of files encrypted | 1 |
| Files encrypted and renamed | 1 |
| Only the middle of each file encrypted | Missed in v0.1, caught in v0.3 |
| 500 new holiday photos | 0 |
| Large software update, or a folder moved | 0 |
| User encrypts one file on purpose | 0, listed in the report |
| Empty or missing previous backup, unreadable files | 2 |

## Similar tools

A short search found about ten small Linux projects that watch for ransomware
**live**, using decoy files and randomness checks. Several look like student or
early-stage work. We found **no ready-made open tool that checks a backup before old
ones are deleted**; guides suggest watching for sudden growth by hand. Large
commercial backup products offer similar checks. This was not a full survey.

**Who would use it:** people running home servers, small companies, and admins who
back up with rsync, restic, Borg, ZFS or Btrfs.
