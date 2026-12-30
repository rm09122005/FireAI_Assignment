from project_a.rules_engine import TaxInput, compute_slab_tax, round_to_ten

COMPILED_POLICY_24_25 = {
    "std_ded_new": 75000.0,
    "slabs_new": [(300000, 0.0), (700000, 0.05), (1000000, 0.10), (1200000, 0.15), (1500000, 0.20), (float('inf'), 0.30)],
    "rebate_87a_limit": 700000.0,
    "rebate_87a_max": 25000.0,
    "cess_rate": 0.04
}

def run_compiled_new_regime_24_25(data: TaxInput) -> int:
    basic = data.basic_salary if data.basic_salary > 0 else data.gross_salary * 0.40
    net = round_to_ten(max(0.0, data.gross_salary - COMPILED_POLICY_24_25["std_ded_new"] - min(data.employer_nps_80ccd_2, 0.14 * basic)))
    tax, _ = compute_slab_tax(net, COMPILED_POLICY_24_25["slabs_new"])
    if net <= COMPILED_POLICY_24_25["rebate_87a_limit"]:
        rebate = min(tax, COMPILED_POLICY_24_25["rebate_87a_max"])
    else:
        rebate = max(0.0, tax - (net - COMPILED_POLICY_24_25["rebate_87a_limit"]))
    return int(round((tax - rebate) * (1 + COMPILED_POLICY_24_25["cess_rate"])))
