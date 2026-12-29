# AXIORETH Economic Audit & Split-Conformal Risk Triage Benchmark (v2.3.0)

Deterministic single-core CPU financial-claims anomaly scoring and split-conformal 3-tier triage benchmark combining locally stored public datasets and explicitly labelled simulated operational scenarios:

1. **Public Auto Insurance Claims Fraud (`data/auto_insurance_claims_fraud.csv`; 1,000 claims, 247 independently labelled frauds, 38 non-protected features, 5 repeated splits, chance PR-AUC = 0.5489):**
   - Stored and reproduced locally in `results/public_claims_and_credit_benchmark_v2_3_0.json` (synced with `axioreth-universal-anomaly-bench` v1.3.0, Merkle `ce50103e73bc30d3`).
   - `SingleFeatureMaxZ` leakage canary: PR **0.5896 ± 0.0059**, ROC **0.5436 ± 0.0167** (confirming no formula-derived target leakage).
   - `AxiorethUniversalEngine`: PR **0.6152 ± 0.0174**, ROC **0.5795 ± 0.0162**, Normal Coverage **0.942** (target 0.95), batched latency **0.82 µs/claim**. Plainly reported limitation: linear/tree baselines `PCA-Reconstruction` (PR 0.6914), `RegMahalanobis` (PR 0.6467), and `IsolationForest` (PR 0.6426) outperform generic unsupervised scoring on this one-hot categorical claims set, motivating domain-calibrated feature engineering and human-in-the-loop conformal triage.
2. **Real Public UCI Statlog German Credit (1,000 records, protected attributes excluded, 5 splits, chance PR-AUC = 0.6000):**
   - `RegMahalanobis` (PR 0.7343 ± 0.0197) and `LocalOutlierFactor` (PR 0.7271 ± 0.0175) outperform `AxiorethUniversalEngine` (PR 0.7071 ± 0.0176, Normal Coverage 0.957, 0.40 µs/rec).
3. **Methodological Audit Note (v2.3.0):** UCI Audit Data (`audit_risk.csv`) was removed from v2.3.0 after verifying `Risk == (Audit_Risk > 1.0)` holds for 100.0% (776/776) of rows.
4. **Simulated Financial Audit Scenarios (`results/benchmark_results.json`):** Freight Audit, Invoices & AP, and Insurance Claims synthetic triage scenarios — explicitly labelled **(Simulated)**; USD figures represent synthetic scenario outputs under fixed review-cost assumptions, not realized customer savings.

Licensed under MIT — AXIORETH LTD (UK Company No. 17652441).
