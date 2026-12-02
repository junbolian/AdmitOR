import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    N = [0, 1, 2, 3, 4, 5]
    arcs = [(i, j) for i in N for j in N if i != j]
    model.x = pyo.Var(arcs, within=pyo.Binary)
    model.u = pyo.Var(N, within=pyo.Reals)
    L = params["position_bound_lower"]
    U = params["position_bound_upper"]
    for i in N:
        model.u[i].setlb(L)
        model.u[i].setub(U)
    model.u[0].fix(params["city0_position"])
    model.obj = pyo.Objective(
        expr=sum(params[f"cost_{i}_{j}"] * model.x[i, j] for (i, j) in arcs),
        sense=pyo.minimize,
    )
    def out_degree(mod, i):
        return sum(mod.x[i, j] for j in N if j != i) == 1
    model.out_degree = pyo.Constraint(N, rule=out_degree)
    def in_degree(mod, j):
        return sum(mod.x[i, j] for i in N if i != j) == 1
    model.in_degree = pyo.Constraint(N, rule=in_degree)
    M = U - L + 1
    nz = [k for k in N if k != 0]
    def mtz(mod, i, j):
        return mod.u[i] - mod.u[j] + M * mod.x[i, j] <= M - 1
    mtz_idx = [(i, j) for i in N for j in nz if i != j]
    model.mtz_con = pyo.Constraint(mtz_idx, rule=mtz)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}