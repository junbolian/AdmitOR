import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    periods = [0, 1, 2, 3, 4]
    model.n0 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.n1 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.s0 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.s1 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.g0 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.g1 = pyo.Var(periods, domain=pyo.NonNegativeIntegers)
    model.obj = pyo.Objective(
        expr=sum(
            params["fixed_cost_type0"] * model.n0[p]
            + params["fixed_cost_type1"] * model.n1[p]
            + params["variable_cost_type0"] * model.g0[p]
            + params["variable_cost_type1"] * model.g1[p]
            + params["start_cost_type0"] * model.s0[p]
            + params["start_cost_type1"] * model.s1[p]
            for p in periods
        ),
        sense=pyo.minimize,
    )
    model.cons = pyo.ConstraintList()
    for p in periods:
        model.cons.add(model.g0[p] + model.g1[p] >= params["demand"][p])
        model.cons.add(
            params["max_output_type0"] * model.n0[p]
            + params["max_output_type1"] * model.n1[p]
            >= params["capacity_req"][p]
        )
        model.cons.add(model.g0[p] >= params["min_output_type0"] * model.n0[p])
        model.cons.add(model.g0[p] <= params["max_output_type0"] * model.n0[p])
        model.cons.add(model.g1[p] >= params["min_output_type1"] * model.n1[p])
        model.cons.add(model.g1[p] <= params["max_output_type1"] * model.n1[p])
        model.cons.add(model.n0[p] <= params["max_operational_type0"])
        model.cons.add(model.n1[p] <= params["max_operational_type1"])
    model.cons.add(model.s0[0] <= params["max_start_period0_type0"])
    model.cons.add(model.s1[0] <= params["max_start_period0_type1"])
    for p in [1, 2, 3, 4]:
        model.cons.add(model.s0[p] <= model.n0[p - 1])
        model.cons.add(model.s1[p] <= model.n1[p - 1])
        model.cons.add(model.n0[p] <= model.n0[p - 1] + model.s0[p])
        model.cons.add(model.n1[p] <= model.n1[p - 1] + model.s1[p])
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}