"""
Map Acme workflow custom fields → Jira custom fields via `field-mapping.yaml`
loaded at process start. Mapping is one-way (Acme → Jira); Jira → Acme uses
field-mapping.reverse.yaml for clarity.
"""
import os
from typing import Any

import yaml

_MAPPING: dict[str, str] = {}


def _load() -> None:
    global _MAPPING
    path = os.getenv("FIELD_MAPPING_PATH", "field-mapping.yaml")
    if not os.path.exists(path):
        _MAPPING = {}
        return
    with open(path, "r", encoding="utf-8") as fh:
        loaded = yaml.safe_load(fh) or {}
    if not isinstance(loaded, dict):
        _MAPPING = {}
        return
    _MAPPING = {str(k): str(v) for k, v in loaded.items()}


_load()


def apply_mapping(acme_fields: dict[str, Any]) -> dict[str, Any]:
    """Translate Acme field names to Jira custom-field ids."""
    out: dict[str, Any] = {}
    for acme_key, value in acme_fields.items():
        jira_key = _MAPPING.get(acme_key)
        if jira_key is None:
            # Unmapped — drop silently. Could log at debug.
            continue
        out[jira_key] = value
    return out
