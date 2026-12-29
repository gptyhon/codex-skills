"""Check a user-supplied, anonymized JSON export. No network or external tools."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys


LIMIT = 2 * 1024 * 1024
URL = re.compile(r"https://example[.]invalid/[a-zA-Z0-9_-]{1,64}")
FIELDS = {"url", "seq", "title", "status", "body_ok", "images_expected", "images_verified"}


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def classify(row):
    status = row["status"]
    if status != "stored":
        return status, [status]
    body = row.get("body_ok")
    expected = row.get("images_expected")
    verified = row.get("images_verified")
    reasons = []
    if body is not True:
        reasons.append("body_incomplete" if body is False else "body_unverified")
    if expected is None or verified is None:
        reasons.append("images_unverified")
    elif verified > expected:
        reasons.append("image_count_conflict")
    elif verified < expected:
        reasons.append("missing_images")
    if body is False or "missing_images" in reasons:
        return "incomplete", reasons
    return ("unknown" if reasons else "complete"), reasons


def check(data):
    if not isinstance(data, list) or not data:
        raise ValueError("Expected a nonempty list")
    groups = defaultdict(dict)
    by_title = defaultdict(set)
    for index, row in enumerate(data, 1):
        if not isinstance(row, dict) or not set(row) <= FIELDS:
            raise ValueError("Invalid record")
        link, seq, title = row.get("url"), row.get("seq"), row.get("title", "")
        if not isinstance(link, str) or not URL.fullmatch(link):
            raise ValueError("Use a URL alias")
        if type(seq) is not int or seq < 1 or seq in groups[link]:
            raise ValueError("Ambiguous order")
        if not isinstance(title, str) or row.get("status") not in ("failed", "skipped", "stored"):
            raise ValueError("Invalid observation")
        if "body_ok" in row and type(row["body_ok"]) is not bool:
            raise ValueError("Expected a boolean")
        for key in ("images_expected", "images_verified"):
            if key in row and (type(row[key]) is not int or row[key] < 0):
                raise ValueError("Invalid count")
        title = title.strip()
        if title:
            by_title[title].add(link)
        groups[link][seq] = (index, title, *classify(row))

    entries = []
    for link, observations in groups.items():
        ordered = [observations[seq] for seq in sorted(observations)]
        issues = [{"row": i, "status": status, "reasons": reasons}
                  for i, _, status, reasons in ordered if status != "complete"]
        latest = ordered[-1][2]
        if latest == "complete" and any(i["status"] != "unknown" for i in issues):
            latest = "recovered"
        same_title = any(len(by_title[title]) > 1 for _, title, _, _ in ordered)
        entries.append({"url": link, "rows": [v[0] for v in ordered], "result": latest,
                        "issues": issues, "same_title": same_title})
    return {"records": len(data), "links": len(entries),
            "counts": dict(Counter(e["result"] for e in entries)), "entries": entries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", help="Sanitized JSON file or - for stdin")
    args = parser.parse_args()
    try:
        if args.sample == "-":
            raw = sys.stdin.buffer.read(LIMIT + 1)
        else:
            path = Path(args.sample)
            if path.is_symlink() or not path.is_file():
                raise ValueError("Expected a regular file")
            with path.open("rb") as stream:
                raw = stream.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("File too large")
        report = check(json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields))
    except (OSError, ValueError, RecursionError):
        parser.error("Provide a valid anonymized UTF-8 JSON sample up to 2 MiB. See SKILL.md.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
