#!/usr/bin/env python3
"""Publish a rendered carousel (post-out/NAME/01.jpg ...) to Instagram as an image post via Composio (MCP).

Usage: publish_post.py NAME
The slides must already be pushed to the public repo: Instagram fetches them from raw.githubusercontent.com.
Caption: bank-post/NAME.caption if present, else post-out/NAME/caption.txt (written by card_post.py).
"""
import glob, json, os, sys, time, urllib.request, urllib.error

NAME = sys.argv[1]
KEY = os.environ["COMPOSIO_API_KEY"].strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "sabaghanbarlo-hash/tiny-japanese-video")
BRANCH = os.environ.get("POST_BRANCH", "main")
slides = sorted(os.path.basename(p) for p in glob.glob(f"post-out/{NAME}/*.jpg"))
if not 2 <= len(slides) <= 10:
    sys.exit(f"{NAME}: a carousel needs 2 to 10 slides, found {len(slides)}")
urls = [f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/post-out/{NAME}/{s}" for s in slides]
cap_file = f"bank-post/{NAME}.caption"
cap_file = cap_file if os.path.exists(cap_file) else f"post-out/{NAME}/caption.txt"
CAPTION = open(cap_file, encoding="utf-8").read().strip()[:2200]

MCP_URL = "https://connect.composio.dev/mcp"
_session = {"id": None, "n": 0}


def _mcp_post(payload):
    headers = {"x-consumer-api-key": KEY, "Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if _session["id"]:
        headers["Mcp-Session-Id"] = _session["id"]
    req = urllib.request.Request(MCP_URL, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        r = urllib.request.urlopen(req, timeout=400)
    except urllib.error.HTTPError as e:
        sys.exit(f"Composio MCP said HTTP {e.code}: {e.read().decode()[:500]}")
    sid = r.headers.get("Mcp-Session-Id")
    if sid:
        _session["id"] = sid
    raw = r.read().decode()
    if not raw.strip():
        return None
    if "data:" in raw and not raw.lstrip().startswith("{"):
        msgs = [l[5:].strip() for l in raw.splitlines() if l.startswith("data:")]
        for m in reversed(msgs):
            try:
                return json.loads(m)
            except Exception:
                continue
        return None
    return json.loads(raw)


def _mcp_rpc(method, params=None, notify=False):
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        _session["n"] += 1
        msg["id"] = _session["n"]
    return _mcp_post(msg)


def _mcp_start():
    r = _mcp_rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                "clientInfo": {"name": "tiny-japanese-video", "version": "1.0"}})
    if not r or "error" in r:
        sys.exit(f"Composio MCP initialize failed: {str(r)[:400]}")
    _mcp_rpc("notifications/initialized", notify=True)
    print("Connected to Composio MCP.", flush=True)


def _mcp_tool(slug, args):
    r = _mcp_rpc("tools/call", {"name": "COMPOSIO_MULTI_EXECUTE_TOOL",
                                "arguments": {"tools": [{"tool_slug": slug, "account": os.environ.get("IG_ACCOUNT", "Tiny Japanese"), "arguments": args}],
                                              "sync_response_to_workbench": False}})
    if not r or "error" in r:
        sys.exit(f"{slug} failed: {str(r)[:500]}")
    res = r.get("result", {})
    text = "".join(c.get("text", "") for c in res.get("content", []) if isinstance(c, dict))
    try:
        top = json.loads(text)
    except Exception:
        sys.exit(f"{slug}: unreadable answer from Composio: {text[:500]}")
    if res.get("isError") or not top.get("successful", True):
        _it = ((top.get("data") or {}).get("results") or [{}])[0]
        sys.exit(f"{slug} failed: {str(_it.get('error') or top.get('error') or top)[:600]}")
    items = (top.get("data") or {}).get("results") or []
    if not items:
        sys.exit(f"{slug}: empty answer from Composio: {text[:400]}")
    resp = items[0].get("response", {})
    if not resp.get("successful", True):
        sys.exit(f"{slug} failed: {str(resp.get('error') or resp)[:600]}")
    return resp


def call(slug, args):
    return _mcp_tool(slug, args)


_mcp_start()


def find_id(o):
    if isinstance(o, dict):
        if isinstance(o.get("id"), (str, int)):
            return str(o["id"])
        for v in o.values():
            f = find_id(v)
            if f:
                return f
    return None


for u in urls:
    for _ in range(30):
        try:
            if urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=20).status == 200:
                break
        except Exception:
            pass
        time.sleep(10)
    else:
        sys.exit(f"Slide never became reachable: {u}")
print(f"{len(urls)} slides reachable.", flush=True)
c = call("INSTAGRAM_CREATE_CAROUSEL_CONTAINER", {"ig_user_id": "me", "child_image_urls": urls, "caption": CAPTION})
cid = find_id(c.get("data"))
if not cid:
    sys.exit(f"No carousel container id in the answer: {str(c)[:400]}")
print("container:", cid, flush=True)
p = call("INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH", {"ig_user_id": "me", "creation_id": cid, "max_wait_seconds": 300})
print("published:", find_id(p.get("data")), flush=True)
