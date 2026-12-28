# AXIORETH Economic Audit & Conformal Risk Triage Benchmark (v2.1.0)

Deterministic CPU-only financial audit and split-conformal 3-tier triage benchmark combining:
1. **Real Public Third-Party UCI Statlog German Credit** (1,000 real bank credit records with independent ground-truth labels; evaluated in `axioreth-universal-anomaly-bench` v1.1.0: `AxiorethUniversalEngine` achieves #1 ROC-AUC **0.6277**, #1 Unsupervised Calibration-Split F1 **0.2486**, PR-AUC **0.6649 [0.6106, 0.7261]**, Normal Coverage **0.931**, at **0.63 µs/record**).
2. **Simulated Financial Audit Scenarios** across Freight Audit, Invoices & Accounts Payable, and Insurance Claims (explicitly labeled **(Simulated)** below).

## Split-Conformal 3-Tier Triage Results (**Simulated** Scenarios)
All volumes and USD net savings below are **Simulated** benchmark scenarios constructed by `scenarios.py` to evaluate conformal triage calibration and review-cost trade-offs under known synthetic cost models (not realized customer revenue or insurer savings).

| Domain **(Simulated)** | Tier 3 Auto-Approve Share **(Sim.)** | Auto-Approve Clean Precision **(Sim.)** | Tier 2 Human Review **(Sim.)** | Tier 1 Auto-Flag **(Sim.)** | Simulated Net Impact (USD) |
|---|---:|---:|---:|---:|---:|
| Freight Audit **(Simulated)** | 84.1% | 99.3% | 3.1% | 12.8% | $21,540 **(Simulated)** |
| Invoices & AP **(Simulated)** | 82.0% | 100.0% | 3.5% | 14.5% | $1,283,590 **(Simulated)** |
| Insurance Claims **(Simulated)** | 79.7% | 100.0% | 5.2% | 15.1% | $2,082,780 **(Simulated)** |

## Methodological Disclosures
- All USD figures above are **Simulated** scenario outputs under fixed review-cost assumptions ($12–$85/case), not realized enterprise savings.
- Real-world independent-label validation is provided on the **UCI Statlog German Credit** dataset (1,000 real records).
- Measured CPU latency (µs/record) and throughput are primary compute metrics; any energy values are estimates (`process_time × 15W` assumed TDP).

Licensed under MIT (AXIORETH LTD, UK Company No. 17652441).
