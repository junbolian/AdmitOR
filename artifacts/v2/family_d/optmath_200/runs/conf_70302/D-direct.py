import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacity = params["capacity"]
    contract_demand = params["contract_demand"]
    min_delivery = params["min_delivery"]
    cost = params["cost"]
    n_producers = len(capacity)
    n_contracts = len(contract_demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_producers - 1)
    model.J = pyo.RangeSet(0, n_contracts - 1)

    model.x = pyo.Var(model.I, model.J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(model.I, model.J, domain=pyo.Binary)

    model.capacity_con = pyo.Constraint(
        model.I,
        rule=lambda m, i: sum(m.x[i, j] for j in m.J) <= capacity[i],
    )
    model.demand_con = pyo.Constraint(
        model.J,
        rule=lambda m, j: sum(m.x[i, j] for i in m.I) >= contract_demand[j],
    )
    model.at_least_two = pyo.Constraint(
        model.J,
        rule=lambda m, j: sum(m.y[i, j] for i in m.I) >= 2,
    )
    model.min_del_con = pyo.Constraint(
        model.I,
        model.J,
        rule=lambda m, i, j: m.x[i, j] >= min_delivery[i] * m.y[i, j],
    )
    model.link_con = pyo.Constraint(
        model.I,
        model.J,
        rule=lambda m, i, j: m.x[i, j] <= capacity[i] * m.y[i, j],
    )

    model.obj = pyo.Objective(
        expr=sum(cost[i][j] * model.x[i, j] for i in model.I for j in model.J),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}