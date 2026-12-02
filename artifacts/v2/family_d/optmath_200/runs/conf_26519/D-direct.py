import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    employee_capacity = params["employee_capacity"]
    project_demand = params["project_demand"]
    allocation_limit = params["allocation_limit"]
    cost_per_hour = params["cost_per_hour"]

    E = range(len(employee_capacity))
    P = range(len(project_demand))

    model = pyo.ConcreteModel()
    model.x = pyo.Var(E, P, domain=pyo.NonNegativeReals)

    model.capacity = pyo.Constraint(
        E,
        rule=lambda mod, e: sum(mod.x[e, p] for p in P) <= employee_capacity[e],
    )
    model.demand = pyo.Constraint(
        P,
        rule=lambda mod, p: sum(mod.x[e, p] for e in E) == project_demand[p],
    )
    model.alloc_limit = pyo.Constraint(
        E,
        P,
        rule=lambda mod, e, p: mod.x[e, p] <= allocation_limit[e][p],
    )
    model.objective = pyo.Objective(
        expr=sum(cost_per_hour[e][p] * model.x[e, p] for e in E for p in P),
        sense=pyo.minimize,
    )

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible or failed"}