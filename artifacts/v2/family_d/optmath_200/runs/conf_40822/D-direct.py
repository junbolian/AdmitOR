import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    assignment_allowance = params["assignment_allowance"]
    participant_assignment_capacity = params["participant_assignment_capacity"]
    car_assignment_capacity = params["car_assignment_capacity"]

    model = pyo.ConcreteModel()
    model.I = pyo.Set(initialize=range(4))
    model.J = pyo.Set(initialize=range(5))
    model.x = pyo.Var(model.I, model.J, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(model.x[i, j] for i in model.I for j in model.J),
        sense=pyo.maximize,
    )

    def participant_cap_rule(mdl, i):
        return sum(mdl.x[i, j] for j in mdl.J) <= participant_assignment_capacity[i]

    model.participant_cap = pyo.Constraint(model.I, rule=participant_cap_rule)

    def car_cap_rule(mdl, j):
        return sum(mdl.x[i, j] for i in mdl.I) <= car_assignment_capacity[j]

    model.car_cap = pyo.Constraint(model.J, rule=car_cap_rule)

    def eligibility_rule(mdl, i, j):
        return mdl.x[i, j] <= assignment_allowance[i][j]

    model.eligibility = pyo.Constraint(model.I, model.J, rule=eligibility_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}