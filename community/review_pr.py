"""Inspect one untrusted file in a frozen, isolated inbox. No Git, writes, imports from the inbox or networking."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys

# Only the maintainer's sibling validator and schema are trusted.
TRUSTED = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("trusted_community_validator", TRUSTED / "validate.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)

PATH = re.compile(r"contributions/([A-Za-z0-9][A-Za-z0-9_.-]{0,191})/([a-z0-9]+(?:-[a-z0-9]+)*)\.json")
RESERVED = re.compile(r"(?i)(?:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)")


def check(ok, message):
    kit.require(ok, "PR", message)


def local_path(path):
    raw = str(path)
    check(not raw.startswith(("//", "\\\\")) and ".." not in Path(raw).parts,
          "Choose a local directory without relative parent segments")
    return Path(raw).absolute()


def regular(info, directory=False):
    check(not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
          and not stat.S_ISLNK(info.st_mode), "Refusing links or reparse points")
    if directory:
        check(stat.S_ISDIR(info.st_mode), "Expected a directory")
    else:
        check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
              "Expected one regular file without hard links")
        check(os.name == "nt" or not (info.st_mode & 0o111), "Executable files are forbidden")


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_mtime_ns, info.st_size)


def inspect_tree(inbox, expected):
    match = PATH.fullmatch(expected)
    check(match and len(match[2]) <= 96 and not match[1].endswith(".")
          and not any(RESERVED.match(p) for p in match.groups()),
          "Expected contributions/<problem-id>/<lowercase-slug>.json")
    cursor = local_path(inbox)
    check(cursor != Path(cursor.anchor), "Choose a dedicated intake directory")
    for ancestor in reversed(cursor.parents):
        regular(ancestor.lstat(), directory=True)
    stamps = []
    for name in expected.split("/"):
        state = cursor.lstat()
        regular(state, directory=True)
        stamps.append(stamp(state))
        with os.scandir(cursor) as entries:
            first = next(entries, None)
            check(first is not None and first.name == name and next(entries, None) is None,
                  "Expected exactly the reviewed path and no other entries")
        cursor /= name
    state = cursor.lstat()
    regular(state)
    check(state.st_size <= kit.LIMIT, "Proposal exceeds 16 MiB")
    return cursor, match[1], (*stamps, stamp(state))


def read_one(inbox, expected):
    path, folder_id, stamps = inspect_tree(inbox, expected)
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as source:
        before = os.fstat(source.fileno())
        regular(before)
        check(stamp(before) == stamps[-1], "Source changed during inspection")
        payload = source.read(kit.LIMIT + 1)
        check(len(payload) <= kit.LIMIT and len(payload) == before.st_size and
              stamp(os.fstat(source.fileno())) == stamps[-1], "Source changed while reading")
    check(inspect_tree(inbox, expected)[2] == stamps, "Directory changed during inspection")
    return payload, folder_id


def verify_catalogue(rows, problem):
    check(rows.fieldnames and {"id", "name"}.issubset(rows.fieldnames)
          and len(rows.fieldnames) == len(set(rows.fieldnames)), "Catalogue needs distinct id and name columns")
    hits = 0
    for row in rows:
        if row["id"] != problem["id"]:
            continue
        hits += 1
        check(row["name"] in (problem["title"], kit.safe_cell(problem["title"])),
              "Title differs from the supplied catalogue")
        for name in ("deferred", "deferred (no map yet)"):
            check((row.get(name) or "").strip().lower() in ("", "no", "false", "0"),
                  "Problem is deferred")
    check(hits == 1, "Problem ID must occur exactly once in the supplied catalogue")


def inspect(inbox, expected, catalogue=None):
    raw, folder_id = read_one(inbox, expected)
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=kit.unique_pairs)
    signature = kit.validate(data)
    check(data["problem"]["id"] == folder_id, "Problem ID differs from folder")
    check(data["stage"] == "submitted", "Intake requires a submitted proposal")
    if catalogue:
        path = local_path(catalogue)
        for parent in reversed(path.parents):
            regular(parent.lstat(), directory=True)
        regular(path.lstat())
        with path.open(encoding="utf-8-sig", newline="") as source:
            verify_catalogue(csv.DictReader(source, strict=True), data["problem"])
    return hashlib.sha256(raw).hexdigest(), signature


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inbox", help="Frozen local directory containing just the proposed contributions subtree")
    cli.add_argument("--expected-path", required=True, help="Exact forward-slash path from the reviewed diff")
    cli.add_argument("--catalogue", help="Trusted UTF-8 CSV outside the inbox, with id and name columns")
    args = cli.parse_args(argv)
    try:
        file_hash, digest = inspect(args.inbox, args.expected_path, args.catalogue)
        label = "ID and title matched." if args.catalogue else "Catalogue identity remains unverified."
        print("File structure passed.", label)
        print("File SHA-256", file_hash)
        print("Proposal digest", digest)
        print("Manual review required. No records accepted, changed or published.")
        return 0
    except kit.Invalid as exc:
        print(f"Rejected. {exc}", file=sys.stderr)
    except (ValueError, OSError, RecursionError, csv.Error):
        print("Rejected. Check local paths, permissions, UTF-8 JSON and CSV structure.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
