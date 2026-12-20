"""Validate one local STEMularity proposal. Python 3.10+, standard library only."""
import argparse
import csv
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit

SCHEMA = json.loads(Path(__file__).with_name("schema.json").read_bytes())
LIMIT = 16 * 1024 * 1024
ROWS = ("searches", "documents", "items", "routes", "still_to_fetch")
PRIVATE = re.compile(
    r"(?:[a-z]:\\(?![\s{]|(?:mathbb|mathbf|mathcal)\b)|(?:^|\s)[a-z]:/|\\\\[\w.-]+[\\/]"
    r"|/(?:users|home|mnt|private|tmp|var)/"
    r"|(?:file|javascript|data|vbscript)://|[\w.+-]+@[\w.-]+\.[a-z]{2,}"
    r"|(?:access_token|api[_-]?key|password|secret)\s*[:=]|bearer\s+\S{10,}"
    r"|<\s*/?\s*(?:script|iframe|html|img|object|embed|svg)\b|[\u202a-\u202e\u2066-\u2069])", re.I
)


class Invalid(ValueError):
    pass


def require(condition, path, message):
    if not condition:
        raise Invalid(f"{path} — {message}")


def unique_pairs(pairs):
    data = {}
    for key, value in pairs:
        require(key not in data, "$", "Duplicate JSON key")
        data[key] = value
    return data


def load(file):
    with Path(file).open("rb") as f:
        raw = f.read(LIMIT + 1)
    require(len(raw) <= LIMIT, "$", "Split contributions larger than 16 MiB")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_pairs)


def public_text(value, path):
    require(not PRIVATE.search(value), path, "Check for private paths, credentials or unsafe content")
    require(not any(unicodedata.category(c) in {"Cc", "Cs"} and c != "\n" for c in value),
            path, "Remove non-printing characters")
    if "://" in value:
        require(path.endswith(".source") and value.startswith("https://") and
                not re.search(r"[\s\\?#@]", value), path,
                "Use a plain identifier or a direct HTTPS source without parameters")
        parts = urlsplit(value)
        require(re.fullmatch(r"(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}", parts.netloc)
                and not parts.netloc.lower().endswith((".local", ".internal", ".localhost", ".org.invalid"))
                and not re.search(r"(^|\.)arxiv\.org$", parts.netloc, re.I)
                and value.count("://") == 1, path, "Use a public source or library route")


def shape(value, spec=SCHEMA, path="$"):
    """The small subset used by the bundled schema. No external reference resolution."""
    if "$ref" in spec:
        spec = SCHEMA["$defs"][spec["$ref"].split("/")[-1]]
    t = spec["type"]
    require(type(value) is {"object": dict, "string": str, "array": list, "integer": int}[t],
            path, f"Expected {t}")
    if t == "object":
        for name in spec["required"]:
            require(name in value, path, f"Missing {name}")
        require(value.keys() <= spec["properties"].keys(), path, "Unexpected field")
        for name, field in value.items():
            shape(field, spec["properties"][name], f"{path}.{name}")
    elif t == "array":
        require(spec["minItems"] <= len(value) <= spec["maxItems"], path, "Wrong number of entries")
        for i, item in enumerate(value):
            shape(item, spec["items"], f"{path}[{i}]")
    elif t == "integer":
        require(spec["minimum"] <= value <= spec["maximum"], path, "Out of range")
    else:
        require(spec.get("minLength", 0) <= len(value.strip()) and len(value) <= spec.get("maxLength", LIMIT),
                path, "Text is empty or too long")
        if "const" in spec:
            require(value == spec["const"], path, "Unsupported format")
        if "enum" in spec:
            require(value in spec["enum"], path, "Choose " + ", ".join(spec["enum"]))
        if "pattern" in spec:
            require(re.fullmatch(spec["pattern"], value), path, "Does not match the field format")
        if spec.get("format") == "date":
            try:
                when = date.fromisoformat(value)
            except ValueError:
                raise Invalid(f"{path} — Use YYYY-MM-DD") from None
            require(when.isoformat() == value and when <= datetime.now(timezone.utc).date(), path,
                    "Use the real UTC date, no later than today")
        public_text(value, path)


