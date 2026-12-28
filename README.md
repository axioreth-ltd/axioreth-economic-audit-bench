# AXIORETH Adversarial Economic Agent & Tamper-Evident Audit Benchmark

**Author:** Bilal Razzaq — **AXIORETH LTD** (UK Co. No. 17652441, London) | [axioreth.com](https://axioreth.com)  
**License:** MIT | **Compute:** 100% CPU-Only ($0 GPU) | **Audit Proof:** Deterministic SHA-256 Merkle Audit Receipts

Reproducible adversarial evaluation benchmark for economically consequential financial-audit agents across three high-stakes domains:
1. **Freight Billing Anomalies** (subtle rate-card overcharges, disguised duplicate waybills, fuel/dim-weight spoofing, phantom accessorials)
2. **Supplier Invoices & AP Fraud** (split-threshold invoices below $10K approval limits, vendor-impersonation near-duplicates, 3-way PO/receipt mismatches, shell-vendor rush bills)
3. **Insurance Claims Stress Cases** (early-inception inflated claims, split duplicate claims, policy-exclusion violations, staged multi-claimant rings)

Includes cost-weighted FP/FN economic loss optimization, 95% bootstrap confidence intervals (1,000 resamples), one-click JSON/CSV evidence export, and standalone SHA-256 Merkle audit-receipt verification. Zero proprietary AXIORETH PFX core internals are disclosed.

## Verified Empirical Results (1,000 Bootstrap Resamples, 95% CIs)

| Domain | Detector | PR-AUC (95% CI) | F1 (95% CI) | Leakage Prevented | Review Cost | Net Economic Savings | Est. CPU Energy (J / 1M) |
|---|---|---|---|---|---|---|---|
| `freight` | **AxiorethPublicHybrid** | 0.9834 [0.9730, 0.9922] | 0.9591 [0.9395, 0.9766] | $23,429.66 | $4,050 | **$19,379.66** | 7.26 |
| `freight` | **NaiveRulesOnly** | 0.8194 [0.7736, 0.8639] | 0.8837 [0.8505, 0.9146] | $19,673.6 | $3,420 | **$16,253.6** | 0.09 |
| `freight` | **IsolationForest** | 0.6279 [0.5650, 0.6853] | 0.5842 [0.5328, 0.6272] | $21,679.45 | $6,156 | **$15,523.45** | 1237.40 |
| `freight` | **LocalOutlierFactor** | 0.9994 [0.9985, 0.9999] | 0.9677 [0.9496, 0.9832] | $23,499.26 | $4,050 | **$19,449.26** | 256.59 |
| `invoices_ap` | **AxiorethPublicHybrid** | 0.9968 [0.9937, 0.9991] | 0.9756 [0.9596, 0.9883] | $1,284,353.61 | $8,820 | **$1,275,533.61** | 5.47 |
| `invoices_ap` | **NaiveRulesOnly** | 0.8736 [0.8335, 0.9087] | 0.9213 [0.8942, 0.9445] | $1,210,485.17 | $7,175 | **$1,203,310.17** | 0.08 |
| `invoices_ap` | **IsolationForest** | 0.8616 [0.8274, 0.8933] | 0.6935 [0.6520, 0.7297] | $1,281,427.89 | $15,120 | **$1,266,307.89** | 1074.79 |
| `invoices_ap` | **LocalOutlierFactor** | 1.0000 [1.0000, 1.0000] | 0.9938 [0.9856, 1.0000] | $1,284,353.61 | $8,505 | **$1,275,848.61** | 233.88 |
| `insurance_claims` | **AxiorethPublicHybrid** | 0.9853 [0.9735, 0.9942] | 0.9412 [0.9174, 0.9605] | $2,098,454.71 | $25,650 | **$2,072,804.71** | 4.82 |
| `insurance_claims` | **NaiveRulesOnly** | 0.4222 [0.3686, 0.4771] | 0.5000 [0.4266, 0.5662] | $535,283.3 | $7,600 | **$527,683.3** | 0.10 |
| `insurance_claims` | **IsolationForest** | 0.9405 [0.9133, 0.9628] | 0.8939 [0.8664, 0.9196] | $2,098,454.71 | $28,215 | **$2,070,239.71** | 1299.77 |
| `insurance_claims` | **LocalOutlierFactor** | 0.9989 [0.9971, 1.0000] | 0.9938 [0.9845, 1.0000] | $2,098,454.71 | $23,085 | **$2,075,369.71** | 226.78 |

## Cryptographic Audit Receipt Pack
- **Audit Receipt Merkle Root (SHA-256):** `c4d3a439f418647be0fb251039a5ba1cd657180e404b2a381684bbdcf4b8d6ec`
- **Audit Receipt Pack SHA-256:** `8f6ccf9c16ab42ac5bb9d5e3993dfdfe1b5ab93775bbd44d67cba2d32d3c585b`
- **CSV Export:** `results/benchmark_summary.csv` | **Receipt Pack:** `results/audit_receipt_pack.json`

## Quickstart
```bash
pip install -r requirements.txt
PYTHONPATH=src pytest -v
PYTHONPATH=src python -m axioreth_econ_bench.runner
```
