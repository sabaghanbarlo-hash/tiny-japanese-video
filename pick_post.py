#!/usr/bin/env python3
"""Pick the next carousel script from bank-post/ (file-name order) that is not in posted-post.txt.
Writes name=<stem> to $GITHUB_OUTPUT (empty when the bank is used up)."""
import glob, os, sys

done = {l.strip() for l in open("posted-post.txt", encoding="utf-8") if l.strip()} if os.path.exists("posted-post.txt") else set()
left = [os.path.splitext(os.path.basename(p))[0] for p in sorted(glob.glob("bank-post/*.txt"))]
left = [n for n in left if n not in done]
name = left[0] if left else ""
print(f"Next carousel: {name or 'none'} ({len(left)} left in bank-post/)")
if len(left) <= 2:
    print(f"::warning::Only {len(left)} carousel scripts left in bank-post/. Time to add more.")
out = os.environ.get("GITHUB_OUTPUT")
if out:
    with open(out, "a") as f:
        f.write(f"name={name}\n")
