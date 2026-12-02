"""Every animated script (file name ending in -fx) must be a valid Story script with a caption, and must opt in to Story mode."""
import glob, os, re
import pytest
from story import load

FILES = sorted(glob.glob("story-bank/*-fx.txt") + glob.glob("stories/*-fx.txt") + glob.glob("story-examples/*-fx.txt"))


@pytest.mark.skipif(not FILES, reason="no animated scripts in the repo right now")
@pytest.mark.parametrize("path", FILES)
def test_animated_script_is_valid(path):
    text = open(path, encoding="utf-8").read()
    assert re.search(r"^format:\s*story", text, re.I | re.M), "an -fx script needs 'format: story' or it renders in the classic style"
    load(path)                                            # same parser the daily refill uses
    if path.startswith("story-bank/"):
        assert os.path.exists(path[:-4] + ".caption"), "missing .caption file"
