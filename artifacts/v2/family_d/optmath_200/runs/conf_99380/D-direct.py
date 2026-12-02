import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    periods = list(range(7))

    demand_A = params["demand_A"]
    demand_B = params["demand_B"]
    prod_cost_A = params["prod_cost_A"]
    prod_cost_B = params["prod_cost_B"]
    setup_cost_A = params["setup_cost_A"]
    setup_cost_B = params["setup_cost_B"]
    hold_cost_A = params["hold_cost_A"]
    hold_cost_B = params["hold_cost_B"]
    resource_usage_A = params["resource_usage_A"]
    resource_usage_B = params["resource_usage_B"]
    resource_capacity = params["resource_capacity"]

    dA = [0] * 7
    dB = [0] * 7
    dA[0] = demand_A[0]
    dB[0] = demand_B[0]
    for t in range(1, 7):
        dA[t] = demand_A[t] - demand_A[t - 1]
        dB[t] = demand_B[t] - demand_B[t - 1]

    model.xA = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.xB = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.yA = pyo.Var(periods, domain=pyo.Binary)
    model.yB = pyo.Var(periods, domain=pyo.Binary)
    model.IA = pyo.Var(periods, domain=pyo.NonNegativeReals)
    model.IB = pyo.Var(periods, domain=pyo.NonNegativeReals)

    model.obj = pyo.Objective(
        expr=sum(
            prod_cost_A[t] * model.xA[t]
            + setup_cost_A[t] * model.yA[t]
            + hold_cost_A[t] * model.IA[t]
            + prod_cost_B[t] * model.xB[t]
            + setup_cost_B[t] * model.yB[t]
            + hold_cost_B[t] * model.IB[t]
            for t in periods
        ),
        sense=pyo.minimize,
    )

    model.invA = pyo.ConstraintList()
    model.invB = pyo.ConstraintList()
    for t in periods:
        if t == 0:
            model.invA.add(model.IA[t] == model.xA[t] - dA[t])
            model.invB.add(model.IB[t] == model.xB[t] - dB[t])
        else:
            model.invA.add(model.IA[t] == model.IA[t - 1] + model.xA[t] - dA[t])
            model.invB.add(model.IB[t] == model.IB[t - 1] + model.xB[t] - dB[t])

    model.resource = pyo.ConstraintList()
    model.linkA = pyo.ConstraintList()
    model.linkB = pyo.ConstraintList()
    for t in periods:
        model.resource.add(
            resource_usage_A * model.xA[t] + resource_usage_B * model.xB[t]
            <= resource_capacity[t]
        )
        bigM_A = resource_capacity[t] / resource_usage_A
        bigM_B = resource_capacity[t] / resource_usage_B
        model.linkA.add(model.xA[t] <= bigM_A * model.yA[t])
        model.linkB.add(model.xB[t] <= bigM_B * model.yB[t])

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}