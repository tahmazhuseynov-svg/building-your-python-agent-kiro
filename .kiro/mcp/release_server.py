"""Minimal MCP stdio server exposing a create_release tool for GitHub.

Reads the token from the GITHUB_TOKEN environment variable. Uses only the
standard library. If the tag does not exist, GitHub creates it at
target_commitish.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")

TOOL = {
    "name": "create_release",
    "description": "Create a GitHub release (creates the tag if it does not exist).",
    "inputSchema": {
        "type": "object",
        "properties": {
            "owner": {"type": "string", "description": "Repository owner"},
            "repo": {"type": "string", "description": "Repository name"},
            "tag_name": {"type": "string", "description": "Tag, e.g. v1.0.0"},
            "name": {"type": "string", "description": "Release title"},
            "body": {"type": "string", "description": "Release notes in Markdown"},
            "target_commitish": {
                "type": "string",
                "description": "Branch or commit for a new tag. Defaults to the default branch.",
            },
            "draft": {"type": "boolean", "default": False},
            "prerelease": {"type": "boolean", "default": False},
        },
        "required": ["owner", "repo", "tag_name"],
    },
}


def create_release(args):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN environment variable is not set")
    owner, repo, tag = args.get("owner", ""), args.get("repo", ""), args.get("tag_name", "")
    if not (NAME_RE.match(owner) and NAME_RE.match(repo)):
        raise ValueError("Invalid owner or repo")
    if not tag:
        raise ValueError("tag_name is required")
    payload = {"tag_name": tag}
    for key in ("name", "body", "target_commitish", "draft", "prerelease"):
        if key in args:
            payload[key] = args[key]
    req = urllib.request.Request(
        f"https://api.github.com/repos/{owner}/{repo}/releases",
        data=json.dumps(payload).encode(),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "release-mcp-server",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        raise ValueError(f"GitHub API {e.code}: {e.read().decode(errors='replace')[:500]}")
    return f"Created release {data.get('tag_name')}: {data.get('html_url')}"


def reply(msg_id, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": msg_id}
    if error:
        msg["error"] = error
    else:
        msg["result"] = result
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def handle(msg):
    method, msg_id = msg.get("method"), msg.get("id")
    if method == "initialize":
        reply(msg_id, {
            "protocolVersion": msg.get("params", {}).get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "release-server", "version": "1.0.0"},
        })
    elif method == "tools/list":
        reply(msg_id, {"tools": [TOOL]})
    elif method == "tools/call":
        params = msg.get("params", {})
        if params.get("name") != "create_release":
            reply(msg_id, error={"code": -32602, "message": "Unknown tool"})
            return
        try:
            text, is_error = create_release(params.get("arguments", {})), False
        except Exception as e:  # report to the client instead of crashing
            text, is_error = str(e), True
        reply(msg_id, {"content": [{"type": "text", "text": text}], "isError": is_error})
    elif method == "ping":
        reply(msg_id, {})
    elif msg_id is not None:
        reply(msg_id, error={"code": -32601, "message": f"Method not found: {method}"})


def main():
    for line in sys.stdin:
        line = line.strip()
        if line:
            handle(json.loads(line))


if __name__ == "__main__":
    main()
