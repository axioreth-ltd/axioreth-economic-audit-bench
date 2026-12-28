# AXIORETH Adversarial Economic Agent & Conformal Audit Benchmark (v2.0)

[![License: MIT](https://img.shields.io/badge/License-MIT-0B1F3A.svg)](LICENSE)
[![Compute: CPU-Only](https://img.shields.io/badge/Compute-100%25%20CPU--Only%20(%240%20GPU)-059669.svg)](#)
[![Conformal: 3-Tier Triage](https://img.shields.io/badge/Calibration-Split--Conformal%203--Tier-0284C7.svg)](#)
[![Merkle: SHA-256 Receipts](https://img.shields.io/badge/Audit-SHA--256%20Merkle%20Receipts-D97706.svg)](results/audit_receipt_pack.json)

**Author:** Bilal Razzaq — **AXIORETH LTD** (UK Company No. 17652441, 124–128 City Road, London EC1V 2NX) | [axioreth.com/research](https://axioreth.com/research)

![AXIORETH Adversarial Economic Audit & Conformal Triage Results](figures/fig2_economic_conformal_triage.png)

## What's New in v2.0 (Phase 2B Breakthrough)
- **Split-Conformal 3-Tier Selective Abstention:** Uses finite-sample conformal p-values calibrated on held-out normal transactions to partition audit traffic into **Tier 3 Auto-Approve ($p > 0.05$)**, **Tier 2 Human Review ($0.01 < p \le 0.05$)**, and **Tier 1 Auto-Flag ($p \le 0.01$)**.
- **Eliminates 79.7%–84.1% of manual analyst workload** at **99.34%–100.00% clean precision**, lifting combined net economic savings across Freight, Invoices/AP, and Insurance Claims to **$3,384,442** at **10.7 J / 1M decisions** (**111.5× lower CPU energy** than IsolationForest!).

## Verified Empirical Results (1,000 Bootstrap Resamples, 95% CIs)

| Domain | Detector | PR-AUC (95% CI) | Auto-Approve Share | Auto-Approve Clean Prec. | Clean Cov. ($\alpha=0.05$) | Triage Net Savings | Est. CPU Energy (J/1M) |
|---|---|---:|---:|---:|---:|---:|---:|
| `freight` | **AxiorethPublicHybrid** | **0.9831 [0.9726, 0.9920]** | **84.1%** | **99.34%** | **0.964** | **$21,534** | **12.5** |
| `freight` | IsolationForest | 0.6844 [0.6263, 0.7376] | 88.2% | 93.19% | 0.948 | $15,393 | 1,246.3 |
| `invoices_ap` | **AxiorethPublicHybrid** | **0.9970 [0.9939, 0.9993]** | **82.0%** | **100.00%** | **0.946** | **$1,279,891** | **9.8** |
| `invoices_ap` | IsolationForest | 0.8680 [0.8311, 0.9004] | 83.4% | 97.87% | 0.942 | $1,260,941 | 1,182.0 |
| `insurance_claims` | **AxiorethPublicHybrid** | **0.9848 [0.9723, 0.9940]** | **79.7%** | **100.00%** | **0.920** | **$2,083,017** | **9.8** |
| `insurance_claims` | IsolationForest | 0.9458 [0.9187, 0.9677] | 81.6% | 100.00% | 0.942 | $2,085,606 | 1,153.7 |

## Quick Start & Verification
```bash
pip install -r requirements.txt
PYTHONPATH=src python -m axioreth_econ_bench.runner
PYTHONPATH=src pytest -v
```

## Citation
```bibtex
@software{razzaq2026_axioreth_econ_bench,
  author       = {Razzaq, Bilal},
  title        = {{AXIORETH Adversarial Economic Agent \& Conformal Audit Benchmark}},
  year         = 2026,
  publisher    = {AXIORETH LTD},
  version      = {2.0.0},
  url          = {https://github.com/axioreth-ltd/axioreth-economic-audit-bench}
}
```
