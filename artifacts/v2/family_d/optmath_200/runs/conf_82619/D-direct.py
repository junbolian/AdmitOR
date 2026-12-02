import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3]
    model.x = pyo.Var(nodes, domain=pyo.Binary)
    pair_list = [(i, j) for i in nodes for j in nodes if i != j]
    model.y = pyo.Var(pair_list, domain=pyo.Binary)
    dmap = {
        (0, 1): params["d01"],
        (0, 2): params["d02"],
        (0, 3): params["d03"],
        (1, 0): params["d10"],
        (1, 2): params["d12"],
        (1, 3): params["d13"],
        (2, 0): params["d20"],
        (2, 1): params["d21"],
        (2, 3): params["d23"],
        (3, 0): params["d30"],
        (3, 1): params["d31"],
        (3, 2): params["d32"],
    }
    model.obj = pyo.Objective(
        expr=sum(dmap[p] * model.y[p] for p in pair_list),
        sense=pyo.maximize,
    )
    model.exactly_three = pyo.Constraint(expr=sum(model.x[n] for n in nodes) == 3)
    model.linking = pyo.ConstraintList()
    for i, j in pair_list:
        model.linking.add(model.y[i, j] <= model.x[i])
        model.linking.add(model.y[i, j] <= model.x[j])
        model.linking.add(model.y[i, j] >= model.x[i] + model.x[j] - 1)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}