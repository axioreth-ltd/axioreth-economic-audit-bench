import json
from pathlib import Path
from axioreth_econ_bench.merkle import verify_audit_receipt_pack
from axioreth_econ_bench.runner import run_all


def test_economic_benchmark_and_merkle_receipts(tmp_path: Path):
    summary = run_all(tmp_path, n_boot=100)
    assert len(summary["records"]) == 12
    pack = json.loads((tmp_path / "audit_receipt_pack.json").read_text(encoding="utf-8"))
    findings = json.loads((tmp_path / "sample_findings.json").read_text(encoding="utf-8"))
    assert verify_audit_receipt_pack(pack, findings) is True

    # Verify AXIORETH hybrid achieves strong PR-AUC and positive net economic savings across all 3 domains
    for domain in ("freight", "invoices_ap", "insurance_claims"):
        ax = next(r for r in summary["records"] if r["domain"] == domain and r["detector"] == "AxiorethPublicHybrid")
        assert ax["pr_auc"] >= 0.85
        assert ax["net_economic_savings_usd"] > 0
        assert ax["pr_auc_ci95"][0] <= ax["pr_auc"] <= ax["pr_auc_ci95"][1]

    # Tamper detection check
    tampered = json.loads(json.dumps(findings))
    tampered[0]["exposure_usd"] = 0.0
    assert verify_audit_receipt_pack(pack, tampered) is False
