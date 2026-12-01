# rabdiag

A small, installable Python CLI that diagnoses a developer machine.
It inspects the **Python version**, **disk space**, **environment variables**
and **developer tools**, then prints a **human-readable report** or
**structured JSON**, and returns **meaningful exit codes** for scripts and CI.

Built for the RabTech Academy Python Software Engineering internship (Task 2).

## Features

- Python check: version, implementation, executable, virtualenv detection
- Disk check: total / used / free space with warning and failure thresholds
- Environment check: selected variables; values of names containing
  `TOKEN`, `KEY`, `SECRET`, `PASSWORD` are always masked
- Tools check: `git`, `pip`, `python3`, `node`, `docker`, `make`, `gcc`, `curl`
- Optional analysis of event files (JSON or JSON Lines) with `--events`
- Zero runtime dependencies, standard library only

## Installation

```bash
git clone <your-repository-url>
cd rabdiag

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
```

This installs the `rabdiag` console command (also runnable as `python -m rabdiag`).

## Usage

```bash
rabdiag                                  # human-readable report
rabdiag --format json                    # structured JSON
rabdiag -o report.txt                    # write report to a file
rabdiag --path /home --env PATH --env HOME
rabdiag --events examples/sample_events.jsonl
rabdiag --version
```

| Option | Description |
| --- | --- |
| `--format {text,json}` | Output format (default `text`) |
| `-o, --output FILE` | Write the report to a file |
| `--path PATH` | Path used for the disk check (default: filesystem root) |
| `--env NAME` | Environment variable to report; repeatable |
| `--events FILE` | Analyse an events file (JSON array, `{"events": [...]}` or JSONL) |

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | All checks passed |
| 1 | Warnings (for example low disk space or an optional tool is missing) |
| 2 | At least one check failed (Python too old, disk critically low, `git` or `pip` missing) |
| 64 | Invalid usage or unreadable input/output file |

Example in a script:

```bash
rabdiag --format json -o report.json
case $? in
  0) echo "healthy" ;;
  1) echo "warnings, see report.json" ;;
  2) echo "failure" ; exit 1 ;;
esac
```

## Thresholds

- Disk: WARN below 10% free, FAIL below 3% free
- Python: FAIL below 3.8
- Tools: FAIL if `git` or `pip` is missing, WARN if any other tool is missing

## Sample reports

See the [`examples/`](examples) folder:

- `sample_report.txt` - human-readable report
- `sample_report.json` - JSON report
- `sample_events.jsonl` - sample events used for the reports

## Project layout

```
rabdiag/
├── pyproject.toml
├── README.md
├── src/rabdiag/
│   ├── cli.py       # argument parsing, exit codes
│   ├── checks.py    # python, disk, env and tools checks
│   ├── events.py    # events file loading and summary
│   └── report.py    # text and JSON rendering
├── tests/
└── examples/
```

## Running the tests

```bash
pytest
```

## License

MIT