def digest(data):
    payload = {k: v for k, v in data.items() if k not in ("reviews", "stage")}
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def norm(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def validate(data):
    shape(data)
    p, stage = data["problem"], data["stage"]
    if stage != "draft":
        require("contributor" in data, "$", "Add a public contributor alias")
        require(p["statement"].strip(), "problem", "State the exact question and scope")
        require(any(data[k] for k in ROWS), "$", "Add a concrete contribution")
    ids = {p["id"]}
    docs, hashes, filenames = {}, set(), set()
    authors = {norm(data.get("contributor", ""))}
    for i, d in enumerate(data["documents"]):
        path = f"documents[{i}]"
        require(d["ref"] not in docs, path, "Use a unique source reference")
        if d.get("sha256"):
            require(d["sha256"] not in hashes, path, "Reuse the existing source for this edition")
            hashes.add(d["sha256"])
        require([v["unit"] for v in d["notes"]] == list(range(1, d["units"] + 1)), path,
                "Record each unit in order exactly once")
        authors.add(norm(d["reader"]))
        docs[d["ref"]] = d

    used = set()
    for i, node in enumerate(data["items"]):
        path = f"items[{i}]"
        status = node["status"]
        require(node["id"] not in ids, path, "Duplicate item ID")
        require(node["parent"] in ids, path, "Parent must be the problem or an earlier item")
        dependencies = set(node["depends_on"])
        require(len(dependencies) == len(node["depends_on"]) and dependencies <= ids - {p["id"]},
                path, "Dependencies must be distinct earlier items")
        if status in ("claimed", "proved", "refuted"):
            require(node["checks"], path, "List the ordered verification steps")
        if status in ("proved", "refuted"):
            require(node["sources"] and node.get("basis"), path, "Cite a source and explain the proposed label")
        if status in ("tool", "evidence"):
            require(node["sources"], path, "Cite a source card")
        for s in node["sources"]:
            require(s["doc"] in docs and s["unit"] <= docs[s["doc"]]["units"],
                    path, "Reference a recorded unit of a fully read source")
            used.add(s["doc"])
        ids.add(node["id"])

    for i, route in enumerate(data["routes"]):
        path = f"routes[{i}]"
        require(route["item"] in ids, path, "Unknown route target")
        require(norm(route["test"]) != norm(route["stop"]), path, "Distinguish the test and stopping criterion")

    pending = set()
    for i, request in enumerate(data["still_to_fetch"]):
        path = f"still_to_fetch[{i}]"
        require(request["needed_for"] in ids, path, "Unknown fetch target")
        ref = request["ref"]
        require(ref not in docs and ref not in pending, path, "Keep one request per missing edition")
        name = request["save_as"]
        require(name.lower().endswith((".pdf", ".djvu", ".html", ".ps")) and
                norm(name) not in filenames, path, "Use a unique STF name with the correct source extension")
        require(request["paywalled"] == "no" or "://" not in request["source"], path,
                "For restricted or unconfirmed access give a DOI or library route")
        pending.add(ref)
        filenames.add(norm(name))

    reviews = data["reviews"]
    if stage == "checked":
        require(reviews and all(r["verdict"] == "pass" for r in reviews), "reviews",
                "Checked contributions need an independent pass and no unresolved revisions")
        require(used == docs.keys(), "documents", "Link every checked card to its specific items")
    signature = digest(data)
    reviewers = set()
    last = max((r["date"] for k in ("documents", "searches") for r in data[k]), default="")
    for i, review in enumerate(reviews):
        path = f"reviews[{i}]"
        person = norm(review["reviewer"])
        require(person not in authors and person not in reviewers, path, "Use a distinct independent reviewer")
        require(review["digest"] == signature, path, "Review is stale or for another version")
        require(review["date"] >= last, path, "Review predates the work")
        reviewers.add(person)
    return signature


def safe_cell(value):
    text = str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + text
    return text


def csv_text(header, rows):
    import io
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(header)
    for row in rows:
        writer.writerow([safe_cell(v) for v in row])
    return buffer.getvalue()


def render(data):
    """Render from an untrusted proposal without changing any catalogue status."""
    signature = validate(data)
    p, docs, items = data["problem"], data["documents"], data["items"]
    pending, routes = data["still_to_fetch"], data["routes"]
    targets = {d["ref"]: [] for d in docs}
    root = dict(id=p["id"], parent="", title=p["title"], status="group",
                summary=p["statement"] or "Statement needed.", sources=[], equations=[], checks=[])
    nodes = [root]
    for row in items:
        node = {key: row[key] for key in ("id","parent","title","summary","checks","equations","status")}
        # A proposal never promotes a theorem or changes the catalogue.
        if row["status"] in ("proved", "refuted"):
            node["summary"] = f"Proposed label {row['status']}. {row['basis']} " + node["summary"]
            node["status"] = "claimed"
        node["sources"] = []
        for s in row["sources"]:
            node["sources"].append({"doc": s["doc"], "how": f"Unit {s['unit']}. {s['how']}"})
            if row["id"] not in targets[s["doc"]]:
                targets[s["doc"]].append(row["id"])
        nodes.append(node)
    preview = dict(
        id=p["id"], status="unknown", status_why="Unmerged community proposal. Preserve the current map.",
        statement=root["summary"],
        basis=f"Contributor reports {len(docs)} source readings. Verify them against the originals.",
        nodes=nodes,
        left=[{"nodes": [r["item"]], "text": f"{r['change']} {r['test']} Stop if {r['stop']}"} for r in routes],
        do_not_redo=[f"{r['item']} · {r['approach']} · {r['boundary']} · {r['obstruction']}" for r in routes],
        before_you_start=[f"{x['id']} depends on {', '.join(x['depends_on'])}"
                          for x in items if x["depends_on"]],
        not_used=[], read=[], to_read_next=[x["ref"] for x in pending],
        update="Unmerged proposal. Check the submitted cards, dependencies and review before use.")
    bundle = {"format": "stemularity.preview.v1", "stage": data["stage"], "digest": signature,
              "projection": preview, "proposal": data}
    ledger = []
    for d in docs:
        scope = "cover to cover" if d["scope"] == "whole" else d["scope"]
        ledger.append([d["ref"], "", "", d["units"], scope, d["date"], d["reader"],
                       " | ".join(d["card"]["issues"]), " | ".join(targets[d["ref"]]),
                       "pending merge", "pending maintainer acceptance", "no"])
    for r in pending:
        ledger.append([r["ref"], "", r["source"], "", "not read, awaiting authorized copy", "", "",
                       "", r["needed_for"], "no", "no", "no"])
    return {
        "proposal-preview.json": json.dumps(bundle, ensure_ascii=False, indent=2) + "\n",
        "Read ledger.csv": csv_text(["ref", "D number", "path or link", "pages", "read", "date",
                                     "model", "errors found", "items that use it", "on map",
                                     "card complete", "private"], ledger),
        "Still to fetch.csv": csv_text(
            ["citation", "why it is needed", "best legal source", "paywalled", "save as"],
            ([r[k] for k in ("citation", "needed_for", "source", "paywalled", "save_as")] for r in pending)),
        "Search log.csv": csv_text(["database", "query", "date", "outcome"],
            ([s[k] for k in ("database", "query", "date", "outcome")] for s in data["searches"])),
    }


def write_preview(data, directory):
    outputs = render(data)
    directory = Path(directory)
    directory.mkdir(exist_ok=False)
    for name, body in outputs.items():
        with (directory / name).open("x", encoding="utf-8", newline="") as f:
            f.write(body)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    options = cli.add_mutually_exclusive_group()
    options.add_argument("--digest", action="store_true", help="Print the exact review digest only")
    options.add_argument("--export", type=Path, metavar="NEW_FOLDER",
                         help="Write unmerged preview and CSV files to a new folder")
    cli.add_argument("--require", choices=("submitted", "checked"), help="Reject less advanced stages")
    args = cli.parse_args(argv)
    try:
        data = load(args.file)
        signature = validate(data)
        if args.require:
            require(data["stage"] in (args.require, "checked"), "stage", "Proposal is not at required stage")
        if args.digest:
            print(signature)
            return 0
        if args.export:
            write_preview(data, args.export)
        print(f"Valid {data['stage']} structure. No review, publication or status change performed.")
        print(" | ".join(f"{k} {len(data[k])}" for k in ROWS))
        return 0
    except Invalid as exc:
        print(f"Rejected. {exc}", file=sys.stderr)
    except FileExistsError:
        print("Choose a new output directory. Existing files are protected.", file=sys.stderr)
    except (ValueError, OSError, RecursionError):
        print("Cannot process this file. Check UTF-8 JSON, input size and destination.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
