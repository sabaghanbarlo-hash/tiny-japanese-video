"""Per-video switch for the optional animation (tinyjp/fx.py): only file names ending in -fx turn it on."""
import importlib
from PIL import Image, ImageDraw


def _fx(monkeypatch, env=None):
    if env: monkeypatch.setenv("TINY_FX", "1")
    else: monkeypatch.delenv("TINY_FX", raising=False)
    from tinyjp import fx
    return importlib.reload(fx)


def test_off_by_default(monkeypatch):
    assert _fx(monkeypatch).ON is False


def test_only_fx_names_turn_it_on(monkeypatch):
    fx = _fx(monkeypatch)
    assert fx.set_for("202612101200-lost-ticket") is False
    assert fx.set_for("202612101200-lost-ticket-fx") is True
    assert fx.ON is True
    assert fx.set_for("202612111200-ramen") is False and fx.ON is False


def test_env_forces_it_on_for_everything(monkeypatch):
    fx = _fx(monkeypatch, env=True)
    assert fx.set_for("202612101200-ramen") is True


def test_helpers_run_on_a_frame(monkeypatch):
    fx = _fx(monkeypatch, env=True)
    img = Image.new("RGB", (1080, 1920), (200, 220, 240))
    seg = dict(t0=3.0, t1=6.0, speaker="Alex", jp="きっぷを なくしました！")
    poses = {"Mika": dict(x=300, vis=True, expr="worried"), "Alex": dict(x=780, vis=True, expr="surprised")}
    heads = {"Mika": (300, 700), "Alex": (780, 690)}
    fx.motes(img, 3.5); fx.emotes(img, seg, poses, heads, 3.4)
    for t in (3.0, 3.4, 4.5, 5.9):
        assert fx.camera(img, seg, poses, t).size == (1080, 1920)
    d = ImageDraw.Draw(img, "RGBA")
    for kind in ("!", "?", "sweat", "sparkle"):
        fx.emote(d, kind, 540, 900, 1.0, 1.0)
    assert 0.98 < fx.breath(2.0, "Alex") < 1.02
