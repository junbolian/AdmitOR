import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    truck_capacity = params["truck_capacity"]
    shipment_weights = params["shipment_weights"]
    num_trucks = params["num_trucks"]
    num_shipments = len(shipment_weights)

    model = pyo.ConcreteModel()
    model.S = pyo.RangeSet(0, num_shipments - 1)
    model.T = pyo.RangeSet(0, num_trucks - 1)

    model.x = pyo.Var(model.S, model.T, domain=pyo.Binary)
    model.y = pyo.Var(model.T, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.y[t] for t in model.T),
        sense=pyo.minimize,
    )

    def assign_rule(m, s):
        return sum(m.x[s, t] for t in m.T) == 1
    model.assign = pyo.Constraint(model.S, rule=assign_rule)

    def cap_rule(m, t):
        return (
            sum(shipment_weights[s] * m.x[s, t] for s in m.S)
            <= truck_capacity * m.y[t]
        )
    model.capacity = pyo.Constraint(model.T, rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}