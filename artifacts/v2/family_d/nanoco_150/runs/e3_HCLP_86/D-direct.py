import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    construction_cost = params["construction_cost"]
    demand_weight = params["demand_weight"]
    premium_benefit = params["premium_benefit"]
    R1 = params["critical_response_threshold_R1"]
    R2 = params["premium_response_threshold_R2"]
    travel_time = params["travel_time"]

    n_residents = 29
    n_sites = 10

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_residents - 1)
    model.J = pyo.RangeSet(0, n_sites - 1)

    model.y = pyo.Var(model.J, domain=pyo.Binary)
    model.z = pyo.Var(model.I, domain=pyo.Binary)

    def obj_rule(m):
        return (
            sum(construction_cost[j] * m.y[j] for j in m.J)
            - sum(premium_benefit[i] * m.z[i] for i in m.I)
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cover_r1_rule(m, i):
        return sum(m.y[j] for j in m.J if travel_time[i][j] <= R1) >= 1

    model.cover_r1 = pyo.Constraint(model.I, rule=cover_r1_rule)

    def premium_rule(m, i):
        return m.z[i] <= sum(m.y[j] for j in m.J if travel_time[i][j] <= R2)

    model.premium = pyo.Constraint(model.I, rule=premium_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}