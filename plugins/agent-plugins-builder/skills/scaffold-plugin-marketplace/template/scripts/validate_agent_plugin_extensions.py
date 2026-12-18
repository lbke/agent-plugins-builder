#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Validate the `extensions.com.openai` interface and review blocks of every Agent Plugins manifest
against schemas/agent-plugin-with-extensions.schema.json (OpenAI listing constraints:
lengths, category enum, HTTPS URLs, at most 5 positive and 3 negative test cases...).
Also checks that each `tools_triggered` is a tool name found in `mcp-servers/<plugin>/`
(static check; `eval_openai_tools.py` checks the real behaviour).

Part of the agent-plugins-builder template (https://github.com/lbke/agent-plugins-builder).
Self-contained: stdlib only.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse



def iter_plugin_dirs(plugin_path: Path) -> list[Path]:
    """Accept a single plugin folder or a folder of plugins (each with a plugin.json)."""
    plugin_root = plugin_path.resolve()
    if not plugin_root.exists():
        raise FileNotFoundError(f"Plugin path not found: {plugin_root}")
    if (plugin_root / "plugin.json").exists():
        return [plugin_root]
    plugin_dirs = sorted(
        child for child in plugin_root.iterdir()
        if child.is_dir() and (child / "plugin.json").exists()
    )
    if not plugin_dirs:
        raise FileNotFoundError(f"No plugin manifests found under {plugin_root}.")
    return plugin_dirs


def load_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"Missing JSON file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def get_interface_from_plugin(plugin_data: dict[str, Any]) -> dict[str, Any]:
    extensions = plugin_data.get("extensions") or {}
    openai = extensions.get("com.openai") or {}
    interface = openai.get("interface") or {}
    if not isinstance(interface, dict):
        return {}
    return interface


def get_review_from_plugin(plugin_data: dict[str, Any]) -> dict[str, Any]:
    review = ((plugin_data.get("extensions") or {}).get("com.openai") or {}).get("review") or {}
    return review if isinstance(review, dict) else {}


def validate_test_cases(review: dict[str, Any], plugin_dir: Path) -> list[str]:
    """Positive cases need tools_triggered; when the plugin has an MCP server folder, the name must appear in it."""
    errors: list[str] = []
    server_dir = plugin_dir.parent.parent / "mcp-servers" / plugin_dir.name
    sources = ""
    if server_dir.is_dir():
        sources = "\n".join(
            path.read_text(encoding="utf-8", errors="ignore") for path in server_dir.rglob("*")
            if path.is_file() and path.suffix in {".py", ".ts", ".js", ".json"}
            and not any(part.startswith(".") or part in {"node_modules", "__pycache__"} for part in path.parts))
    for idx, case in enumerate((review.get("test_cases") or {}).get("positive") or []):
        tool = case.get("tools_triggered") if isinstance(case, dict) else None
        if not tool:
            errors.append(f"$.review.test_cases.positive[{idx}].tools_triggered is required")
        elif sources and f'"{tool}"' not in sources and f"'{tool}'" not in sources:
            errors.append(f"$.review.test_cases.positive[{idx}].tools_triggered '{tool}' not found in {server_dir}")
    return errors


def validate_string_constraints(value: Any, schema: dict[str, Any], path: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, str):
        return [f"{path} must be a string"]

    if "minLength" in schema and len(value) < schema["minLength"]:
        errors.append(
            f"{path} is shorter than {schema['minLength']} characters")
    if "maxLength" in schema and len(value) > schema["maxLength"]:
        errors.append(f"{path} exceeds {schema['maxLength']} characters")
    if "pattern" in schema and re.match(schema["pattern"], value) is None:
        errors.append(f"{path} does not match the expected pattern")
    if schema.get("format") == "uri":
        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{path} must be a valid HTTPS URL")
    return errors


def validate_schema(data: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []

    if "$ref" in schema:
        return errors

    if "type" in schema and schema["type"] == "object":
        if not isinstance(data, dict):
            return [f"{path} must be an object"]

        required = schema.get("required", [])
        for key in required:
            if key not in data:
                errors.append(f"{path}.{key} is required")

        properties = schema.get("properties", {})
        for key, value in data.items():
            if key not in properties:
                if schema.get("additionalProperties") is False:
                    errors.append(f"{path}.{key} is not allowed")
                continue
            errors.extend(validate_schema(
                value, properties[key], f"{path}.{key}"))
        return errors

    if "type" in schema and schema["type"] == "array":
        if not isinstance(data, list):
            return [f"{path} must be an array"]
        if "minItems" in schema and len(data) < schema["minItems"]:
            errors.append(f"{path} has fewer than {schema['minItems']} items")
        if "maxItems" in schema and len(data) > schema["maxItems"]:
            errors.append(f"{path} has more than {schema['maxItems']} items")
        item_schema = schema.get("items", {})
        for idx, item in enumerate(data):
            errors.extend(validate_schema(item, item_schema, f"{path}[{idx}]"))
        return errors

    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path} is not one of the allowed values")
        return errors

    if "oneOf" in schema:
        for candidate in schema["oneOf"]:
            candidate_errors = validate_schema(data, candidate, path)
            if not candidate_errors:
                return []
        return [f"{path} does not match any allowed schema variant"]

    if "type" in schema and schema["type"] == "string":
        errors.extend(validate_string_constraints(data, schema, path))
        return errors

    if "properties" in schema and isinstance(data, dict):
        return validate_schema(data, {"type": "object", **schema}, path)

    return []


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate the com.openai interface block using its JSON schema file."
    )
    parser.add_argument(
        "--plugin-path",
        type=Path,
        default=Path("plugins"),
        help="Plugin directory or plugins root containing the root plugin.json manifests.",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=Path("schemas/agent-plugin-with-extensions.schema.json"),
        help="Path to the JSON schema file (default: schemas/agent-plugin-with-extensions.schema.json).",
    )
    args = parser.parse_args()

    plugin_dirs = iter_plugin_dirs(args.plugin_path)
    schema_path = args.schema.resolve()

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")

    schema = load_json(schema_path)
    interface_schema = schema.get("$defs", {}).get("interface", schema)
    review_schema = schema.get("$defs", {}).get("review")
    failures: list[str] = []

    for plugin_dir in plugin_dirs:
        plugin_data = load_json(plugin_dir / "plugin.json")
        interface_data = get_interface_from_plugin(plugin_data)
        errors = validate_schema(interface_data, interface_schema)
        review_data = get_review_from_plugin(plugin_data)
        if review_schema:
            errors.extend(validate_schema(review_data, review_schema, "$.review"))
        errors.extend(validate_test_cases(review_data, plugin_dir))
        if errors:
            failures.append(f"{plugin_dir.name}:")
            for item in errors:
                failures.append(f"  - {item}")
            continue
        print(f"OpenAI interface and review validation passed for {plugin_dir.name}.")

    if failures:
        print("OpenAI interface and review validation failed:")
        for item in failures:
            print(item)
        return 1

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # pragma: no cover
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
