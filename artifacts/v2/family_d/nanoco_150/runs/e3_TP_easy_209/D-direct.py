import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    coords = params["node_coordinates"]
    supplies = params["farm_supply"]
    demands = params["retail_demand"]
    capacities = params["arc_capacities"]
    costs = params["arc_unit_costs"]

    farms = [0, 1, 2]
    retails = [3, 4, 5, 6]
    arc_list = [(f, r) for f in farms for r in retails]

    model = pyo.ConcreteModel()
    model.ARCS = pyo.Set(initialize=arc_list, dimen=2)

    cap_map = {arc_list[k]: capacities[k] for k in range(12)}
    cost_map = {arc_list[k]: costs[k] for k in range(12)}

    model.cap = pyo.Param(model.ARCS, initialize=cap_map)
    model.unit_cost = pyo.Param(model.ARCS, initialize=cost_map)
    model.flow = pyo.Var(model.ARCS, domain=pyo.NonNegativeReals)

    def capacity_rule(m, i, j):
        return m.flow[i, j] <= m.cap[i, j]
    model.capacity_con = pyo.Constraint(model.ARCS, rule=capacity_rule)

    def supply_rule(m, i):
        return sum(m.flow[i, j] for j in retails) == supplies[i]
    model.supply_con = pyo.Constraint(farms, rule=supply_rule)

    def demand_rule(m, j):
        return sum(m.flow[i, j] for i in farms) == demands[j - 3]
    model.demand_con = pyo.Constraint(retails, rule=demand_rule)

    def objective_rule(m):
        return sum(m.unit_cost[i, j] * m.flow[i, j] for (i, j) in m.ARCS)
    model.obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}