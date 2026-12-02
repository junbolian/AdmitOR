import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplies = params["supplies"]
    arc_capacities = params["arc_capacities"]
    arc_unit_costs = params["arc_unit_costs"]

    arcs = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (2, 5),
            (3, 4), (3, 5), (0, 4), (0, 5), (1, 4), (1, 5)]
    n_arcs = 12
    nodes = range(6)

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(range(n_arcs), domain=pyo.NonNegativeReals)

    def cap_rule(mdl, i):
        return mdl.flow[i] <= arc_capacities[i]
    model.cap = pyo.Constraint(range(n_arcs), rule=cap_rule)

    def balance_rule(mdl, n):
        outflow = sum(mdl.flow[i] for i in range(n_arcs) if arcs[i][0] == n)
        inflow = sum(mdl.flow[i] for i in range(n_arcs) if arcs[i][1] == n)
        return outflow - inflow == supplies[n]
    model.balance = pyo.Constraint(nodes, rule=balance_rule)

    model.obj = pyo.Objective(
        expr=sum(model.flow[i] * arc_unit_costs[i] for i in range(n_arcs)),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}