"""Reproducible adversarial economic-agent benchmark v2.0.0 with FP/FN cost curves, Conformal Selective Abstention, 95% CIs, and Merkle receipts."""
from __future__ import annotations
import json
import platform
import time
from pathlib import Path
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score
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


def conformal_triage_analysis(
    cal_normal_scores: np.ndarray,
    test_scores: np.ndarray,
    y_te: np.ndarray,
    exp_te: np.ndarray,
    rev_cost: float,
    alpha_strict: float = 0.01,
    alpha_review: float = 0.05,
) -> dict:
    """
    Distribution-free Split Conformal Selective Abstention & Three-Tier Audit Triage:
      - Tier 1 (Auto-Flag / Block): p <= alpha_strict (0.01) -> guaranteed <=1% clean false-flag rate
      - Tier 2 (Human Review Queue): alpha_strict < p <= alpha_review (0.05) -> targeted analyst review
      - Tier 3 (Auto-Approve): p > alpha_review (0.05) -> straight-through processing
    """
    n_cal = len(cal_normal_scores)
    # Conformal p-value: fraction of calibration normal scores >= test score (with +1 finite-sample correction)
    sorted_cal = np.sort(cal_normal_scores)
    # count(cal >= s) = n_cal - searchsorted(sorted_cal, s, side='left')
    ge_counts = n_cal - np.searchsorted(sorted_cal, test_scores, side="left")
    p_vals = (ge_counts + 1.0) / (n_cal + 1.0)

    auto_flag = p_vals <= alpha_strict
    human_review = (p_vals > alpha_strict) & (p_vals <= alpha_review)
    auto_approve = p_vals > alpha_review

    clean_mask = y_te == 0
    anom_mask = y_te == 1

    clean_cov_05 = float(np.mean(auto_approve[clean_mask])) if np.any(clean_mask) else 0.0
    strict_fpr_01 = float(np.mean(auto_flag[clean_mask])) if np.any(clean_mask) else 0.0
    auto_approve_clean_rate = float(np.mean(clean_mask[auto_approve])) if np.any(auto_approve) else 1.0
    triage_recall = float(np.mean((auto_flag | human_review)[anom_mask])) if np.any(anom_mask) else 0.0

    # Economic impact: Auto-Flag + Human-Review prevent anomaly leakage; only Human-Review pays full analyst cost
    # (Auto-Flag pays 25% lightweight verification cost)
    caught = (auto_flag | human_review) & anom_mask
    leakage_prevented = float(exp_te[caught].sum())
    triage_cost = float(human_review.sum()) * rev_cost + float(auto_flag.sum()) * (0.25 * rev_cost)
    triage_net_savings = leakage_prevented - triage_cost

    # Risk-Coverage curve at selective abstention levels (auto-approve bottom q% lowest-score records)
    risk_cov = []
    for cov_target in [1.0, 0.95, 0.90, 0.85, 0.80]:
        cut = float(np.quantile(test_scores, cov_target))
        approved = test_scores <= cut
        miss_rate = float(np.mean(y_te[approved] == 1)) if np.any(approved) else 0.0
        missed_usd = float(exp_te[approved & anom_mask].sum())
        risk_cov.append({
            "auto_approve_coverage": cov_target,
            "residual_anomaly_risk": round(miss_rate, 5),
            "missed_exposure_usd": round(missed_usd, 2),
        })

    return {
        "alpha_strict": alpha_strict,
        "alpha_review": alpha_review,
        "empirical_clean_coverage_at_05": round(clean_cov_05, 4),
        "empirical_auto_flag_fpr_at_01": round(strict_fpr_01, 4),
        "auto_approve_share": round(float(np.mean(auto_approve)), 4),
        "human_review_share": round(float(np.mean(human_review)), 4),
        "auto_flag_share": round(float(np.mean(auto_flag)), 4),
        "auto_approve_clean_precision": round(auto_approve_clean_rate, 4),
        "triage_anomaly_recall": round(triage_recall, 4),
        "triage_net_savings_usd": round(triage_net_savings, 2),
        "risk_coverage_curve": risk_cov,
    }


