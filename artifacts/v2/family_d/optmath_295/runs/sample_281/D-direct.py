import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    assignment_cost = params["assignment_cost"]
    required_assignments = params["required_assignments"]
    model = pyo.ConcreteModel()
    peaks = range(5)
    aas = range(6)
    model.x = pyo.Var(peaks, aas, domain=pyo.Binary)

    model.obj = pyo.Objective(
        expr=sum(assignment_cost[i][j] * model.x[i, j] for i in peaks for j in aas),
        sense=pyo.minimize,
    )

    model.peak_limit = pyo.Constraint(
        peaks, rule=lambda m, i: sum(m.x[i, j] for j in aas) <= 1
    )
    model.aa_limit = pyo.Constraint(
        aas, rule=lambda m, j: sum(m.x[i, j] for i in peaks) <= 1
    )
    model.exact_count = pyo.Constraint(
        expr=sum(model.x[i, j] for i in peaks for j in aas) == required_assignments
    )

    model.noe_0_4_0_1 = pyo.Constraint(expr=model.x[0, 0] + model.x[4, 1] <= 1)
    model.noe_0_4_0_3 = pyo.Constraint(expr=model.x[0, 0] + model.x[4, 3] <= 1)
    model.noe_0_4_0_4 = pyo.Constraint(expr=model.x[0, 0] + model.x[4, 4] <= 1)
    model.noe_1_2_0_1 = pyo.Constraint(expr=model.x[1, 0] + model.x[2, 1] <= 1)
    model.noe_1_2_0_3 = pyo.Constraint(expr=model.x[1, 0] + model.x[2, 3] <= 1)
    model.noe_1_2_0_4 = pyo.Constraint(expr=model.x[1, 0] + model.x[2, 4] <= 1)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}