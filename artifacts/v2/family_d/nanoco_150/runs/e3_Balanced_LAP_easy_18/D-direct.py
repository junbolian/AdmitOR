import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cost_matrix = params["cost_matrix"]
    n = len(cost_matrix)
    model = pyo.ConcreteModel()
    model.staff = pyo.RangeSet(0, n - 1)
    model.registers = pyo.RangeSet(0, n - 1)
    model.assign = pyo.Var(model.staff, model.registers, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(
            cost_matrix[i][j] * mdl.assign[i, j]
            for i in mdl.staff
            for j in mdl.registers
        )

    model.total_cost = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def one_register_per_staff(mdl, i):
        return sum(mdl.assign[i, j] for j in mdl.registers) == 1

    model.staff_assign = pyo.Constraint(model.staff, rule=one_register_per_staff)

    def one_staff_per_register(mdl, j):
        return sum(mdl.assign[i, j] for i in mdl.staff) == 1

    model.register_assign = pyo.Constraint(model.registers, rule=one_staff_per_register)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_cost))
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}
    return {"objective": obj_val, "status": "optimal"}