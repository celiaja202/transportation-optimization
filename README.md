# Transportation Cost Optimization (Linear Programming)

## Objective
Minimize transportation cost across warehouses and retail stores while satisfying store demand and respecting warehouse supply constraints.

## Problem Structure
- **Warehouses:** 3 (W1–W3)
- **Retail Stores:** 4 (S1–S4)
- **Inputs:** unit transportation costs, warehouse supply, store demand
- **Output:** optimal shipment plan that minimizes total cost

## Model Formulation

### Decision Variables
`ship[w, s]` = units shipped from warehouse **w** to store **s**

### Objective
Minimize total transportation cost:

`min Σ(cost[w,s] × ship[w,s])`

### Constraints
- **Supply:** total shipped from each warehouse ≤ available supply  
- **Demand:** total received by each store = required demand  
- **Non-negativity:** shipments ≥ 0

## Methodology
1. Constructed a naive baseline allocation (simple sequential fulfillment).
2. Formulated a linear programming transportation model in **PuLP**.
3. Solved for the minimum-cost allocation.
4. Exported lane-level shipment plans and compared baseline vs optimized cost.

## How to Run

```bash
python -m venv venv
# mac/linux
source venv/bin/activate
# windows
venv\Scripts\activate

pip install -r requirements.txt
python transportation_optimization.py
```

## Outputs
After running, the script writes:
- `results/baseline_solution.csv`
- `results/optimized_solution.csv`
- `results/summary.csv`

## Tools
Python, PuLP, pandas
