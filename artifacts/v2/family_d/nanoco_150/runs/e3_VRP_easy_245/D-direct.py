import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    N = params["num_sites"]
    K = params["num_trucks"]
    cost = params["travel_cost"]
    model = pyo.ConcreteModel()
    nodes = range(N + 1)
    customers = range(1, N + 1)
    model.x = pyo.Var(nodes, nodes, domain=pyo.Binary)
    for i in nodes:
        model.x[i, i].fix(0)
    model.u = pyo.Var(customers, bounds=(1, N))
    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in nodes for j in nodes if i != j),
        sense=pyo.minimize,
    )

    def out_degree(mod, i):
        return sum(mod.x[i, j] for j in nodes if j != i) == 1

    model.out_degree = pyo.Constraint(customers, rule=out_degree)

    def in_degree(mod, j):
        return sum(mod.x[i, j] for i in nodes if i != j) == 1

    model.in_degree = pyo.Constraint(customers, rule=in_degree)
    model.depot_out = pyo.Constraint(expr=sum(model.x[0, j] for j in customers) == K)
    model.depot_in = pyo.Constraint(expr=sum(model.x[i, 0] for i in customers) == K)

    def mtz(mod, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mod.u[i] - mod.u[j] + N * mod.x[i, j] <= N - 1

    model.mtz = pyo.Constraint(customers, customers, rule=mtz)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}