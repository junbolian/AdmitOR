import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.x01 = pyo.Var(domain=pyo.Binary)
    model.x02 = pyo.Var(domain=pyo.Binary)
    model.x10 = pyo.Var(domain=pyo.Binary)
    model.x12 = pyo.Var(domain=pyo.Binary)
    model.x20 = pyo.Var(domain=pyo.Binary)
    model.x21 = pyo.Var(domain=pyo.Binary)
    model.u1 = pyo.Var(bounds=(params["position_lb_city1"], params["position_ub_city1"]))
    model.u2 = pyo.Var(bounds=(params["position_lb_city2"], params["position_ub_city2"]))
    model.obj = pyo.Objective(
        expr=(
            params["cost_0_1"] * model.x01
            + params["cost_0_2"] * model.x02
            + params["cost_1_0"] * model.x10
            + params["cost_1_2"] * model.x12
            + params["cost_2_0"] * model.x20
            + params["cost_2_1"] * model.x21
        ),
        sense=pyo.minimize,
    )
    model.out0 = pyo.Constraint(expr=model.x01 + model.x02 == 1)
    model.out1 = pyo.Constraint(expr=model.x10 + model.x12 == 1)
    model.out2 = pyo.Constraint(expr=model.x20 + model.x21 == 1)
    model.in0 = pyo.Constraint(expr=model.x10 + model.x20 == 1)
    model.in1 = pyo.Constraint(expr=model.x01 + model.x21 == 1)
    model.in2 = pyo.Constraint(expr=model.x02 + model.x12 == 1)
    eps = 1e-5
    big12 = params["position_ub_city1"] - params["position_lb_city2"] + eps
    big21 = params["position_ub_city2"] - params["position_lb_city1"] + eps
    model.sec12 = pyo.Constraint(
        expr=model.u1 - model.u2 <= -eps + big12 * (1 - model.x12)
    )
    model.sec21 = pyo.Constraint(
        expr=model.u2 - model.u1 <= -eps + big21 * (1 - model.x21)
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}