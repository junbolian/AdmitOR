import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = int(params["num_cities"])
    u_lb = params["u_lower"]
    u_ub = params["u_upper"]
    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=range(n))
    model.arcs = pyo.Set(dimen=2, initialize=((i, j) for i in range(n) for j in range(n) if i != j))
    model.x = pyo.Var(model.arcs, domain=pyo.Binary)
    model.u = pyo.Var(model.I, bounds=(u_lb, u_ub))

    def obj_rule(m):
        return sum(params[f"travel_cost_{i}_{j}"] * m.x[i, j] for (i, j) in m.arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def out_degree_rule(m, i):
        return sum(m.x[i, j] for j in m.I if j != i) == 1
    model.out_degree = pyo.Constraint(model.I, rule=out_degree_rule)

    def in_degree_rule(m, j):
        return sum(m.x[i, j] for i in m.I if i != j) == 1
    model.in_degree = pyo.Constraint(model.I, rule=in_degree_rule)

    def mtz_rule(m, i, j):
        if i == 0 or j == 0:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + (n - 1) * m.x[i, j] <= n - 2
    model.mtz = pyo.Constraint(model.arcs, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}