import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    cities = [0, 1, 2]
    arcs = [(i, j) for i in cities for j in cities if i != j]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.u = pyo.Var([1, 2], bounds=(0, 2))

    model.obj = pyo.Objective(
        expr=(
            params["cost_0_1"] * model.x[0, 1]
            + params["cost_0_2"] * model.x[0, 2]
            + params["cost_1_0"] * model.x[1, 0]
            + params["cost_1_2"] * model.x[1, 2]
            + params["cost_2_0"] * model.x[2, 0]
            + params["cost_2_1"] * model.x[2, 1]
        ),
        sense=pyo.minimize,
    )

    def out_degree(mdl, i):
        return sum(mdl.x[i, j] for j in cities if j != i) == 1

    def in_degree(mdl, j):
        return sum(mdl.x[i, j] for i in cities if i != j) == 1

    model.out_con = pyo.Constraint(cities, rule=out_degree)
    model.in_con = pyo.Constraint(cities, rule=in_degree)
    model.sec_12 = pyo.Constraint(
        expr=model.u[1] <= model.u[2] - 1 + 3 * (1 - model.x[1, 2])
    )
    model.sec_21 = pyo.Constraint(
        expr=model.u[2] <= model.u[1] - 1 + 3 * (1 - model.x[2, 1])
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}