import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_costs = params["fixed_costs"]
    ship_costs = params["shipping_costs_col0"]
    demands = params["demands"]
    capacities = params["capacities"]
    n_dc = len(fixed_costs)
    n_stores = len(demands)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_dc - 1)
    model.J = pyo.RangeSet(0, n_stores - 1)
    model.y = pyo.Var(model.I, domain=pyo.Binary)
    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)

    def objective_rule(mod):
        return (
            sum(fixed_costs[i] * mod.y[i] for i in mod.I)
            + sum(ship_costs[i] * mod.x[i, j] for i in mod.I for j in mod.J)
        )

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def demand_satisfy(mod, j):
        return sum(mod.x[i, j] for i in mod.I) == demands[j]

    model.demand_constr = pyo.Constraint(model.J, rule=demand_satisfy)

    def cap_limit(mod, i):
        return sum(mod.x[i, j] for j in mod.J) <= capacities[i] * mod.y[i]

    model.cap_constr = pyo.Constraint(model.I, rule=cap_limit)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}