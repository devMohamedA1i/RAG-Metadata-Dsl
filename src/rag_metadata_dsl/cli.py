"""CLI for rag-metadata-dsl."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import MetadataFilter


def build_parser():
    p = argparse.ArgumentParser(
        prog="rag-metadata-dsl", description="Parse and evaluate metadata filters."
    )
    p.add_argument("expression", help="filter expression, e.g. lang:py year>=2025")
    p.add_argument("--record", help="JSON metadata record to test")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        filt = MetadataFilter.parse(args.expression)
        clause, params = filt.to_sql() if "contains" not in args.expression else ("", [])
        payload = {
            "terms": [
                {"field": t.field, "operator": t.operator, "value": t.value} for t in filt.terms
            ],
            "sql": clause,
            "params": params,
        }
        if args.record:
            payload["matches"] = filt.matches(json.loads(args.record))
        print(json.dumps(payload, indent=2) if args.json else f"{clause} params={params}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
