# Crypto scanner: finding unknown encryption code

Status: approved as a research project, not started. No name yet.
Written 2026-12-24.

**Goal:** find encryption routines in programs, including homemade ones that match
no known signature, as one clue that a program may be ransomware.

## Verdict: yes, with a different key idea

The original idea was to look for modular division. A small test showed that this
signal is too weak on its own. Division instructions were counted in functions
compiled with GCC for x86-64, at `-O0` and `-O2` with the same result:

| Function | Encryption? | Division found |
|---|---|---|
| ChaCha quarter round | Yes | No |
| XTEA | Yes | No |
| Homemade XOR cipher | Yes | No |
| Homemade cipher with variable key length | Yes | Yes |
| Modular power, as in RSA | Yes | Yes, through a helper function |
| Modulo by a constant (65537) | Yes | No, the compiler replaced it |
| Hash table lookup | No | Yes |
| Average of a list | No | Yes |

- **Fast ciphers do not divide.** Ransomware normally encrypts files with a fast
  cipher such as AES or ChaCha20. RSA or elliptic curves usually protect only the
  key.
- **Ordinary code does.** Python's program file contains 1,464 division
  instructions and Git's 148.

Keep division as one feature among many. Better ones to add: many XOR, shift and
rotate operations, repeated rounds in a loop, large constant tables, and code that
mixes a key into a data buffer.

**Encryption is not proof of ransomware.** Browsers, backup tools and password
managers all encrypt. The tool should report "contains encryption code", never
"this is ransomware". To judge that, combine it with behaviour: reading and
rewriting many files quickly, output that looks random, or deleting backups.

## Tiny first version

1. Input: one Linux x86-64 program. It is read, never run.
2. Split it into functions and count the features above.
3. Score each function with a **simple model** such as a decision tree.
4. Output: a list of suspicious functions and the reasons.

Try a neural network only after this works, and keep it only if it beats the simple
model on unseen ciphers.

## Training data

- **Encryption:** known ciphers from open libraries, plus harmless homemade ones
  written with AI. These are plain functions that work on a memory buffer.
- **Not encryption, but similar:** hashes, compression, checksums, random numbers,
  image and audio code. These matter most for avoiding false alarms.
- Compile everything with several compilers and optimisation levels.
- **Do not create ransomware.** The project needs cipher functions, not code that
  searches for or overwrites files.

**Main risk:** AI-written ciphers may resemble each other, so the model could learn
AI style instead of encryption. Include homemade ciphers written by people.

## Test plan

- Keep whole cipher families out of training and test on those. Splitting copies
  of the same cipher between both sets gives falsely good results.
- Also keep out one compiler, and test on it.
- Run on all programs of a normal Linux system and report the false alarms.
- Compare with the tools below on the same files.
- Use real malware only later, from a research source, in an isolated machine.

**Success for the first version:** it finds homemade ciphers that signature tools
miss, with few enough false alarms that a person can check them all.

## Similar work

| Work | Relevance |
|---|---|
| [Where's Crypto?](https://arxiv.org/abs/2009.04274) (USENIX Security 2021) | Closest: finds unknown, proprietary ciphers in programs. Open source, for IDA |
| [CryptoKnight](https://www.researchgate.net/publication/327559139_CryptoKnight_Generating_and_Modelling_Compiled_Cryptographic_Primitives) | Neural network trained on generated samples; tested on the GonnaCry ransomware |
| [FALKE-MC](https://www.researchgate.net/publication/327008416_FALKE-MC_A_Neural_Network_Based_Approach_to_Locate_Cryptographic_Functions_in_Machine_Code) | Neural network that locates encryption functions |
| [FoC](https://arxiv.org/abs/2403.18403) | Uses language models on programs without names |
| [FindCrypt](https://github.com/TorgoTorgo/ghidra-findcrypt) | Finds known constants; can miss custom ciphers |
| [capa](https://github.com/mandiant/capa) | Rule-based tool that reports what a program can do |

The idea is not new, so the possible gap is a **small, free command-line tool that
needs no expensive analysis software and explains its results**. These were found
by a short search; read Where's Crypto? and CryptoKnight before starting.
