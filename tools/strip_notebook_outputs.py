"""Git clean filter: remove outputs and execution counts from a notebook.

Reads the notebook from stdin and writes the stripped version to stdout.
Only the committed copy is stripped; your local file keeps its outputs.
Activated per clone with:  python tools/setup_git.py
Uses only the standard library (no nbstripout needed).
"""
import json
import sys


def main() -> None:
    raw = sys.stdin.buffer.read().decode("utf-8")
    try:
        nb = json.loads(raw)
    except json.JSONDecodeError:
        sys.stdout.buffer.write(raw.encode("utf-8"))   # not valid JSON: leave it alone
        return
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        meta = cell.get("metadata", {})
        for key in ("execution", "collapsed", "scrolled"):
            meta.pop(key, None)
    nb.get("metadata", {}).pop("widgets", None)
    out = json.dumps(nb, indent=1, ensure_ascii=False) + "\n"
    sys.stdout.buffer.write(out.encode("utf-8"))


if __name__ == "__main__":
    main()
