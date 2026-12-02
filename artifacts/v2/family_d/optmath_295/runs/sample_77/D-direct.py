import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    aircraft_availability = params["aircraft_availability"]
    route_demand = params["route_demand"]
    cost_matrix = params["cost_matrix"]
    capacity_matrix = params["capacity_matrix"]

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, 7)
    model.J = pyo.RangeSet(0, 7)
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(cost_matrix[i][j] * model.x[i, j] for i in model.I for j in model.J),
        sense=pyo.minimize,
    )

    def avail_rule(m, i):
        return sum(m.x[i, j] for j in m.J) <= aircraft_availability[i]

    model.avail_con = pyo.Constraint(model.I, rule=avail_rule)

    def demand_rule(m, j):
        return sum(capacity_matrix[i][j] * m.x[i, j] for i in m.I) >= route_demand[j]

    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}