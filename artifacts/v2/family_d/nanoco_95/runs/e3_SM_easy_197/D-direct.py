import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supplier_pref = params["supplier_pref_positions"]
    plant_pref = params["plant_pref_positions"]
    n = 7
    S = range(n)
    P = range(n)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(S, P, within=pyo.Binary)
    model.obj = pyo.Objective(
        expr=sum(
            model.x[i, j] * (supplier_pref[i][j] + plant_pref[j][i])
            for i in S for j in P
        ),
        sense=pyo.minimize,
    )

    def one_supplier(m, i):
        return sum(m.x[i, j] for j in P) == 1

    model.assign_supplier = pyo.Constraint(S, rule=one_supplier)

    def one_plant(m, j):
        return sum(m.x[i, j] for i in S) == 1

    model.assign_plant = pyo.Constraint(P, rule=one_plant)

    def no_block(m, i, j):
        rank_ij = supplier_pref[i][j]
        better_for_supplier = sum(
            m.x[i, k] for k in P if supplier_pref[i][k] < rank_ij
        )
        rank_ji = plant_pref[j][i]
        better_for_plant = sum(
            m.x[k, j] for k in S if plant_pref[j][k] < rank_ji
        )
        return m.x[i, j] + better_for_supplier + better_for_plant >= 1

    model.stable = pyo.Constraint(S, P, rule=no_block)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}