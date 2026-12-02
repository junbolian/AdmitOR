import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    n = 5
    I = range(n)
    J = range(n)
    pref_I = [
        [0, 2, 3, 1, 4],
        [1, 4, 2, 0, 3],
        [3, 1, 0, 4, 2],
        [0, 4, 2, 1, 3],
        [2, 0, 1, 3, 4],
    ]
    pref_J = [
        [4, 1, 3, 2, 0],
        [0, 3, 1, 2, 4],
        [3, 1, 2, 0, 4],
        [2, 1, 4, 0, 3],
        [1, 4, 0, 3, 2],
    ]
    rank_I = [[0] * n for _ in range(n)]
    for i in I:
        for pos, j in enumerate(pref_I[i]):
            rank_I[i][j] = pos
    rank_J = [[0] * n for _ in range(n)]
    for j in J:
        for pos, i in enumerate(pref_J[j]):
            rank_J[j][i] = pos

    model.x = pyo.Var(I, J, domain=pyo.Binary)

    def assign_i_rule(mdl, i):
        return sum(mdl.x[i, j] for j in J) == 1
    model.assign_i = pyo.Constraint(I, rule=assign_i_rule)

    def assign_j_rule(mdl, j):
        return sum(mdl.x[i, j] for i in I) == 1
    model.assign_j = pyo.Constraint(J, rule=assign_j_rule)

    def stability_rule(mdl, i, j):
        better_i = sum(mdl.x[i, k] for k in J if rank_I[i][k] < rank_I[i][j])
        better_j = sum(mdl.x[l, j] for l in I if rank_J[j][l] < rank_J[j][i])
        return better_i + better_j + mdl.x[i, j] >= 1
    model.stability = pyo.Constraint(I, J, rule=stability_rule)

    def obj_rule(mdl):
        return sum((rank_I[i][j] + rank_J[j][i]) * mdl.x[i, j] for i in I for j in J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}