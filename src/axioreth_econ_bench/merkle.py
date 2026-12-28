"""Deterministic SHA-256 Merkle audit-receipt generator, verifier, and CSV/JSON exporter."""
from __future__ import annotations
import csv
import hashlib
import io
import json
from typing import Any


def canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def merkle_root(leaf_hashes: list[str]) -> str:
    if not leaf_hashes:
        return sha256_hex(b"")
    level = list(leaf_hashes)
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        level = [sha256_hex((level[i] + level[i + 1]).encode("ascii")) for i in range(0, len(level), 2)]
    return level[0]


def build_audit_receipt_pack(findings: list[dict[str, Any]], metadata: dict[str, Any]) -> dict[str, Any]:
    leaves = [
        {"index": i, "finding_id": str(f.get("id", i)), "sha256": sha256_hex(canonical_json(f))}
        for i, f in enumerate(findings)
    ]
    root = merkle_root([l["sha256"] for l in leaves])
    pack = {
        "schema": "axioreth.audit.receipt.pack.v1",
        "issuer": "AXIORETH LTD (UK Co. No. 17652441)",
        "metadata": metadata,
        "finding_count": len(leaves),
        "merkle_root": root,
        "leaves": leaves,
    }
    pack["pack_sha256"] = sha256_hex(canonical_json({k: v for k, v in pack.items() if k != "pack_sha256"}))
    return pack


def verify_audit_receipt_pack(pack: dict[str, Any], findings: list[dict[str, Any]]) -> bool:
    if pack.get("finding_count") != len(findings):
        return False
    expected = [sha256_hex(canonical_json(f)) for f in findings]
    if expected != [l["sha256"] for l in pack.get("leaves", [])]:
        return False
    if merkle_root(expected) != pack.get("merkle_root"):
        return False
    expected_pack = sha256_hex(canonical_json({k: v for k, v in pack.items() if k != "pack_sha256"}))
    return expected_pack == pack.get("pack_sha256")


def export_summary_csv(records: list[dict[str, Any]]) -> str:
    buf = io.StringIO()
    cols = ["id", "domain", "detector", "pr_auc", "f1", "precision", "recall", "net_economic_savings_usd", "leakage_prevented_usd", "review_cost_usd", "est_cpu_joules_per_1m"]
    w = csv.DictWriter(buf, fieldnames=cols)
    w.writeheader()
    for r in records:
        w.writerow({c: r.get(c, "") for c in cols})
    return buf.getvalue()
