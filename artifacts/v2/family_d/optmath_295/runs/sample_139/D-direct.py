import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4]
    arcs = [(i, j) for i in nodes for j in nodes if i != j]

    fixed = {(i, j): params[f"fixed_cost_{i}_{j}"] for i, j in arcs}
    cap = {(i, j): params[f"capacity_{i}_{j}"] for i, j in arcs}
    varc = {(i, j): params[f"variable_cost_{i}_{j}"] for i, j in arcs}
    net_out = {
        0: params["net_outflow_demand_hub0"],
        1: params["net_outflow_demand_hub1"],
        2: 0,
        3: -params["net_inflow_supply_hub3"],
        4: -params["net_inflow_supply_hub4"],
    }

    model.y = pyo.Var(arcs, domain=pyo.Binary)
    model.x = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=(
            sum(fixed[i, j] * model.y[i, j] for i, j in arcs)
            + sum(varc[i, j] * model.x[i, j] for i, j in arcs)
        ),
        sense=pyo.minimize,
    )

    def cap_rule(mdl, i, j):
        return mdl.x[i, j] <= cap[i, j] * mdl.y[i, j]

    model.cap_con = pyo.Constraint(arcs, rule=cap_rule)

    def bal_rule(mdl, k):
        outflow = sum(mdl.x[k, j] for j in nodes if j != k)
        inflow = sum(mdl.x[i, k] for i in nodes if i != k)
        return outflow - inflow == net_out[k]

    model.bal_con = pyo.Constraint(nodes, rule=bal_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}