# AXIORETH Economic Audit & Split-Conformal Risk Triage Benchmark (v2.3.1)

Deterministic single-core CPU split-conformal 3-tier audit triage framework combining:
1. **Documented Public Credit Baseline (`results/public_german_credit_v2_3_1.json`; UCI Statlog German Credit, 1,000 records, protected attributes excluded; natural bad-credit rate 30.0%, held-out test-split prevalence 60.0%):** Evaluated locally and synced with `axioreth-universal-anomaly-bench` v1.3.1. `AxiorethUniversalEngine` achieves 0.957 normal coverage at 0.40 µs/record (PR 0.7071 vs `RegMahalanobis` 0.7343 and `LocalOutlierFactor` 0.7271).
2. **Simulated Financial Audit Scenarios (`results/benchmark_results.json`):** Explicitly labelled **(Simulated)** Freight Audit, Accounts Payable Invoices, and Insurance Claims triage cost models verifying queue-routing logic and SHA-256 Merkle audit receipts. USD figures are synthetic scenario outputs under fixed cost assumptions, not realized customer savings.
3. **Integrity Policy:** Both UCI Audit Data (formula-derived target) and Kaggle `insurance_claims.csv` (unverified provenance) were removed. Real-world carrier and bank validation is the explicit objective of AXIORETH's 2027 pilot grants.

Licensed under MIT — AXIORETH LTD (UK Company No. 17652441).
