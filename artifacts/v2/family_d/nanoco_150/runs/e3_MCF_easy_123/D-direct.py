import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplies = params["supplies"]
    capacities = params["capacities"]
    costs = params["costs"]

    arc_list = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (2, 5),
                (3, 4), (3, 5), (0, 4), (0, 5), (1, 4), (1, 5)]
    num_arcs = 12
    num_nodes = 6

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(range(num_arcs), domain=pyo.NonNegativeReals)

    def cap_rule(mdl, k):
        return mdl.flow[k] <= capacities[k]
    model.capacity_con = pyo.Constraint(range(num_arcs), rule=cap_rule)

    def balance_rule(mdl, n):
        outflow = sum(mdl.flow[k] for k in range(num_arcs) if arc_list[k][0] == n)
        inflow = sum(mdl.flow[k] for k in range(num_arcs) if arc_list[k][1] == n)
        return outflow - inflow == supplies[n]
    model.balance_con = pyo.Constraint(range(num_nodes), rule=balance_rule)

    model.obj = pyo.Objective(
        expr=sum(costs[k] * model.flow[k] for k in range(num_arcs)),
        sense=pyo.minimize,
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}