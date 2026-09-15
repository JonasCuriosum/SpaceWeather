#!/usr/bin/env python3
"""Läs BrightSign-DWS och skriv en JSONL-inventering till standardutdata.

Lösenordet hämtas endast från miljövariabeln BRIGHTSIGN_DWS_PASSWORD.
"""
import base64
import json
import os
import subprocess
import sys
import urllib.parse


PASSWORD = os.environ["BRIGHTSIGN_DWS_PASSWORD"]
PLAYERS = (
    ("center", "130.239.68.175", "sd/center"),
    ("left", "130.239.68.176", "sd/skarmd-v"),
    ("right", "130.239.68.139", "sd/Skärm H"),
)
CONTROL_EXTENSIONS = {
    ".brs", ".js", ".html", ".htm", ".css", ".json", ".xml", ".csv",
    ".txt", ".cfg", ".conf", ".ini", ".yaml", ".yml",
}


def get_file_api(host, path, include_contents=False):
    url = "http://" + host + "/api/v1/files/" + urllib.parse.quote(path, safe="/")
    if include_contents:
        url += "?contents"
    response = subprocess.check_output(
        ["curl", "-fsS", "--max-time", "15", "--digest", "-u", "admin:" + PASSWORD, url]
    )
    return json.loads(response)["data"]["result"]


def walk(role, host, path):
    for item in get_file_api(host, path).get("files", []):
        if item.get("type") == "dir":
            if item.get("name") == "Cache":
                continue
            yield from walk(role, host, item["path"])
            continue
        if item.get("type") != "file":
            continue
        record = {
            "player": role,
            "host": host,
            "path": item.get("path"),
            "name": item.get("name"),
            "type": "file",
            "bytes": item.get("stat", {}).get("size"),
            "modified": item.get("stat", {}).get("mtime"),
            "mime": item.get("mime"),
        }
        if os.path.splitext(item.get("name", ""))[1].lower() in CONTROL_EXTENSIONS:
            record["control_file"] = True
            try:
                record["content_base64"] = get_file_api(host, item["path"], True).get("contents")
            except Exception as error:
                record["download_error"] = str(error)
        else:
            record["control_file"] = False
        yield record


selected_roles = set(sys.argv[1:])
for player_role, player_host, package_root in PLAYERS:
    if selected_roles and player_role not in selected_roles:
        continue
    for entry in walk(player_role, player_host, package_root):
        print(json.dumps(entry, ensure_ascii=False), flush=True)
