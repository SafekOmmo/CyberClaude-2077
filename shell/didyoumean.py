#!/usr/bin/env python3
"""Print the closest known command to a typo, or nothing.

  didyoumean.py <typo>   (known command names on stdin, one per line)
"""
import difflib
import sys


def main():
    if len(sys.argv) < 2:
        return
    typo = sys.argv[1]
    names = {line.strip() for line in sys.stdin if line.strip() and not line.startswith("_")}
    # 1. swapped letters: gti -> git, sl -> ls (prefer common short commands)
    same = sorted(n for n in names if n != typo and sorted(n) == sorted(typo))
    if same:
        print(min(same, key=len))
        return
    # 2. close spelling, similar length, same first letter for short words
    pool = [n for n in names if abs(len(n) - len(typo)) <= 2
            and (len(typo) > 4 or n[:1] == typo[:1])]
    hit = difflib.get_close_matches(typo, pool, n=1, cutoff=0.75 if len(typo) <= 4 else 0.7)
    if hit:
        print(hit[0])

if __name__ == "__main__":
    main()
