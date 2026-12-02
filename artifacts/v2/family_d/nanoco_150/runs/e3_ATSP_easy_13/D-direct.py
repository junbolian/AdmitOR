import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n = params["n_nodes"]
    _coords = params["coords"]
    c = params["cost_matrix"]
    model = pyo.ConcreteModel()
    model.nodes = pyo.Set(initialize=list(range(n)))
    arcs = [(i, j) for i in range(n) for j in range(n) if i != j]
    model.arcs = pyo.Set(initialize=arcs, dimen=2)
    model.x = pyo.Var(model.arcs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(c[i][j] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )

    def out_rule(m, i):
        return sum(m.x[i, j] for j in range(n) if j != i) == 1

    model.out_degree = pyo.Constraint(model.nodes, rule=out_rule)

    def in_rule(m, j):
        return sum(m.x[i, j] for i in range(n) if i != j) == 1

    model.in_degree = pyo.Constraint(model.nodes, rule=in_rule)

    cust = list(range(1, n))
    model.cust = pyo.Set(initialize=cust)
    model.u = pyo.Var(model.cust, bounds=(1, n - 1))

    def mtz_rule(m, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return m.u[i] - m.u[j] + (n - 1) * m.x[i, j] <= (n - 2)

    model.subtour_elim = pyo.Constraint(model.cust, model.cust, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}