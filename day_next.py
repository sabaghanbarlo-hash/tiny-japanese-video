#!/usr/bin/env python3
"""Render the daily lesson that is due now (from day-schedule.json) into output/ and print its name."""
import datetime as dt, json, os, shutil, subprocess, sys
done = set(open("day-posted.txt").read().split()) if os.path.exists("day-posted.txt") else set()
now = dt.datetime.now(dt.timezone.utc)
for item in json.load(open("day-schedule.json")):
    name = item["file"][:-4]
    late = now - dt.datetime.fromisoformat(item["post_at"].replace("Z", "+00:00"))
    if name in done or not dt.timedelta(0) <= late < dt.timedelta(hours=12):
        continue
    subprocess.run([sys.executable, "scene-reels/lesson_reel.py", "scene-reels/scenes/day/jp/" + item["file"], "-o", "out-day"], check=True, stdout=sys.stderr)
    stem = "lesson-jp-" + name
    os.makedirs("output", exist_ok=True)
    shutil.copy(f"out-day/{name}.mp4", f"output/{stem}.mp4")
    shutil.copy(f"out-day/{name}.jpg", f"output/{stem}.jpg")
    shutil.copy(f"out-day/{name}.caption.txt", f"out-day/{stem}.caption")
    print(f"name={name}\nstem={stem}")
    break
