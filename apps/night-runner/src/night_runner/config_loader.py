from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any


ALLOWED_MUTATIONS = {
    "signal_config.yaml",
    "factor_weights.json",
    "event_mapping.yaml",
    "ranking_rules.yaml",
}


def _parse_scalar(raw: str) -> Any:
    text = raw.strip()
    if text.startswith("[") and text.endswith("]"):
        return ast.literal_eval(text)
    if text in {"true", "false"}:
        return text == "true"
    if text.replace(".", "", 1).isdigit():
        return float(text) if "." in text else int(text)
    return text.strip('"').strip("'")


def _parse_simple_yaml(path: Path) -> dict[str, Any]:
    root: dict[str, Any] = {}
    stack: list[tuple[int, dict[str, Any]]] = [(0, root)]

    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        key, _, raw_value = line.strip().partition(":")
        while len(stack) > 1 and indent < stack[-1][0]:
            stack.pop()
        current = stack[-1][1]
        if raw_value.strip():
            current[key] = _parse_scalar(raw_value)
            continue
        child: dict[str, Any] = {}
        current[key] = child
        stack.append((indent + 2, child))
    return root


def load_config_file(path: Path) -> dict[str, Any]:
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    if path.suffix in {".yaml", ".yml"}:
        return _parse_simple_yaml(path)
    raise ValueError(f"Unsupported config format: {path}")


def load_config_bundle(config_root: str | Path) -> dict[str, dict[str, Any]]:
    root = Path(config_root)
    return {
        file_name: load_config_file(root / file_name)
        for file_name in sorted(ALLOWED_MUTATIONS)
    }


def load_search_space(path: str | Path) -> dict[str, Any]:
    return load_config_file(Path(path))


def load_program_markdown(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def validate_mutated_files(mutated_files: list[str]) -> None:
    illegal = [file_name for file_name in mutated_files if file_name not in ALLOWED_MUTATIONS]
    if illegal:
        raise ValueError(f"Night Lab may not mutate non-config files: {', '.join(illegal)}")
