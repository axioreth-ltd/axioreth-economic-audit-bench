# AXIORETH Economic Audit & Split-Conformal Risk Triage Benchmark (v2.2.0)

Deterministic single-core CPU financial audit and split-conformal 3-tier triage benchmark combining:
1. **Real Public Third-Party UCI Financial Audit Data (Hooda et al., 2018; 776 real government firm audits, 8 leak-free raw accounting discrepancy features, 5 repeated stratified splits, chance PR-AUC = 0.6689):** Evaluated in `axioreth-universal-anomaly-bench` v1.2.0 — `AxiorethUniversalEngine` achieves ROC-AUC **0.9933 ± 0.0028**, PR-AUC **0.9948 ± 0.0029**, Unsup. Cal-F1 **0.9843** (vs `RegMahalanobis` 0.9502, `OneClassSVM` 0.9369, `IsolationForest` 0.8830), Normal Coverage **0.960**, at **0.22 µs/firm** batched single-core CPU latency (4.55M firms/s).
2. **Real Public UCI Statlog German Credit (1,000 records, protected attributes excluded, 5 splits, chance PR-AUC = 0.6000):** Reported as a comparative credit-scoring limitation where `RegMahalanobis` (PR 0.7343 ± 0.0197) and `LOF` (ROC 0.6515 ± 0.0141) outperform `AxiorethUniversalEngine` (PR 0.7071 ± 0.0176).
3. **Simulated Financial Audit Scenarios** across Freight Audit, Invoices & AP, and Insurance Claims (explicitly labeled **(Simulated)**; USD figures represent synthetic scenario outputs under fixed review-cost assumptions, not realized customer savings).

Licensed under MIT (AXIORETH LTD, UK Company No. 17652441).
