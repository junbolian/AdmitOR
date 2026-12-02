import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    demand = params["bandwidth_demand"]
    nodes = list(range(8))
    ub = sum(demand)
    max_d = max(demand)
    big_m = ub + max_d
    conflict_list = [(0, 1), (2, 4), (2, 7), (3, 7), (1, 4), (2, 3), (0, 5), (2, 5), (3, 5)]

    model = pyo.ConcreteModel()
    model.s = pyo.Var(nodes, domain=pyo.Integers, bounds=(1, ub))
    model.M = pyo.Var(domain=pyo.Integers, bounds=(1, ub))
    model.pairs = pyo.Set(initialize=conflict_list, dimen=2)
    model.y = pyo.Var(model.pairs, domain=pyo.Binary)

    def max_rule(mod, i):
        return mod.M >= mod.s[i] + demand[i] - 1
    model.max_cons = pyo.Constraint(nodes, rule=max_rule)

    def order1_rule(mod, i, j):
        return mod.s[i] + demand[i] <= mod.s[j] + big_m * (1 - mod.y[i, j])
    model.order1 = pyo.Constraint(model.pairs, rule=order1_rule)

    def order2_rule(mod, i, j):
        return mod.s[j] + demand[j] <= mod.s[i] + big_m * mod.y[i, j]
    model.order2 = pyo.Constraint(model.pairs, rule=order2_rule)

    model.obj = pyo.Objective(expr=model.M, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}