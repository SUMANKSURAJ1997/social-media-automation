"""Per-account upload history to prevent duplicate video/Short uploads even after Drive deletion."""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from typing import Any

HISTORY_DIR = "history"


def normalize_name(filename: str | None) -> str:
    """Normalize a filename for duplicate detection."""
    stem = re.sub(r"\.[^/.]+$", "", filename or "").strip().lower()
    stem = re.sub(r"\s+", " ", stem)
    return stem


def compute_sha256(file_path: str) -> str:
    """Compute SHA-256 hex digest of a local file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _history_path(account_slug: str) -> str:
    return os.path.join(HISTORY_DIR, f"{account_slug}.json")


def load_account_history(account_slug: str) -> list[dict[str, Any]]:
    """Load uploaded video records for a specific account."""
    path = _history_path(account_slug)
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
        return data if isinstance(data, list) else []


def is_duplicate_file_meta(
    account_slug: str,
    file_id: str | None,
    filename: str | None,
) -> bool:
    """Check if a Drive file ID or normalized filename was already uploaded for this account."""
    records = load_account_history(account_slug)
    norm = normalize_name(filename)
    for rec in records:
        if file_id and rec.get("file_id") == file_id:
            return True
        if norm and rec.get("normalized_name") == norm:
            return True
    return False


def is_duplicate_sha256(account_slug: str, sha256_hex: str) -> bool:
    """Check if exact video content (SHA-256) was already uploaded for this account."""
    records = load_account_history(account_slug)
    return any(rec.get("sha256") == sha256_hex for rec in records)


def record_account_upload(
    account_slug: str,
    file_id: str | None,
    filename: str | None,
    sha256_hex: str,
    title: str,
) -> None:
    """Append an upload record to history/<account_slug>.json."""
    os.makedirs(HISTORY_DIR, exist_ok=True)
    records = load_account_history(account_slug)
    records.append(
        {
            "file_id": file_id,
            "filename": filename,
            "normalized_name": normalize_name(filename),
            "sha256": sha256_hex,
            "title": title,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    with open(_history_path(account_slug), "w", encoding="utf-8") as fh:
        json.dump(records[-500:], fh, indent=2, ensure_ascii=False)
