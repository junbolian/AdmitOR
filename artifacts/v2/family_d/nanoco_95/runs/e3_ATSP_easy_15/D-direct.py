import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost = params["transition_cost_matrix"]
    coordinates_x = params["coordinates_x"]
    coordinates_y = params["coordinates_y"]
    n = len(cost)
    nodes = range(n)
    nondepot = range(1, n)
    model = pyo.ConcreteModel()
    arcs = [(i, j) for i in nodes for j in nodes if i != j]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var(nondepot, bounds=(1, n - 1), domain=pyo.Reals)

    def objective_rule(mod):
        return sum(cost[i][j] * mod.x[i, j] for (i, j) in arcs)

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def out_degree_rule(mod, i):
        return sum(mod.x[i, j] for j in nodes if j != i) == 1

    model.out_degree = pyo.Constraint(nodes, rule=out_degree_rule)

    def in_degree_rule(mod, j):
        return sum(mod.x[i, j] for i in nodes if i != j) == 1

    model.in_degree = pyo.Constraint(nodes, rule=in_degree_rule)

    def mtz_rule(mod, i, j):
        if i != j:
            return mod.u[i] - mod.u[j] + (n - 1) * mod.x[i, j] <= n - 2
        return pyo.Constraint.Skip

    model.mtz_con = pyo.Constraint(nondepot, nondepot, rule=mtz_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
    except ValueError:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}