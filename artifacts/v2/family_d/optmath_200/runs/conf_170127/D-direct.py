import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    availability = [int(v) for v in params["availability"]]
    demand = [float(v) for v in params["demand"]]
    capacity = [[float(v) for v in row] for row in params["capacity"]]
    cost = [[float(v) for v in row] for row in params["cost"]]

    n_ac = len(availability)
    n_rt = len(demand)

    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_ac - 1)
    model.J = pyo.RangeSet(0, n_rt - 1)

    # Finite bounds are required so HiGHS records integrality correctly
    # (unbounded integer vars can be reported as infeasible_or_unbounded).
    model.x = pyo.Var(
        model.I,
        model.J,
        domain=pyo.NonNegativeIntegers,
        bounds=lambda mdl, i, j: (0, availability[i]),
    )

    model.obj = pyo.Objective(
        expr=pyo.quicksum(
            cost[i][j] * model.x[i, j] for i in model.I for j in model.J
        ),
        sense=pyo.minimize,
    )

    def avail_rule(mdl, i):
        return pyo.quicksum(mdl.x[i, j] for j in mdl.J) <= availability[i]

    model.availability_con = pyo.Constraint(model.I, rule=avail_rule)

    def demand_rule(mdl, j):
        return pyo.quicksum(capacity[i][j] * mdl.x[i, j] for i in mdl.I) >= demand[j]

    model.demand_con = pyo.Constraint(model.J, rule=demand_rule)

    solver = Highs()
    solver.highs_options["presolve"] = "off"
    solver.highs_options["allow_unbounded_or_infeasible"] = False
    solver.solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except (ValueError, TypeError):
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}