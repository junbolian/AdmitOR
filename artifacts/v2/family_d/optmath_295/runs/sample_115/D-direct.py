import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplies = params["supplies"]
    demands = params["demands"]
    costs = params["costs"]
    n_w = len(supplies)
    n_s = len(demands)

    model = pyo.ConcreteModel()
    model.warehouses = pyo.RangeSet(0, n_w - 1)
    model.stores = pyo.RangeSet(0, n_s - 1)
    model.x = pyo.Var(model.warehouses, model.stores, domain=pyo.NonNegativeReals)

    def supply_rule(mod, i):
        return sum(mod.x[i, j] for j in mod.stores) == supplies[i]
    model.supply_con = pyo.Constraint(model.warehouses, rule=supply_rule)

    def demand_rule(mod, j):
        return sum(mod.x[i, j] for i in mod.warehouses) == demands[j]
    model.demand_con = pyo.Constraint(model.stores, rule=demand_rule)

    def obj_rule(mod):
        return sum(costs[i][j] * mod.x[i, j] for i in mod.warehouses for j in mod.stores)
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}