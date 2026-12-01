"""Command-line interface.

Exit codes:
    0   all checks passed
    1   warnings found
    2   at least one check failed
    64  invalid usage or unreadable input
"""

import argparse
import sys

from . import __version__
from .checks import FAIL, OK, WARN, overall_status, run_all
from .events import load_events, summarize_events
from .report import build_report, to_json, to_text

EXIT_CODES = {OK: 0, WARN: 1, FAIL: 2}
EXIT_USAGE = 64


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("%s: error: %s\n" % (self.prog, message))
        raise SystemExit(EXIT_USAGE)


def build_parser():
    parser = _Parser(prog="rabdiag", description="Run developer environment diagnostics.")
    parser.add_argument("--version", action="version", version="rabdiag " + __version__)
    parser.add_argument(
        "--format", choices=("text", "json"), default="text", help="output format (default: text)"
    )
    parser.add_argument("--output", "-o", help="write the report to this file instead of stdout")
    parser.add_argument("--path", help="path used for the disk check (default: filesystem root)")
    parser.add_argument(
        "--env", action="append", metavar="NAME", help="environment variable to report (repeatable)"
    )
    parser.add_argument("--events", metavar="FILE", help="analyse an events file (JSON or JSONL)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        results = run_all(disk_path=args.path, env_names=args.env)
        if args.events:
            results.append(summarize_events(load_events(args.events)))
    except (OSError, ValueError) as exc:
        sys.stderr.write("rabdiag: error: %s\n" % exc)
        return EXIT_USAGE

    report = build_report(results)
    output = to_json(report) if args.format == "json" else to_text(report)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(output + "\n")
        except OSError as exc:
            sys.stderr.write("rabdiag: error: %s\n" % exc)
            return EXIT_USAGE
    else:
        print(output)

    return EXIT_CODES[overall_status(results)]


if __name__ == "__main__":
    sys.exit(main())
