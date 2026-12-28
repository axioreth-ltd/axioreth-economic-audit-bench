"""Reproducible adversarial economic-agent benchmark with FP/FN cost curves, 95% CIs, and Merkle receipts."""
from __future__ import annotations
import json
import platform
import time
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import RobustScaler

from .merkle import build_audit_receipt_pack, export_summary_csv
from .scenarios import generate_domain_scenario

CPU_CORE_TDP_WATTS = 15.0
DOMAINS = ["freight", "invoices_ap", "insurance_claims"]
REVIEW_COST_PER_FLAG_USD = {"freight": 18.0, "invoices_ap": 35.0, "insurance_claims": 95.0}


def bootstrap_ci(y_true: np.ndarray, y_val: np.ndarray, fn, n_boot: int = 1000, seed: int = 42):
    rng = np.random.default_rng(seed)
    pt = float(fn(y_true, y_val))
    n = len(y_true)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yt = y_true[idx]
        if len(np.unique(yt)) < 2:
            continue
        vals.append(float(fn(yt, y_val[idx])))
    lo, hi = np.percentile(vals, [2.5, 97.5]) if vals else (pt, pt)
    return round(pt, 4), round(float(lo), 4), round(float(hi), 4)


def axioreth_public_hybrid_score(X_tr: np.ndarray, X_te: np.ndarray, rule_flags_te: np.ndarray) -> np.ndarray:
    """
    MIT Open-Source Public Reference Hybrid Evaluator (no proprietary PFX internals):
    Combines deterministic policy rule signals with robust per-feature Median/MAD tail z-scores
    and top-3 feature excess aggregation.
    """
    med = np.median(X_tr, axis=0)
    mad = np.median(np.abs(X_tr - med), axis=0)
    scale = np.where(mad > 1e-6, mad, np.std(X_tr, axis=0) + 1e-6)
    z = np.abs(0.6745 * (X_te - med) / scale)
    z_top = np.mean(np.sort(z, axis=1)[:, -3:], axis=1)
    z_norm = z_top / (1.0 + z_top)
    return 0.55 * z_norm + 0.45 * rule_flags_te


