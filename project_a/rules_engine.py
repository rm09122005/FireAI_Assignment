from dataclasses import dataclass

@dataclass
class TaxInput:
    gross_salary: float
    basic_salary: float = 0.0
    hra_received: float = 0.0
    rent_paid: float = 0.0
    is_metro: bool = False
    sec_80c: float = 0.0
    sec_80ccd_1b: float = 0.0
    employer_nps_80ccd_2: float = 0.0
    is_govt_emp: bool = False
    sec_80d_self: float = 0.0
    sec_80d_parents: float = 0.0
    parents_senior: bool = False
    home_loan_interest: float = 0.0
    age: int = 30

def round_to_ten(val: float) -> int:
    return int(round(val / 10.0) * 10)

def compute_slab_tax(income: float, slabs: list) -> tuple[float, list]:
    tax, trace, prev = 0.0, [], 0
    for limit, rate in slabs:
        if income > prev:
            t = (min(income, limit) - prev) * rate
            tax += t
            if t > 0:
                trace.append(f"Slab {prev}-{limit} @ {int(rate*100)}%: Rs.{t:,.2f}")
            prev = limit
        else:
            break
    return tax, trace

def apply_surcharge_with_marginal_relief(tax: float, income: float, is_new: bool, slabs: list) -> tuple[float, str]:
    thresholds = [(5000000, 0.10), (10000000, 0.15), (20000000, 0.25), (50000000, 0.25 if is_new else 0.37)]
    rate, active_t = 0.0, 0
    for t, r in thresholds:
        if income > t:
            rate, active_t = r, t
    if rate == 0.0:
        return 0.0, "Surcharge: Rs.0 (Income <= 50L)"
    surcharge = tax * rate
    base_tax_at_t, _ = compute_slab_tax(active_t, slabs)
    prev_rate = 0.0 if active_t == 5000000 else (0.10 if active_t == 10000000 else (0.15 if active_t == 20000000 else 0.25))
    max_total_tax = base_tax_at_t * (1 + prev_rate) + (income - active_t)
    if (tax + surcharge) > max_total_tax:
        surcharge = max(0.0, max_total_tax - tax)
        return surcharge, f"Surcharge @ {int(rate*100)}% with Marginal Relief: Rs.{surcharge:,.2f}"
    return surcharge, f"Surcharge @ {int(rate*100)}%: Rs.{surcharge:,.2f}"

def calculate_tax(data: TaxInput, fy: str = "2024-25") -> dict:
    basic = data.basic_salary if data.basic_salary > 0 else data.gross_salary * 0.40
    std_old = min(data.gross_salary, 50000.0)
    hra = min(data.hra_received, max(0.0, data.rent_paid - 0.1 * basic), (0.5 if data.is_metro else 0.4) * basic) if (data.rent_paid > 0 and data.hra_received > 0) else 0.0
    nps_old_cap = (0.14 if data.is_govt_emp else 0.10) * basic
    ded_nps_old = min(data.employer_nps_80ccd_2, nps_old_cap)
    ded_old = (std_old + hra + min(data.sec_80c, 150000.0) + min(data.sec_80ccd_1b, 50000.0) + ded_nps_old +
               min(data.sec_80d_self, 50000.0 if data.age >= 60 else 25000.0) +
               min(data.sec_80d_parents, 50000.0 if data.parents_senior else 25000.0) +
               min(data.home_loan_interest, 200000.0))
    net_old = round_to_ten(max(0.0, data.gross_salary - ded_old))
    slabs_old = [(500000, 0.0), (1000000, 0.20), (float('inf'), 0.30)] if data.age >= 80 else (
        [(300000, 0.0), (500000, 0.05), (1000000, 0.20), (float('inf'), 0.30)] if data.age >= 60 else
        [(250000, 0.0), (500000, 0.05), (1000000, 0.20), (float('inf'), 0.30)]
    )
    tax_old, trace_old = compute_slab_tax(net_old, slabs_old)
    rebate_old = min(tax_old, 12500.0) if net_old <= 500000 else 0.0
    sur_old, sur_msg_old = apply_surcharge_with_marginal_relief(tax_old - rebate_old, net_old, False, slabs_old)
    cess_old = (tax_old - rebate_old + sur_old) * 0.04
    final_old = int(round(tax_old - rebate_old + sur_old + cess_old))

    std_new = min(data.gross_salary, 75000.0)
    ded_nps_new = min(data.employer_nps_80ccd_2, 0.14 * basic)
    net_new = round_to_ten(max(0.0, data.gross_salary - std_new - ded_nps_new))
    if fy == "2024-25":
        slabs_new = [(300000, 0.0), (700000, 0.05), (1000000, 0.10), (1200000, 0.15), (1500000, 0.20), (float('inf'), 0.30)]
        tax_new, trace_new = compute_slab_tax(net_new, slabs_new)
        rebate_new = min(tax_new, 25000.0) if net_new <= 700000 else max(0.0, tax_new - (net_new - 700000))
    else:
        slabs_new = [(400000, 0.0), (800000, 0.05), (1200000, 0.10), (1600000, 0.15), (2000000, 0.20), (2400000, 0.25), (float('inf'), 0.30)]
        tax_new, trace_new = compute_slab_tax(net_new, slabs_new)
        rebate_new = min(tax_new, 60000.0) if net_new <= 1200000 else max(0.0, tax_new - (net_new - 1200000))
    sur_new, sur_msg_new = apply_surcharge_with_marginal_relief(tax_new - rebate_new, net_new, True, slabs_new)
    cess_new = (tax_new - rebate_new + sur_new) * 0.04
    final_new = int(round(tax_new - rebate_new + sur_new + cess_new))

    return {
        "fy": fy,
        "old_tax": final_old,
        "new_tax": final_new,
        "recommended": "New Regime" if final_new <= final_old else "Old Regime",
        "savings": abs(final_old - final_new),
        "audit_old": trace_old + [f"Sec 87A Rebate: -Rs.{rebate_old:,.2f}", sur_msg_old, f"4% Cess: Rs.{cess_old:,.2f}"],
        "audit_new": trace_new + [f"Sec 87A Rebate: -Rs.{rebate_new:,.2f}", sur_msg_new, f"4% Cess: Rs.{cess_new:,.2f}"]
    }
