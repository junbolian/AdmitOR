import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    source_supply = params["source_supply"]
    sink_demand = params["sink_demand"]
    nodes = list(range(7))
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(
        initialize=[(i, j) for i in nodes for j in nodes if i != j], dimen=2
    )
    model.flow = pyo.Var(model.arcs, domain=pyo.Binary)

    def objective_rule(m):
        return sum(cost_matrix[i][j] * m.flow[i, j] for (i, j) in m.arcs)

    model.total_cost = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def flow_balance(m, k):
        out_flow = sum(m.flow[k, j] for j in nodes if j != k)
        in_flow = sum(m.flow[i, k] for i in nodes if i != k)
        if k == 0:
            return out_flow - in_flow == source_supply
        elif k == 6:
            return in_flow - out_flow == sink_demand
        else:
            return out_flow - in_flow == 0

    model.balance = pyo.Constraint(nodes, rule=flow_balance)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}