# billcheck: is this bill really for me?

Status: idea, not started. Working name, not checked. Written 2026-12-24.

> **Check who sent a bill and whether the bank account is right, before you pay.**

You enter your company and the suppliers you really buy from. When a bill arrives by
email, `billcheck` says whether it fits.

```
Invoice 2026-118, 482,000 HUF, "Kovács Papír Kft."
  Supplier known           yes
  Bank account             DIFFERENT from the last 7 bills     <- danger
  Sender domain            kovacs-papir.co, normally kovacspapir.hu
  In NAV Online Számla     not found
DO NOT PAY YET. Call the supplier on the number you already have.
```

## The checks, strongest first

| Check | Why it matters |
|---|---|
| **Bank account differs from earlier bills** | Catches the costliest trick, even if the supplier's real mailbox was hacked |
| **Unknown supplier, or nothing was ordered** | Catches invented bills |
| **Bill reported to the tax office** (Hungary) | See below |
| **Sender:** look-alike domain, different reply address, failed SPF, DKIM or DMARC | Catches imitators, but not a hacked real mailbox |
| **Company exists and tax number matches** | Catches careless fakes. Real company data can be copied |
| **Pressure or "our bank details have changed"** | Useful hint only |

**Weaker ideas:** sender IP addresses say little, because many firms share the same
mail providers. An internet search can add background, but should never decide.

**Neural network: later, if at all.** Simple rules explain themselves and need no
training data. A small model could later help read badly formatted bills.

## The Hungarian advantage

Hungary's NAV Online Számla system lets a company query invoices **issued to it**,
through an official interface with a technical user. A Hungarian supplier's bill that
is missing there deserves a question. This is a check most countries' tools cannot do.

It is a warning, not proof: reporting can be late, foreign bills are not there, and a
criminal could report a bill too. The exact rules must be checked in NAV's current
documentation.

Banks in euro countries have had to offer a check of account number against name since
9 October 2025. For EU countries outside the euro, including Hungary, the ECB lists 9
July 2027. Until then, the bank account check is especially useful in Hungary.

## Privacy and safety

- Runs on your own computer. Bills and supplier lists are not uploaded.
- Reads mail only. It never pays, replies or deletes.
- Never opens links in the mail. PDF files are read in a locked-down process.
- Never says "safe". The best result is "no problem found".
- A new or changed bank account must be confirmed by phone, using a number that was
  **not** in the email.

## Versions

**v0.1: one saved email or PDF**
- [ ] Your company and a supplier list with bank accounts and domains
- [ ] Bank account, sender and look-alike domain checks
- [ ] Clear reasons for every warning

*Done when* it catches every fake below and wrongly warns on fewer than 1 in 50 of
your own real bills.

**v0.2: Hungary**
- [ ] NAV lookup, and EU tax number check (VIES)
- [ ] Learn suppliers from bills already paid, after you confirm them

**v0.3: mailbox**
- [ ] Watch a mailbox and add a label or short report

## Test plan

| Bill | Expected |
|---|---|
| Real supplier, usual account | No problem found |
| Real supplier's real address, new account | Danger |
| Look-alike domain, or name right but address wrong | Danger |
| Unknown company | Warning |
| Copied bill with only the account changed | Danger |
| Account number differs only by spaces or format | No problem found |
| Known supplier with two confirmed accounts | No problem found |
| Scanned or unreadable bill | "Could not check", never "no problem" |
| NAV not available | Says that this check was skipped |

Use invented bills for testing, and never put real ones in the repository.

## Similar tools

A short search found
[supplier-iban-vies-ofac-firewall](https://github.com/Stayfinmatch/supplier-iban-vies-ofac-firewall),
which compares bank accounts and checks EU registers, and
[FraudShield](https://github.com/snehametkari1395/FraudShield), aimed at small
organisations. Larger companies use commercial services. We found none with a NAV
check, but this was not a full survey and none were tested.

**Best opening:** small Hungarian companies and their accountants, with a tool that
understands Hungarian bills and NAV.
