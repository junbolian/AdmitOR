import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def _at(value, index):
    if isinstance(value, (int, float)):
        return value
    return value[index]


def _pair_coeff(value, p, c):
    if isinstance(value, (int, float)):
        return value
    row = value[p]
    if isinstance(row, (int, float)):
        return row
    return row[c]


def solve(params):
    prefs = params["participant_preferences"]
    car_cap = params["car_capacity"]
    part_cap = params["participant_capacity"]
    assign_val = params["assignment_value"]
    num_p = 7
    num_c = 7

    model = pyo.ConcreteModel()
    model.assign = pyo.Var(range(num_p), range(num_c), within=pyo.Binary)

    model.total_value = pyo.Objective(
        expr=sum(
            _pair_coeff(assign_val, p, c) * model.assign[p, c]
            for p in range(num_p)
            for c in range(num_c)
        ),
        sense=pyo.maximize,
    )

    def pref_rule(mod, p, c):
        return mod.assign[p, c] <= prefs[p][c]

    model.pref_limit = pyo.Constraint(range(num_p), range(num_c), rule=pref_rule)

    def part_rule(mod, p):
        return sum(mod.assign[p, c] for c in range(num_c)) <= _at(part_cap, p)

    model.part_limit = pyo.Constraint(range(num_p), rule=part_rule)

    def car_rule(mod, c):
        return sum(mod.assign[p, c] for p in range(num_p)) <= _at(car_cap, c)

    model.car_limit = pyo.Constraint(range(num_c), rule=car_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_value))
        return {"objective": obj_val, "status": "optimal"}
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}