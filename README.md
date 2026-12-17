# Deny Everything: The Golden Retriever Sofa Cushion Contest

Entry for the make.fun bounty of the same name.

`main.py` procedurally draws one editorial cartoon using only Python +
Pillow (no network, no external images): a golden retriever sitting
proudly in the exploded stuffing of a sofa, one paw raised, eyes
glancing sideways, insisting "IT WAS LIKE THAT WHEN I GOT HERE."
Caption: "DENY EVERYTHING."

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (falls back to `./entry.png` if `/output`
is not writable).

## Output guarantees

- PNG, 1024×1024, RGB
- Under 1 MiB (about 260 KB)
- Deterministic: fixed random seed, no timestamps; two runs produce
  byte-identical files (verified by md5)

![make.fun badge](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)
![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/p220043-cpu/golden-retriever-sofa/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/p220043-cpu/golden-retriever-sofa/reward.svg)

[View this bounty on make.fun](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
