import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3]
    pairs = [(i, j) for i in nodes for j in nodes if i != j]
    weight_key = {
        (0, 1): "weights_01",
        (0, 2): "weights_02",
        (0, 3): "weights_03",
        (1, 0): "weights_10",
        (1, 2): "weights_12",
        (1, 3): "weights_13",
        (2, 0): "weights_20",
        (2, 1): "weights_21",
        (2, 3): "weights_23",
        (3, 0): "weights_30",
        (3, 1): "weights_31",
        (3, 2): "weights_32",
    }
    model.x = pyo.Var(nodes, domain=pyo.Binary)
    model.z = pyo.Var(pairs, domain=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(params[weight_key[p]] * model.z[p] for p in pairs),
        sense=pyo.maximize,
    )
    model.facility_count = pyo.Constraint(
        expr=sum(model.x[i] for i in nodes) == params["facilities_to_select"]
    )

    def z_le_xi(mod, i, j):
        return mod.z[i, j] <= mod.x[i]

    def z_le_xj(mod, i, j):
        return mod.z[i, j] <= mod.x[j]

    def z_ge_both(mod, i, j):
        return mod.z[i, j] >= mod.x[i] + mod.x[j] - 1

    model.z_le_xi = pyo.Constraint(pairs, rule=z_le_xi)
    model.z_le_xj = pyo.Constraint(pairs, rule=z_le_xj)
    model.z_ge_both = pyo.Constraint(pairs, rule=z_ge_both)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}