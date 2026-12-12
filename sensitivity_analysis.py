"""One-at-a-time sensitivity analysis using prices in fuel_cost.py."""

import fuel_cost


URANIUM_PRICES = [100, 150, 200, 250, 300]  # $/kgU; baseline is 200
LEU_PLUS_SWU_PRICES = [150, 180, 210, 240, 270]  # $/SWU; baseline is 210

SCENARIOS = [
    ("BWR", 0.038, 12),
    ("BWR", 0.05, 18),
    ("BWR", 0.05, 24),
    ("BWR", 0.10, 18),
    ("BWR", 0.10, 24),
    ("PWR", 0.038, 12),
    ("PWR", 0.05, 18),
    ("PWR", 0.05, 24),
    ("PWR", 0.10, 18),
    ("PWR", 0.10, 24),
]


def run_at_price(reactor, enrichment, months, parameter, price):
    original_price = getattr(fuel_cost, parameter)
    setattr(fuel_cost, parameter, price)
    try:
        return fuel_cost.fuel_cycle_cost(enrichment, months, reactor)
    finally:
        setattr(fuel_cost, parameter, original_price)


def print_table(title, value_header, value_unit, values, results_by_scenario):
    headers = ["Reactor", "Enrichment %", "Cycle (mo)", "Feasible"]
    headers.extend(f"{value:g}" for value in values)
    rows = []

    for (reactor, enrichment, months), results in zip(
        SCENARIOS, results_by_scenario
    ):
        baseline = fuel_cost.fuel_cycle_cost(enrichment, months, reactor)
        row = [
            reactor,
            f"{enrichment * 100:.1f}",
            months,
            "Yes" if baseline["reactivity_feasible"] else "No",
        ]
        row.extend(f'{result["lfcc_mwh"]:.2f}' for result in results)
        rows.append(row)

    col_widths = [
        max(len(str(header)), max(len(str(row[i])) for row in rows))
        for i, header in enumerate(headers)
    ]
    row_format = " | ".join(f"{{:<{width}}}" for width in col_widths)
    separator = "-+-".join("-" * width for width in col_widths)

    print(
        f"\n{title} sensitivity (LFCC, $/MWh; "
        f"{value_header} in {value_unit})"
    )
    print(row_format.format(*headers))
    print(separator)
    for row in rows:
        print(row_format.format(*row))


def run_sensitivity_analysis():
    print("One-at-a-time sensitivity analysis")
    sensitivity_cases = [
        ("Uranium price", "p_U", URANIUM_PRICES, "$/kgU"),
        ("LEU+ enrichment price", "p_SWU_leu_plus", LEU_PLUS_SWU_PRICES, "$/SWU"),
    ]

    for title, parameter, prices, unit in sensitivity_cases:
        results_by_scenario = []
        for reactor, enrichment, months in SCENARIOS:
            results_by_scenario.append(
                [
                    run_at_price(
                        reactor, enrichment, months, parameter, price
                    )
                    for price in prices
                ]
            )
        print_table(
            title,
            title.lower(),
            unit,
            prices,
            results_by_scenario,
        )


if __name__ == "__main__":
    run_sensitivity_analysis()
