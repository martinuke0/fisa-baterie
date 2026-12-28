import json
import sys
from pathlib import Path

from fisa_baterie.core import load_config, run

REQUIRED = ("kwh", "project", "prosumer", "previous_funding", "chemistry", "new_battery")


def _error(message: str) -> int:
    sys.stderr.write(json.dumps({"error": message}, ensure_ascii=False) + "\n")
    return 2


def _read_input(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="fisa-baterie")
    parser.add_argument("input", nargs="?", default="-")
    parser.add_argument("--config")
    args = parser.parse_args(argv)
    try:
        raw = _read_input(args.input)
    except (OSError, UnicodeError):
        return _error("Nu pot citi intrarea.")
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return _error("JSON invalid.")
    if not isinstance(payload, dict):
        return _error("Intrarea trebuie să fie un obiect JSON.")
    missing = [key for key in REQUIRED if key not in payload]
    if missing:
        return _error("Lipsesc câmpurile obligatorii: " + ", ".join(missing) + ".")
    try:
        config = load_config(args.config)
    except json.JSONDecodeError:
        return _error("Configurația nu este JSON valid.")
    except SystemExit as exc:
        message = exc.code if isinstance(exc.code, str) and exc.code else "Lipsește config/default.json"
        return _error(message)
    try:
        result = run(payload, config)
    except (TypeError, ValueError, KeyError):
        return _error("Datele nu pot fi calculate. Verifică intrarea și configul.")
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
