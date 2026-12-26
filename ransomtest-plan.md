# ransomtest: will this program ruin my files?

Status: working prototype in `prototypes/ransomtest`. Written 2026-12-24.
Replaces the encryption scanner idea; [snapcheck](snapcheck-plan.md) stays separate.

> **Give a suspicious program fake files and see what it does to them.**

1. **Scan:** look inside without running it, for encryption code, code that walks
   through folders, commands that delete backups, and ransom notes.
2. **Simulate:** run it in an emulator that answers its system calls, with fake files
   and a fake clock, then check the damage.

It works with homemade encryption, because it judges the result.

## Prototype results

Only step 2 is built. It uses the [Qiling](https://github.com/qilingframework/qiling)
emulator, 50 decoy files and no network. The attack samples are our own harmless
programs, not real ransomware.

| Program | Result | Correct? |
|---|---|---|
| Fake ransomware, first waits 3 hours | **Dangerous:** 50 of 50 files ruined | Yes, in 0.4 s; the fake clock skipped the wait |
| Fake ransomware that writes `.locked` copies and deletes originals | **Dangerous:** 50 replaced by unknown data | Yes |
| Program that only reads | Nothing seen | Yes |
| Program that edits text files | Nothing seen, 10 files changed | Yes |
| `sha256sum` | Nothing seen; its checksum was correct | Yes |
| `sed -i` | Nothing seen, 2 files changed | Yes |
| `gzip -r` | **Suspicious:** 50 originals replaced by valid archives | False alarm |
| `cp` | **Couldn't finish** | Honest: an emulator error stopped it |

**What we learned**

- The idea works for simple Linux programs.
- Missing system calls are the main work. Seven had to be added for these programs,
  and `cp` still fails.
- "Couldn't finish" must stay separate from "nothing seen".
- Tools that replace files legitimately need a gentler message, such as "replaced 50
  files with valid gzip archives".

## Limits to state clearly

- "Nothing seen" never means safe. A program can detect the emulator, wait for a
  server, or need a certain date or folder.
- Qiling performs file operations on a real temporary folder. For real malware, the
  emulator must run in a locked-down process, and preferably a separate machine.
- Most ransomware targets Windows. Qiling can emulate Windows programs, but this is
  untested here and needs Windows system files.
- Scripts need an emulated shell or Python and all the programs they start.

## Versions

**v0.1: simple Linux programs**
- [ ] Results: dangerous, suspicious, nothing seen, couldn't finish, with reasons
- [ ] Memory-only fake files, so no real folder is touched
- [ ] Locked-down process around the emulator
- [ ] 100 common Linux programs tested

*Done when* at least 80 of the 100 finish, none is called dangerous, and all fake
attacks are found.

**v0.2: scan and scripts**
- [ ] Step 1, starting with existing rules from [capa](https://github.com/mandiant/capa)
- [ ] Shell and Python scripts

**v0.3: Windows programs**
- [ ] First check whether enough programs finish to be useful. Stop if not

## Test plan

- **Attacks (all harmless, decoys only):** strong and homemade ciphers, partial
  encryption, renaming, slow encryption, several processes, deleting without
  encrypting.
- **Hiding:** long waits, checking the date, looking for an emulator, needing network.
- **Ordinary programs:** archivers, editors, photo converters, backup and encryption
  tools. These cause the most likely false alarms.
- **Containment:** try to read or write outside the fake files, open the network or
  start real programs.
- **Real ransomware:** only later, by someone experienced, on an isolated machine.

## Similar tools

Malware sandboxes such as CAPE and ANY.RUN run suspicious files for analysts, and
Speakeasy emulates Windows malware. `ransomtest` answers one simple question for
ordinary admins. This comparison is from general knowledge, not a full survey.
