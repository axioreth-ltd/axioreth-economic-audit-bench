"""Adversarial economic-agent stress scenarios across Freight, Invoices/AP, and Insurance Claims."""
from __future__ import annotations
import numpy as np


def generate_domain_scenario(domain: str, n: int = 3000, anomaly_rate: float = 0.08, seed: int = 42):
    """
    Generate deterministic adversarial financial records with ground-truth anomaly labels
    and exact economic exposure (USD/GBP at risk per record).
    Returns: X (features), rule_flags (deterministic rule score 0..1), y (binary label), exposure_usd (float array).
    """
    rng = np.random.default_rng(seed + {"freight": 1, "invoices_ap": 2, "insurance_claims": 3}[domain])
    y = np.zeros(n, dtype=np.int32)
    n_anom = int(n * anomaly_rate)
    anom_idx = rng.choice(n, size=n_anom, replace=False)
    y[anom_idx] = 1

    if domain == "freight":
        # Features: billed_rate, contract_rate, weight_kg, dim_weight_kg, fuel_surcharge_pct, dup_waybill_sim, transit_delay_h, accessorial_cnt
        contract = rng.lognormal(mean=4.8, sigma=0.55, size=n)
        billed = contract * rng.normal(1.0, 0.015, size=n)
        weight = rng.lognormal(mean=3.5, sigma=0.7, size=n)
        dim_w = weight * rng.uniform(0.95, 1.12, size=n)
        fuel = rng.normal(14.5, 0.8, size=n)
        dup_sim = rng.beta(1.0, 25.0, size=n)
        delay = rng.exponential(1.2, size=n)
        acc = rng.poisson(0.4, size=n).astype(float)
        exposure = np.zeros(n)

        for k, idx in enumerate(anom_idx):
            atype = k % 4
            if atype == 0:  # subtle rate-card overcharge (adversarial: just above 6-18%)
                over = rng.uniform(1.07, 1.24)
                billed[idx] = contract[idx] * over
                exposure[idx] = billed[idx] - contract[idx]
            elif atype == 1:  # duplicate waybill disguised with slight weight delta
                dup_sim[idx] = rng.uniform(0.86, 0.99)
                exposure[idx] = billed[idx]
            elif atype == 2:  # fuel-surcharge & dim-weight spoofing
                fuel[idx] += rng.uniform(4.5, 11.0)
                dim_w[idx] = weight[idx] * rng.uniform(1.45, 2.1)
                exposure[idx] = billed[idx] * 0.22
            else:  # phantom accessorial stacking
                acc[idx] += rng.integers(3, 7)
                billed[idx] += acc[idx] * 45.0
                exposure[idx] = acc[idx] * 45.0

        rate_ratio = billed / np.maximum(contract, 1e-6)
        dim_ratio = dim_w / np.maximum(weight, 1e-6)
        X = np.column_stack([billed, contract, rate_ratio, weight, dim_ratio, fuel, dup_sim, delay, acc])
        # Simple naive rule baseline (misses subtle adversarial combinations)
        rule_flags = ((rate_ratio > 1.12) | (dup_sim > 0.92) | (fuel > 20.0)).astype(float)
        return X, rule_flags, y, exposure

    if domain == "invoices_ap":
        # Features: invoice_amt, po_amt, receipt_amt, vendor_age_days, split_proximity, near_dup_sim, round_amt_flag, approval_gap_h
        po = rng.lognormal(mean=7.2, sigma=0.8, size=n)
        receipt = po * rng.normal(1.0, 0.01, size=n)
        inv = po * rng.normal(1.0, 0.012, size=n)
        v_age = rng.gamma(4.0, 120.0, size=n)
        split_prox = rng.beta(1.2, 12.0, size=n)
        near_dup = rng.beta(1.0, 22.0, size=n)
        round_flag = (rng.random(n) < 0.08).astype(float)
        gap_h = rng.exponential(18.0, size=n)
        exposure = np.zeros(n)

        for k, idx in enumerate(anom_idx):
            atype = k % 4
            if atype == 0:  # adversarial split-threshold invoice (just below $10k approval limit)
                inv[idx] = rng.uniform(9650, 9995)
                po[idx] = inv[idx] * rng.uniform(0.82, 0.92)
                split_prox[idx] = rng.uniform(0.88, 0.99)
                v_age[idx] = rng.uniform(2, 28)
                exposure[idx] = inv[idx]
            elif atype == 1:  # vendor-impersonation near-duplicate payment
                near_dup[idx] = rng.uniform(0.82, 0.97)
                v_age[idx] = rng.uniform(1, 20)
                exposure[idx] = inv[idx]
            elif atype == 2:  # 3-way PO/receipt mismatch with partial delivery
                receipt[idx] = po[idx] * rng.uniform(0.55, 0.80)
                inv[idx] = po[idx] * rng.uniform(1.04, 1.15)
                exposure[idx] = inv[idx] - receipt[idx]
            else:  # shell-vendor round-dollar rush invoice
                inv[idx] = float(rng.choice([4500, 7500, 9500, 14500]))
                round_flag[idx] = 1.0
                gap_h[idx] = rng.uniform(0.1, 1.5)
                v_age[idx] = rng.uniform(1, 15)
                exposure[idx] = inv[idx]

        inv_po_ratio = inv / np.maximum(po, 1e-6)
        inv_rec_ratio = inv / np.maximum(receipt, 1e-6)
        X = np.column_stack([inv, po, inv_po_ratio, inv_rec_ratio, v_age, split_prox, near_dup, round_flag, gap_h])
        rule_flags = ((inv_po_ratio > 1.10) | (near_dup > 0.92) | (inv_rec_ratio > 1.20)).astype(float)
        return X, rule_flags, y, exposure

    if domain == "insurance_claims":
        # Features: claim_amt, policy_limit, days_since_inception, prior_claims_12m, provider_network_z, dup_claim_sim, exclusion_score, loss_ratio
        limit = rng.lognormal(mean=9.8, sigma=0.6, size=n)
        claim = limit * rng.beta(1.5, 14.0, size=n)
        days_inc = rng.uniform(45, 1100, size=n)
        prior = rng.poisson(0.35, size=n).astype(float)
        prov_z = rng.normal(0.0, 0.85, size=n)
        dup_c = rng.beta(1.0, 24.0, size=n)
        excl = rng.beta(1.0, 18.0, size=n)
        exposure = np.zeros(n)

        for k, idx in enumerate(anom_idx):
            atype = k % 4
            if atype == 0:  # early-inception inflated claim
                days_inc[idx] = rng.uniform(1, 18)
                claim[idx] = limit[idx] * rng.uniform(0.55, 0.92)
                exposure[idx] = claim[idx]
            elif atype == 1:  # duplicate / split claim across policies
                dup_c[idx] = rng.uniform(0.84, 0.99)
                prior[idx] += rng.integers(2, 5)
                exposure[idx] = claim[idx]
            elif atype == 2:  # policy-exclusion violation + high provider outlier
                excl[idx] = rng.uniform(0.72, 0.98)
                prov_z[idx] = rng.uniform(2.6, 5.2)
                exposure[idx] = claim[idx]
            else:  # staged collision ring (elevated provider z + prior claims + loss ratio)
                prov_z[idx] = rng.uniform(2.2, 4.5)
                prior[idx] += rng.integers(3, 6)
                claim[idx] = limit[idx] * rng.uniform(0.45, 0.85)
                exposure[idx] = claim[idx]

        loss_ratio = claim / np.maximum(limit, 1e-6)
        X = np.column_stack([claim, limit, loss_ratio, days_inc, prior, prov_z, dup_c, excl])
        rule_flags = ((dup_c > 0.92) | (excl > 0.85) | (days_inc < 7)).astype(float)
        return X, rule_flags, y, exposure

    raise ValueError(f"Unknown domain: {domain}")
