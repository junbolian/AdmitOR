import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    fixed_cost = params["fixed_cost"]
    variable_cost = params["variable_cost"]
    capacity = params["capacity"]
    net_outflow = params["net_outflow"]

    nodes = [0, 1, 2, 3]
    arcs = [(0, 1), (0, 2), (0, 3), (1, 0), (1, 2), (1, 3),
            (2, 0), (2, 1), (2, 3), (3, 0), (3, 1), (3, 2)]
    n_arcs = len(arcs)

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(range(n_arcs), domain=pyo.NonNegativeReals)
    model.open = pyo.Var(range(n_arcs), domain=pyo.Binary)

    def total_cost(mod):
        return sum(fixed_cost[i] * mod.open[i] + variable_cost[i] * mod.flow[i]
                   for i in range(n_arcs))
    model.obj = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    def balance(mod, n):
        out_f = sum(mod.flow[i] for i, (u, v) in enumerate(arcs) if u == n)
        in_f = sum(mod.flow[i] for i, (u, v) in enumerate(arcs) if v == n)
        return out_f - in_f == net_outflow[n]
    model.balance = pyo.Constraint(nodes, rule=balance)

    def link_cap(mod, i):
        return mod.flow[i] <= capacity[i] * mod.open[i]
    model.link_cap = pyo.Constraint(range(n_arcs), rule=link_cap)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}