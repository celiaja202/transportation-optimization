import os
import pandas as pd
from pulp import LpProblem, LpMinimize, LpVariable, lpSum, value

# ----------------------------
# DATA
# ----------------------------

warehouses = ["W1", "W2", "W3"]
stores = ["S1", "S2", "S3", "S4"]

# Supply (units available at each warehouse)
supply = {
    "W1": 120,
    "W2": 150,
    "W3": 130
}

# Demand (units required at each store)
demand = {
    "S1": 80,
    "S2": 90,
    "S3": 110,
    "S4": 120
}

# Transportation cost per unit (warehouse -> store)
cost = {
    ("W1","S1"): 4, ("W1","S2"): 6, ("W1","S3"): 9, ("W1","S4"): 7,
    ("W2","S1"): 5, ("W2","S2"): 4, ("W2","S3"): 7, ("W2","S4"): 6,
    ("W3","S1"): 6, ("W3","S2"): 7, ("W3","S3"): 4, ("W3","S4"): 5,
}

# Ensure results directory exists
os.makedirs("results", exist_ok=True)

# ----------------------------
# BASELINE (Naive Allocation)
# ----------------------------

def baseline_allocation():
    """Naive allocation: fill store demand in order using warehouses in order."""
    supply_left = supply.copy()
    demand_left = demand.copy()
    allocation = {(w, s): 0 for w in warehouses for s in stores}

    for s in stores:
        remaining = demand_left[s]
        for w in warehouses:
            if remaining <= 0:
                break
            shipped = min(supply_left[w], remaining)
            allocation[(w, s)] = shipped
            supply_left[w] -= shipped
            remaining -= shipped
        demand_left[s] = remaining

    # (Balanced case should always be feasible; raise if not.)
    if any(demand_left[s] > 0 for s in stores):
        raise ValueError("Baseline infeasible: not enough supply to meet demand.")

    total_cost = sum(allocation[(w, s)] * cost[(w, s)] for w in warehouses for s in stores)
    return allocation, total_cost

baseline_alloc, baseline_cost = baseline_allocation()

# ----------------------------
# OPTIMIZATION MODEL (LP)
# ----------------------------

model = LpProblem("Transportation_Cost_Minimization", LpMinimize)

# Decision variables: units shipped from warehouse w to store s (non-negative)
x = LpVariable.dicts(
    "ship",
    ((w, s) for w in warehouses for s in stores),
    lowBound=0
)

# Objective: Minimize total transportation cost
model += lpSum(cost[(w, s)] * x[(w, s)] for w in warehouses for s in stores)

# Supply constraints: do not exceed warehouse supply
for w in warehouses:
    model += lpSum(x[(w, s)] for s in stores) <= supply[w], f"Supply_{w}"

# Demand constraints: meet each store's demand exactly
for s in stores:
    model += lpSum(x[(w, s)] for w in warehouses) == demand[s], f"Demand_{s}"

# Solve
model.solve()

optimized_cost = value(model.objective)
savings = baseline_cost - optimized_cost
savings_pct = (savings / baseline_cost) * 100

print("Baseline Cost:  ", round(baseline_cost, 2))
print("Optimized Cost: ", round(optimized_cost, 2))
print("Savings (%):    ", round(savings_pct, 2))

# ----------------------------
# EXPORT RESULTS
# ----------------------------

baseline_rows = []
optimized_rows = []

for w in warehouses:
    for s in stores:
        b_qty = float(baseline_alloc[(w, s)])
        o_qty = float(x[(w, s)].value())

        baseline_rows.append({
            "warehouse": w,
            "store": s,
            "units_shipped": b_qty,
            "unit_cost": cost[(w, s)],
            "total_lane_cost": b_qty * cost[(w, s)]
        })

        optimized_rows.append({
            "warehouse": w,
            "store": s,
            "units_shipped": o_qty,
            "unit_cost": cost[(w, s)],
            "total_lane_cost": o_qty * cost[(w, s)]
        })

baseline_df = pd.DataFrame(baseline_rows)
optimized_df = pd.DataFrame(optimized_rows)

baseline_df.to_csv("results/baseline_solution.csv", index=False)
optimized_df.to_csv("results/optimized_solution.csv", index=False)

summary = pd.DataFrame([{
    "baseline_cost": float(baseline_cost),
    "optimized_cost": float(optimized_cost),
    "savings": float(savings),
    "savings_pct": float(savings_pct)
}])
summary.to_csv("results/summary.csv", index=False)

print("\nWrote results to: results/baseline_solution.csv, results/optimized_solution.csv, results/summary.csv")
