"""Compare two CSV snapshots by a unique key. Python 3.9+."""
import argparse
import csv
import json
import sys


def snapshot(path, key):
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source, strict=True)
        fields = reader.fieldnames or []
        if key not in fields or len(set(fields)) != len(fields) or not all(fields):
            raise ValueError(f"{path}: expected unique headers including {key!r}")
        rows = {}
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{reader.line_num}: wrong column count")
            identity = row[key]
            if not identity.strip() or identity in rows:
                raise ValueError(f"{path}:{reader.line_num}: blank or duplicate {key}")
            rows[identity] = row
        return fields, rows


def compare(before, after, key):
    fields, old = snapshot(before, key)
    new_fields, new = snapshot(after, key)
    if set(fields) != set(new_fields):
        raise ValueError("column names differ between files")
    changed = {}
    for identity in sorted(old.keys() & new.keys()):
        edits = {}
        for field in fields:
            a, b = old[identity][field], new[identity][field]
            if a != b:
                edits[field] = {"from": a, "to": b}
        if edits:
            changed[identity] = edits
    return {"added": sorted(new.keys() - old.keys()),
            "removed": sorted(old.keys() - new.keys()), "changed": changed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--key", required=True)
    parser.add_argument("--check", action="store_true", help="exit 1 on differences")
    args = parser.parse_args()
    try:
        result = compare(args.before, args.after, args.key)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return int(args.check and any(result.values()))


if __name__ == "__main__":
    sys.exit(main())
