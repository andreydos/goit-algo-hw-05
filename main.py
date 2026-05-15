"""
compare Boyer-Moore, KMP, Rabin-Karp on two articles (timeit).
"""

import timeit
from pathlib import Path


# --- KMP  ---


def compute_lps(pattern):
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

    return lps


def kmp_search(main_string, pattern):
    if pattern == "":
        return 0
    M = len(pattern)
    N = len(main_string)
    if M > N:
        return -1

    lps = compute_lps(pattern)

    i = j = 0

    while i < N:
        if pattern[j] == main_string[i]:
            i += 1
            j += 1
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1

        if j == M:
            return i - j

    return -1  # not found


# --- Boyer-Moore ---


def build_shift_table(pattern):
    """Створити таблицю зсувів для алгоритму Боєра-Мура."""
    table = {}
    length = len(pattern)
    for index, char in enumerate(pattern[:-1]):
        table[char] = length - index - 1
    table.setdefault(pattern[-1], length)
    return table


def boyer_moore_search(text, pattern):
    if pattern == "":
        return 0
    if len(pattern) > len(text):
        return -1

    shift_table = build_shift_table(pattern)
    i = 0

    while i <= len(text) - len(pattern):
        j = len(pattern) - 1

        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1

        if j < 0:
            return i

        i += shift_table.get(text[i + len(pattern) - 1], len(pattern))

    return -1


# --- Rabin-Karp  ---


def polynomial_hash(s, base=256, modulus=101):
    """Повертає поліноміальний хеш рядка s."""
    n = len(s)
    hash_value = 0
    for i, char in enumerate(s):
        power_of_base = pow(base, n - i - 1) % modulus
        hash_value = (hash_value + ord(char) * power_of_base) % modulus
    return hash_value


def rabin_karp_search(main_string, substring):
    if substring == "":
        return 0
    substring_length = len(substring)
    main_string_length = len(main_string)
    if substring_length > main_string_length:
        return -1

    base = 256
    modulus = 101

    substring_hash = polynomial_hash(substring, base, modulus)
    current_slice_hash = polynomial_hash(main_string[:substring_length], base, modulus)

    h_multiplier = pow(base, substring_length - 1) % modulus

    for i in range(main_string_length - substring_length + 1):
        if substring_hash == current_slice_hash:
            if main_string[i : i + substring_length] == substring:
                return i

        if i < main_string_length - substring_length:
            current_slice_hash = (current_slice_hash - ord(main_string[i]) * h_multiplier) % modulus
            current_slice_hash = (current_slice_hash * base + ord(main_string[i + substring_length])) % modulus
            if current_slice_hash < 0:
                current_slice_hash += modulus

    return -1


def _check_same_as_find(text: str, pat: str) -> None:
    want = text.find(pat)
    assert kmp_search(text, pat) == want
    assert boyer_moore_search(text, pat) == want
    assert rabin_karp_search(text, pat) == want


def _small_tests() -> None:
    _check_same_as_find("abc abcd abc", "abcd")
    _check_same_as_find("aaaaa", "aaa")
    _check_same_as_find("hello", "z")
    _check_same_as_find("", "")
    _check_same_as_find("x", "")
    t = "рекомендаційної системи"
    _check_same_as_find(t, "системи")


def load_text(name: str) -> str:
    p = Path(__file__).parent / name
    return p.read_text(encoding="utf-8")


def time_one(func_name: str, text: str, pat: str, repeat: int, number: int) -> float:
    stmt = f"{func_name}(t, p)"
    globs = {"t": text, "p": pat, func_name: globals()[func_name]}
    timer = timeit.Timer(stmt, globals=globs)
    runs = timer.repeat(repeat=repeat, number=number)
    return min(runs) / number


def main() -> None:
    _small_tests()

    text1 = load_text("article_1.txt")
    text2 = load_text("article_2.txt")

    real1 = "Лінійний або послідовний пошук"
    real2 = "рекомендаційних систем"
    fake = "ZZZFAKEPATTERN12345"

    repeat = 5
    number = 20

    algos = ["kmp_search", "boyer_moore_search", "rabin_karp_search"]

    def run_block(label: str, text: str, pat: str) -> dict[str, float]:
        print(f"\n=== {label} ===")
        print("pattern:", repr(pat[:60]) + ("..." if len(pat) > 60 else ""))
        times: dict[str, float] = {}
        for fn in algos:
            sec = time_one(fn, text, pat, repeat, number)
            times[fn] = sec
            print(f"  {fn}: {sec:.6f} s (one search, min of {repeat} tries)")
        best = min(times, key=times.get)
        print("  fastest:", best)
        return times

    print("repeat =", repeat, "number =", number, "(each algo runs repeat*number times)")

    all_times: dict[str, dict[str, float]] = {}

    all_times["art1_real"] = run_block("article_1, existing substring", text1, real1)
    all_times["art1_fake"] = run_block("article_1, fake substring", text1, fake)
    all_times["art2_real"] = run_block("article_2, existing substring", text2, real2)
    all_times["art2_fake"] = run_block("article_2, fake substring", text2, fake)

    total: dict[str, float] = {fn: 0.0 for fn in algos}
    for case in all_times.values():
        for fn in algos:
            total[fn] += case[fn]
    print("\n=== sum of times (4 tests together, smaller sum = faster) ===")
    for fn in algos:
        print(f"  {fn}: {total[fn]:.6f}")
    print("  overall fastest (by sum):", min(total, key=total.get))


if __name__ == "__main__":
    main()
