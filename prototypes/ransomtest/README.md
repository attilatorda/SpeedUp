# ransomtest prototype

An experiment, not a security tool. Do not use it on real malware. See
[the plan](../../ransomtest-plan.md).

The sample programs are harmless: they only touch `/decoys`, and refuse to run
unless `/decoys/DECOY_MARKER` exists.

```bash
python3 -m venv v && v/bin/pip install qiling==1.4.6
gcc -w -O1 -static -o fake_ransom samples/fake_ransom.c
mkdir -p run && EMU_TMP=$PWD/run unshare -Urn v/bin/python ransomtest.py ./fake_ransom 10800
```

`unshare -Urn` removes network access as a second barrier. Each run leaves its fake
files in `run/`.
