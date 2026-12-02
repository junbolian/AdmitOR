import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    N = [0, 1, 2, 3, 4, 5]
    arcs = [(i, j) for i in N for j in N if i != j]
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    c = {(i, j): params[f"cost_{i}_{j}"] for (i, j) in arcs}
    model.x = pyo.Var(model.arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(c[i, j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )
    b = {k: 0.0 for k in N}
    b[0] = params["supply_node0"]
    b[5] = -params["demand_node5"]

    def bal_rule(m, k):
        outflow = sum(m.x[k, j] for j in N if j != k)
        inflow = sum(m.x[i, k] for i in N if i != k)
        return outflow - inflow == b[k]

    model.bal = pyo.Constraint(N, rule=bal_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}