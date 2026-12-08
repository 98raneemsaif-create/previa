"""Command line: python -m previa {run,inject,personas,verify}."""
from __future__ import annotations

import argparse
import sys

from . import SPEC_VERSION, __version__, config as C
from .export import inject_into_html, write_all
from .pipeline import run


def _cmd_run(a: argparse.Namespace) -> int:
    res = write_all(a.out, a.data, a.llm_limit)
    d = res.df
    print(f"PREVIA {__version__} ({SPEC_VERSION}) - synthetic data only")
    print(f"customers: {len(d)}  segments: {d.segment.value_counts().to_dict()}")
    print(f"actions:   {d.action.value_counts().to_dict()}")
    print(f"budget SAR {res.budget:.0f}  spent SAR {res.spent:.2f}")
    print(f"wrote {a.out}/decisions.json, prototype_data.json, summary.json and {a.data}/customers.csv")
    return 0


def _cmd_inject(a: argparse.Namespace) -> int:
    print(f"engine output embedded into {inject_into_html(a.html, a.output)}")
    return 0


def _cmd_personas(_: argparse.Namespace) -> int:
    d = run().df.set_index("customer_id")
    print(f"{'id':6} {'segment':14} {'LSS':>4} {'VDS':>4} {'gap':>4} {'action':17} {'priority':8} benefits")
    for cid in C.PERSONAS:
        r = d.loc[cid]
        print(f"{cid:6} {r.segment:14} {round(r.LSS):>4} {round(r.VDS):>4} {round(r.gap):>4} {r.action:17} "
              f"{r.priority:8} {list(r.options)} {r.cost}")
    return 0


def _cmd_verify(_: argparse.Namespace) -> int:
    import subprocess
    return subprocess.call([sys.executable, "-m", "pytest", "-q", "tests"])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="previa", description="PREVIA decision engine (synthetic data).")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="generate data, score, decide and export JSON/CSV")
    r.add_argument("--out", default="output")
    r.add_argument("--data", default="data")
    r.add_argument("--llm-limit", type=int, default=0, help="max customers to explain with Gemini (needs GEMINI_API_KEY)")
    r.set_defaults(fn=_cmd_run)
    i = sub.add_parser("inject", help="embed fresh engine output into the prototype HTML")
    i.add_argument("html")
    i.add_argument("--output", default=None)
    i.set_defaults(fn=_cmd_inject)
    sub.add_parser("personas", help="print the 9 demo personas").set_defaults(fn=_cmd_personas)
    sub.add_parser("verify", help="run the test-suite").set_defaults(fn=_cmd_verify)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
