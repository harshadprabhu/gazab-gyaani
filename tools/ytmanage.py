"""Gazab Gyaani channel manager: runs one youtube-studio-mcp tool (v0.3.1, reviewed 2026-12-26).

Usage (run with python3 -I):
    python3 -I ytmanage.py list
    python3 -I ytmanage.py check                     # token + scopes, read-only
    python3 -I ytmanage.py youtube_get_channel '{}'
    python3 -I ytmanage.py youtube_reply_to_comment '{"parent_id":"..","text":".."}' --approved

Keys: GG_YT_CLIENT_ID, GG_YT_CLIENT_SECRET, GG_YT_REFRESH_TOKEN from environment variables,
or from the KEY=VALUE file named in GG_SECRETS_FILE (same as daily/publish.py).
The token file is written to a private temp folder and deleted when the run ends.
Never print, log or save the keys anywhere else.

Rule: any tool that changes the channel (upload, edit, thumbnail, playlist change, comment,
reply, delete) runs only with --approved, which is passed only after Harshad's okay for that
exact action in chat. Deletes also need his okay in words.
"""
import json
import os
import shutil
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

LIB = Path(__file__).resolve().parent / "ytmcp-lib"

WRITE_TOOLS = {
    "youtube_upload_video", "youtube_update_video", "youtube_set_thumbnail", "youtube_delete_video",
    "youtube_create_playlist", "youtube_update_playlist", "youtube_delete_playlist",
    "youtube_add_to_playlist", "youtube_remove_from_playlist",
    "youtube_post_comment", "youtube_reply_to_comment", "youtube_delete_comment",
    "youtube_reporting_create_job",
}
BLOCKED = {"youtube_auth"}  # browser login flow; not usable here
# In the public gazab-gyaani repo, job logs are public: channel stats and revenue stay out.
PUBLIC_LOGS = os.environ.get("GG_PUBLIC_LOGS") == "1"
PRIVATE_PREFIXES = ("youtube_analytics_", "youtube_reporting_")


STAT_WORDS = ("view", "like", "dislike", "favorite", "comment_count", "commentcount", "subscriber", "statistics", "revenue", "watch")
def _hide_stats(o):
    if isinstance(o, dict):
        return {k: _hide_stats(v) for k, v in o.items() if not any(w in k.lower() for w in STAT_WORDS)}
    if isinstance(o, list):
        return [_hide_stats(v) for v in o]
    return o


def secrets():
    s = {}
    f = os.environ.get("GG_SECRETS_FILE")
    if f and Path(f).exists():
        for line in Path(f).read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                s[k.strip()] = v.strip()
    for k in ("GG_YT_CLIENT_ID", "GG_YT_CLIENT_SECRET", "GG_YT_REFRESH_TOKEN"):
        if os.environ.get(k):
            s[k] = os.environ[k]
    missing = [k for k in ("GG_YT_CLIENT_ID", "GG_YT_CLIENT_SECRET", "GG_YT_REFRESH_TOKEN") if not s.get(k)]
    if missing:
        sys.exit(json.dumps({"error": "missing keys", "missing": missing}))
    return s


def granted_scopes(s):
    data = urllib.parse.urlencode({
        "client_id": s["GG_YT_CLIENT_ID"], "client_secret": s["GG_YT_CLIENT_SECRET"],
        "refresh_token": s["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
            tok = json.load(r)
    except urllib.error.HTTPError as e:
        try: err = json.load(e)
        except Exception: err = {}
        # only Google's short error code and description; never the keys
        sys.exit(json.dumps({"error": "Google refused the YouTube login key", "google_error": err.get("error"), "detail": err.get("error_description")}))
    return tok.get("scope", "").split()


def main():
    args = [a for a in sys.argv[1:] if a != "--approved"]
    approved = "--approved" in sys.argv
    if not args:
        sys.exit(__doc__)
    sys.path.insert(0, str(LIB))

    if args[0] == "list":
        print("read:", end=" ")
    s = secrets() if args[0] != "list" else None

    tmp = tempfile.mkdtemp(prefix="ytmcp-")
    os.chmod(tmp, stat.S_IRWXU)
    try:
        if s:
            scopes = granted_scopes(s)
            tok = {"client_id": s["GG_YT_CLIENT_ID"], "client_secret": s["GG_YT_CLIENT_SECRET"],
                   "refresh_token": s["GG_YT_REFRESH_TOKEN"],
                   "token_uri": "https://oauth2.googleapis.com/token", "scopes": scopes}
            p = Path(tmp) / "token.json"
            p.write_text(json.dumps(tok))
            os.chmod(p, stat.S_IRUSR | stat.S_IWUSR)
        os.environ["YOUTUBE_MCP_CONFIG_DIR"] = tmp
        os.environ["YOUTUBE_MCP_CLIENT_SECRET"] = str(Path(tmp) / "no-client-secret.json")

        from youtube_mcp import server  # noqa: registers tools
        import youtube_mcp.auth as yt_auth
        SCOPES = list(yt_auth.SCOPES)
        if s:
            # The library refuses to run at all when any permission is missing, even for tools that don't
            # need it. Ask it only for what this key has; a tool that needs more gets Google's own refusal.
            yt_auth.SCOPES = [x for x in SCOPES if x in scopes]
        import youtube_mcp.tools as tools_pkg
        fns = {}
        for mod_name in ("channel", "search", "transcripts", "analytics", "publishing",
                         "playlists", "comments", "reporting"):
            mod = __import__(f"youtube_mcp.tools.{mod_name}", fromlist=["x"])
            for k, v in vars(mod).items():
                if k.startswith("youtube_") and callable(v):
                    fns[k] = v
        fns["youtube_auth_status"] = server.youtube_auth_status

        if args[0] == "list":
            print(" ".join(sorted(k for k in fns if k not in WRITE_TOOLS)))
            print("change (need --approved):", " ".join(sorted(WRITE_TOOLS)))
            return
        if args[0] == "check":
            missing = sorted(set(SCOPES) - set(scopes))
            print(json.dumps({"scopes_ok": not missing, "missing_scopes": missing}, indent=2))
            return

        name = args[0]
        if name in BLOCKED or name not in fns:
            sys.exit(json.dumps({"error": f"unknown or blocked tool {name}"}))
        if PUBLIC_LOGS and name.startswith(PRIVATE_PREFIXES):
            sys.exit(json.dumps({"error": f"{name} returns private stats; not run where logs are public"}))
        if name in WRITE_TOOLS and not approved:
            sys.exit(json.dumps({"error": f"{name} changes the channel; needs Harshad's okay and --approved"}))
        kwargs = json.loads(args[1]) if len(args) > 1 else {}
        out = fns[name](**kwargs)
        if PUBLIC_LOGS:
            out = _hide_stats(out)  # public logs: keep view, like, comment and subscriber counts out
        print(json.dumps(out, indent=2, ensure_ascii=False, default=str))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
