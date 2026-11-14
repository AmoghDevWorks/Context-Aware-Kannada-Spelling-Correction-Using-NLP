"""
Distance and Similarity Algorithms for Kannada.
Includes standard Levenshtein, Damerau-Levenshtein, Akshara-level distance,
and Phonetically-Weighted Kannada edit distance.
"""

from typing import List
from .akshara import split_into_aksharas, are_phonetically_confused


def levenshtein_distance(s1: str, s2: str) -> int:
    """
    Standard Levenshtein distance counting minimum insertions, deletions,
    and substitutions.
    """
    if s1 == s2:
        return 0
    if not s1:
        return len(s2)
    if not s2:
        return len(s1)

    len_s1, len_s2 = len(s1), len(s2)
    current_row = list(range(len_s2 + 1))

    for i, c1 in enumerate(s1):
        next_row = [i + 1] + [0] * len_s2
        for j, c2 in enumerate(s2):
            insertions = next_row[j] + 1
            deletions = current_row[j + 1] + 1
            substitutions = current_row[j] + (0 if c1 == c2 else 1)
            next_row[j + 1] = min(insertions, deletions, substitutions)
        current_row = next_row

    return current_row[len_s2]


def damerau_levenshtein_distance(s1: str, s2: str) -> int:
    """
    Damerau-Levenshtein distance with adjacent transpositions.
    """
    if s1 == s2:
        return 0
    if not s1:
        return len(s2)
    if not s2:
        return len(s1)

    len_s1, len_s2 = len(s1), len(s2)
    d = [[0] * (len_s2 + 2) for _ in range(len_s1 + 2)]
    max_dist = len_s1 + len_s2
    d[0][0] = max_dist

    for i in range(len_s1 + 1):
        d[i + 1][0] = max_dist
        d[i + 1][1] = i
    for j in range(len_s2 + 1):
        d[0][j + 1] = max_dist
        d[1][j + 1] = j

    last_row = {}
    for i in range(1, len_s1 + 1):
        db = 0
        for j in range(1, len_s2 + 1):
            i1 = last_row.get(s2[j - 1], 0)
            j1 = db
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            if cost == 0:
                db = j

            d[i + 1][j + 1] = min(
                d[i][j + 1] + 1,                     # deletion
                d[i + 1][j] + 1,                     # insertion
                d[i][j] + cost,                      # substitution
                d[i1][j1] + (i - i1 - 1) + 1 + (j - j1 - 1)  # transposition
            )
        last_row[s1[i - 1]] = i

    return d[len_s1 + 1][len_s2 + 1]


def akshara_levenshtein_distance(s1: str, s2: str) -> int:
    """
    Levenshtein distance computed at the orthographic syllable (Akshara) level.
    Treats multi-character conjuncts (e.g., 'ಷ್ಟ', 'ನ್ನ') as a single atomic unit.
    """
    ak1 = split_into_aksharas(s1)
    ak2 = split_into_aksharas(s2)

    len1, len2 = len(ak1), len(ak2)
    if len1 == 0:
        return len2
    if len2 == 0:
        return len1

    dp = list(range(len2 + 1))
    for i in range(1, len1 + 1):
        new_dp = [i] + [0] * len2
        for j in range(1, len2 + 1):
            cost = 0 if ak1[i - 1] == ak2[j - 1] else 1
            new_dp[j] = min(
                new_dp[j - 1] + 1,       # insertion
                dp[j] + 1,               # deletion
                dp[j - 1] + cost         # substitution
            )
        dp = new_dp

    return dp[len2]


def weighted_kannada_distance(s1: str, s2: str) -> float:
    """
    Phonetically-informed weighted edit distance for Kannada.
    Substitutions between commonly confused phonetic pairs (e.g. alpaprana/mahaprana,
    short/long vowels, sibilants, dental/retroflex) receive a discounted cost (0.5),
    reflecting typical human cognitive and spelling errors in Kannada.
    """
    if s1 == s2:
        return 0.0
    if not s1:
        return float(len(s2))
    if not s2:
        return float(len(s1))

    len_s1, len_s2 = len(s1), len(s2)
    dp = [float(j) for j in range(len_s2 + 1)]

    for i in range(1, len_s1 + 1):
        new_dp = [float(i)] + [0.0] * len_s2
        c1 = s1[i - 1]
        for j in range(1, len_s2 + 1):
            c2 = s2[j - 1]
            if c1 == c2:
                sub_cost = 0.0
            elif are_phonetically_confused(c1, c2):
                sub_cost = 0.5  # Discounted cost for known Kannada phonetic confusion
            else:
                sub_cost = 1.0

            insert_cost = new_dp[j - 1] + 1.0
            delete_cost = dp[j] + 1.0
            replace_cost = dp[j - 1] + sub_cost

            new_dp[j] = min(insert_cost, delete_cost, replace_cost)
        dp = new_dp

    return round(dp[len_s2], 2)


def normalized_similarity(s1: str, s2: str) -> float:
    """
    Returns a normalized similarity score between 0.0 (completely dissimilar)
    and 1.0 (identical).
    """
    max_len = max(len(s1), len(s2))
    if max_len == 0:
        return 1.0
    dist = levenshtein_distance(s1, s2)
    return max(0.0, 1.0 - (dist / max_len))
