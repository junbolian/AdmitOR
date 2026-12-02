import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n = params["n_cities"]
    pub = params["position_upper_bound"]
    cities = range(n)
    arcs = [(i, j) for i in cities for j in cities if i != j]
    cost = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(cities, bounds=(0, pub))
    model.obj = pyo.Objective(
        expr=sum(cost[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def leave_rule(mod, i):
        return sum(mod.x[i, j] for j in cities if j != i) == 1

    model.leave = pyo.Constraint(cities, rule=leave_rule)

    def enter_rule(mod, j):
        return sum(mod.x[i, j] for i in cities if i != j) == 1

    model.enter = pyo.Constraint(cities, rule=enter_rule)

    non_depot = [i for i in cities if i != 0]

    def mtz_rule(mod, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mod.u[i] - mod.u[j] + n * mod.x[i, j] <= n - 1

    model.mtz = pyo.Constraint(non_depot, non_depot, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}