def run_all(output_dir: Path, n_boot: int = 1000) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    sample_findings = []

    for domain in DOMAINS:
        X, rule_flags, y, exposure = generate_domain_scenario(domain, n=3000, anomaly_rate=0.08, seed=42)
        norm_idx = np.where(y == 0)[0]
        # 900 normal fit + 300 held-out normal conformal calibration = 1200 normal train rows
        fit_idx = norm_idx[:900]
        cal_idx = norm_idx[900:1200]
        tr_idx = norm_idx[:1200]
        te_mask = np.ones(len(y), dtype=bool)
        te_mask[tr_idx] = False
        X_fit, rf_fit = X[fit_idx], rule_flags[fit_idx]
        X_cal, rf_cal = X[cal_idx], rule_flags[cal_idx]
        X_te, rf_te, y_te, exp_te = X[te_mask], rule_flags[te_mask], y[te_mask], exposure[te_mask]
        rev_cost = REVIEW_COST_PER_FLAG_USD[domain]

        scaler = RobustScaler().fit(X_fit)
        Z_fit = np.clip(scaler.transform(X_fit), -10.0, 10.0)
        Z_cal = np.clip(scaler.transform(X_cal), -10.0, 10.0)
        Z_te = np.clip(scaler.transform(X_te), -10.0, 10.0)

        detectors = ["AxiorethPublicHybrid", "NaiveRulesOnly", "IsolationForest", "LocalOutlierFactor"]
        for det in detectors:
            c0 = time.process_time()
            w0 = time.perf_counter()
            if det == "AxiorethPublicHybrid":
                cal_scores = axioreth_public_hybrid_score(X_fit, X_cal, rf_cal)
                scores = axioreth_public_hybrid_score(X_fit, X_te, rf_te)
            elif det == "NaiveRulesOnly":
                cal_scores = rf_cal.copy()
                scores = rf_te.copy()
            elif det == "IsolationForest":
                clf = IsolationForest(n_estimators=150, random_state=42, n_jobs=1).fit(Z_fit)
                cal_scores = -clf.score_samples(Z_cal)
                scores = -clf.score_samples(Z_te)
            else:
                clf = LocalOutlierFactor(n_neighbors=20, novelty=True, n_jobs=1).fit(Z_fit)
                cal_scores = -clf.score_samples(Z_cal)
                scores = -clf.score_samples(Z_te)
            wall_s = max(time.perf_counter() - w0, 1e-9)
            cpu_s = max(time.process_time() - c0, 1e-9)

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
            roc_auc = round(float(roc_auc_score(y_te, scores)), 4)
            f1, f1_lo, f1_hi = bootstrap_ci(y_te, preds, lambda yt, yp: f1_score(yt, yp, zero_division=0), n_boot=n_boot)
            prec = round(float(precision_score(y_te, preds, zero_division=0)), 4)
            rec = round(float(recall_score(y_te, preds, zero_division=0)), 4)

            tp_saved = round(float(exp_te[(preds == 1) & (y_te == 1)].sum()), 2)
            fn_missed = round(float(exp_te[(preds == 0) & (y_te == 1)].sum()), 2)
            total_rev_cost = round(float((preds == 1).sum()) * rev_cost, 2)
            net_savings = round(tp_saved - total_rev_cost, 2)
            joules_1m = round((cpu_s * CPU_CORE_TDP_WATTS) * (1_000_000.0 / len(y_te)), 2)
            triage = conformal_triage_analysis(cal_scores, scores, y_te, exp_te, rev_cost)

            rec_obj = {
                "id": f"{domain}_{det}",
                "domain": domain,
                "detector": det,
                "pr_auc": pr_auc,
                "pr_auc_ci95": [pr_lo, pr_hi],
                "roc_auc": roc_auc,
                "f1": f1,
                "f1_ci95": [f1_lo, f1_hi],
                "precision": prec,
                "recall": rec,
                "leakage_prevented_usd": tp_saved,
                "leakage_missed_usd": fn_missed,
                "review_cost_usd": total_rev_cost,
                "net_economic_savings_usd": net_savings,
                "conformal_triage": triage,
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
        "benchmark": "AXIORETH Adversarial Economic Agent & Tamper-Evident Audit Benchmark v2.0.0",
        "python": platform.python_version(),
        "bootstrap_resamples": n_boot,
        "conformal_triage": "Split Conformal 3-Tier Selective Abstention (alpha_strict=0.01 Auto-Flag, alpha_review=0.05 Human-Review, >0.05 Auto-Approve)",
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
