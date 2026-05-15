# goit-algo-hw-05

Homework topic 5: substring search (Boyer-Moore, KMP, Rabin-Karp), `timeit` on two articles.

## What I did

- Two files: `article_1.txt`, `article_2.txt`.
- Three search ways in `main.py` (like in lecture): **KMP** - `compute_lps` + `kmp_search`; **Boyer-Moore** - `build_shift_table` + `boyer_moore_search`; **Rabin-Karp** - `polynomial_hash` + `rabin_karp_search` (base 256, mod 101).
- **timeit**: `repeat=5`, `number=20`, I use **min** time for one search (in seconds).
- **Real pattern**: words that are really in the text.
- **Fake pattern**: `ZZZFAKEPATTERN12345` (not in text).

How to run:

```bash
python3 main.py
```

On another PC the numbers change, but the order is often the same.

## Example times (one run)

| Test | kmp_search | boyer_moore_search | rabin_karp_search | Fastest |
|------|------------|------------------|-------------------|---------|
| article_1, existing | 0.000210 s | **0.000039 s** | 0.000555 s | boyer_moore_search |
| article_1, fake | 0.000812 s | **0.000139 s** | 0.002379 s | boyer_moore_search |
| article_2, existing | 0.000053 s | **0.000016 s** | 0.000124 s | boyer_moore_search |
| article_2, fake | 0.001202 s | **0.000207 s** | 0.003511 s | boyer_moore_search |

**Sum of 4 tests:** kmp_search 0.002276 s, **boyer_moore_search 0.000401 s**, rabin_karp_search 0.006569 s (just example).

**Boyer-Moore** was fastest in all 4 tests. **KMP** was in the middle. **Rabin-Karp** was slowest (mod 101 is small, so there are many hash hits and the code checks the substring many times).

## Fastest for each article

- **Article 1 and 2:** Boyer-Moore (`boyer_moore_search`) was fastest for real pattern and for fake pattern.

## Overall

- **Fastest total:** `boyer_moore_search`
- **Middle:** `kmp_search`
- **Slowest:** `rabin_karp_search` (small mod from notes = many wrong hash matches, then char-by-char compare)

## Short conclusions

BM from notes uses **shift table**: the algorithm compares from the end of the pattern and can skip long parts of text. KMP uses **lps table** and goes char by char, it is ok but not so fast here. Rabin-Karp uses **small modulus** so it is slow on long text here, but my code checks `==` so the answer is still right.