def run_all(output_dir: Path, n_boot: int = 1000) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    sample_findings = []

    for domain in DOMAINS:
        X, rule_flags, y, exposure = generate_domain_scenario(domain, n=3000, anomaly_rate=0.08, seed=42)
        # Split normal-only train (first 1200 normal rows) vs held-out mixed test (remaining rows)
        norm_idx = np.where(y == 0)[0]
        tr_idx = norm_idx[:1200]
        te_mask = np.ones(len(y), dtype=bool)
        te_mask[tr_idx] = False
        X_tr = X[tr_idx]
        X_te, rf_te, y_te, exp_te = X[te_mask], rule_flags[te_mask], y[te_mask], exposure[te_mask]
        rev_cost = REVIEW_COST_PER_FLAG_USD[domain]

        scaler = RobustScaler().fit(X_tr)
        Z_tr = np.clip(scaler.transform(X_tr), -10.0, 10.0)
        Z_te = np.clip(scaler.transform(X_te), -10.0, 10.0)

        detectors = ["AxiorethPublicHybrid", "NaiveRulesOnly", "IsolationForest", "LocalOutlierFactor"]
        for det in detectors:
            c0 = time.process_time()
            w0 = time.perf_counter()
            if det == "AxiorethPublicHybrid":
                scores = axioreth_public_hybrid_score(X_tr, X_te, rf_te)
            elif det == "NaiveRulesOnly":
                scores = rf_te.copy()
            elif det == "IsolationForest":
                clf = IsolationForest(n_estimators=150, random_state=42, n_jobs=1).fit(Z_tr)
                scores = -clf.score_samples(Z_te)
            else:
                clf = LocalOutlierFactor(n_neighbors=20, novelty=True, n_jobs=1).fit(Z_tr)
                scores = -clf.score_samples(Z_te)
            wall_s = max(time.perf_counter() - w0, 1e-9)
            cpu_s = max(time.process_time() - c0, 1e-9)

            # Cost-optimal operating point on FP/FN economic curve
            if det == "NaiveRulesOnly":
                thresh = 0.5
            else:
                qs = np.quantile(scores, np.linspace(0.75, 0.97, 45))
                best_net, thresh = -1e18, float(qs[0])
                for q in qs:
                    p = (scores >= q).astype(int)
                    saved = float(exp_te[(p == 1) & (y_te == 1)].sum())
                    cost = float((p == 1).sum()) * rev_cost
                    if saved - cost > best_net:
                        best_net, thresh = saved - cost, float(q)

            preds = (scores >= thresh).astype(int)
            pr_auc, pr_lo, pr_hi = bootstrap_ci(y_te, scores, average_precision_score, n_boot=n_boot)
            f1, f1_lo, f1_hi = bootstrap_ci(y_te, preds, lambda yt, yp: f1_score(yt, yp, zero_division=0), n_boot=n_boot)
            prec = round(float(precision_score(y_te, preds, zero_division=0)), 4)
            rec = round(float(recall_score(y_te, preds, zero_division=0)), 4)

            tp_saved = round(float(exp_te[(preds == 1) & (y_te == 1)].sum()), 2)
            fn_missed = round(float(exp_te[(preds == 0) & (y_te == 1)].sum()), 2)
            total_rev_cost = round(float((preds == 1).sum()) * rev_cost, 2)
            net_savings = round(tp_saved - total_rev_cost, 2)
            joules_1m = round((cpu_s * CPU_CORE_TDP_WATTS) * (1_000_000.0 / len(y_te)), 2)

            rec_obj = {
                "id": f"{domain}_{det}",
                "domain": domain,
                "detector": det,
                "pr_auc": pr_auc,
                "pr_auc_ci95": [pr_lo, pr_hi],
                "f1": f1,
                "f1_ci95": [f1_lo, f1_hi],
                "precision": prec,
                "recall": rec,
                "leakage_prevented_usd": tp_saved,
                "leakage_missed_usd": fn_missed,
                "review_cost_usd": total_rev_cost,
                "net_economic_savings_usd": net_savings,
                "throughput_rec_s": round(len(y_te) / wall_s, 1),
                "est_cpu_joules_per_1m": joules_1m,
            }
            records.append(rec_obj)

            if det == "AxiorethPublicHybrid":
                flagged = np.where(preds == 1)[0][:15]
                for idx in flagged:
                    sample_findings.append({
                        "id": f"{domain}-finding-{int(idx)}",
                        "domain": domain,
                        "detector": det,
                        "score": round(float(scores[idx]), 4),
                        "exposure_usd": round(float(exp_te[idx]), 2),
                        "requires_human_review": True,
                    })

    metadata = {
        "benchmark": "AXIORETH Adversarial Economic Agent & Tamper-Evident Audit Benchmark v1.0.0",
        "python": platform.python_version(),
        "bootstrap_resamples": n_boot,
        "review_cost_assumptions_usd": REVIEW_COST_PER_FLAG_USD,
        "energy_model": f"CPU process_time() * {CPU_CORE_TDP_WATTS}W single-core TDP proxy (CPU-only, $0 GPU)",
    }
    receipt_pack = build_audit_receipt_pack(sample_findings, metadata)
    summary = {
        "metadata": metadata,
        "records": records,
        "audit_receipt_merkle_root": receipt_pack["merkle_root"],
        "audit_receipt_pack_sha256": receipt_pack["pack_sha256"],
    }

    (output_dir / "benchmark_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (output_dir / "audit_receipt_pack.json").write_text(json.dumps(receipt_pack, indent=2), encoding="utf-8")
    (output_dir / "sample_findings.json").write_text(json.dumps(sample_findings, indent=2), encoding="utf-8")
    (output_dir / "benchmark_summary.csv").write_text(export_summary_csv(records), encoding="utf-8")
    return summary


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    out = run_all(root / "results", n_boot=1000)
    print(f"Completed {len(out['records'])} economic evaluations | Merkle root: {out['audit_receipt_merkle_root'][:16]}...")
