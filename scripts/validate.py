#!/usr/bin/env python3
"""Checks the launcher's content files against their JSON Schemas plus the rules a schema cannot express.

Run locally:   pip install jsonschema && python3 scripts/validate.py
Exit code 1 means a file would be rejected (or partly ignored) by the launcher.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
# file in this repo -> schema. These names are what shipped launchers download, so do not rename them.
FILES = {
    "MintisNews.json": "schema/news.schema.json",
    "MintisMail.json": "schema/mail.schema.json",
    "Patneredserver.json": "schema/partner-servers.schema.json",
}
IMAGE_FIELDS = ("image", "skinImage")
errors: list[str] = []


def fail(file: str, message: str) -> None:
    errors.append(f"{file}: {message}")
    print(f"::error file={file}::{message}")


def warn(file: str, message: str) -> None:
    print(f"::warning file={file}::{message}")


def entries_of(name: str, data):
    if name == "MintisMail.json" and isinstance(data, dict):
        return data.get("messages", [])
    return data if isinstance(data, list) else []


def check_extra(name: str, data) -> None:
    entries = entries_of(name, data)
    ids, hosts = set(), set()
    for i, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            continue
        if "id" in entry:
            if entry["id"] in ids:
                fail(name, f"entry {i}: duplicate id {entry['id']!r}")
            ids.add(entry["id"])
        if name == "Patneredserver.json" and isinstance(entry.get("host"), str):
            host = entry["host"].lower()
            if host in hosts:
                fail(name, f"entry {i}: duplicate host {entry['host']!r}")
            hosts.add(host)
            port = re.search(r":(\d+)$", host)
            if port and not 1 <= int(port.group(1)) <= 65535:
                fail(name, f"entry {i}: port out of range in {entry['host']!r}")
        for field in IMAGE_FIELDS:
            value = entry.get(field)
            if not isinstance(value, str):
                continue
            parsed = urlparse(value)
            if parsed.scheme or parsed.netloc:
                if parsed.scheme != "https" or parsed.hostname != "raw.githubusercontent.com":
                    fail(name, f"entry {i}: {field} must be a path in this repo or a https://raw.githubusercontent.com/ URL")
            elif not (ROOT / value).is_file():
                warn(name, f"entry {i}: {field} {value!r} does not exist in this repo, the launcher will show a broken image")


def main() -> int:
    for name, schema_path in FILES.items():
        path = ROOT / name
        if not path.is_file():
            fail(name, "file is missing")
            continue
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            if name == "MintisNews.json":
                print(f"ok  {name} (empty file, allowed: no posts)")
            else:
                fail(name, "file is empty; add at least []")
            continue
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            fail(name, f"not valid JSON: {e}")
            continue
        schema = json.loads((ROOT / schema_path).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        before = len(errors)
        for e in sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path)):
            where = "/".join(str(p) for p in e.path) or "(top level)"
            fail(name, f"{where}: {e.message}")
        check_extra(name, data)
        if len(errors) == before:
            print(f"ok  {name}")
    print(f"\n{len(errors)} problem(s)" if errors else "\nAll content files are valid.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
