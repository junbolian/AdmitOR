import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_costs = params["fixed_costs"]
    shipping_cost_matrix = params["shipping_cost_matrix"]
    demands = params["demands"]
    capacities = params["capacities"]

    model = pyo.ConcreteModel()
    F = range(4)
    C = range(7)

    model.y = pyo.Var(F, domain=pyo.Binary)
    model.x = pyo.Var(F, C, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return (
            sum(fixed_costs[f] * mod.y[f] for f in F)
            + sum(shipping_cost_matrix[f][c] * mod.x[f, c] for f in F for c in C)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def demand_rule(mod, c):
        return sum(mod.x[f, c] for f in F) == demands[c]

    model.demand_con = pyo.Constraint(C, rule=demand_rule)

    def capacity_rule(mod, f):
        return sum(mod.x[f, c] for c in C) <= capacities[f] * mod.y[f]

    model.capacity_con = pyo.Constraint(F, rule=capacity_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible or failed"}