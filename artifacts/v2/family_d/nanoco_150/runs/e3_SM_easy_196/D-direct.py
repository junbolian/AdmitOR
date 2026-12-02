import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    arch_rankings = params["architect_rankings"]
    eng_rankings = params["engineer_rankings"]
    w_arch = params["friction_cost_architect_rank_weight"]
    w_eng = params["friction_cost_engineer_rank_weight"]
    n = len(arch_rankings)
    architects = range(n)
    engineers = range(n)
    ra = [[0] * n for _ in architects]
    for a in architects:
        for pos, e in enumerate(arch_rankings[a]):
            ra[a][e] = pos
    re = [[0] * n for _ in engineers]
    for e in engineers:
        for pos, a in enumerate(eng_rankings[e]):
            re[e][a] = pos
    model = pyo.ConcreteModel()
    model.x = pyo.Var(architects, engineers, domain=pyo.Binary)
    def arch_match(mdl, a):
        return sum(mdl.x[a, e] for e in engineers) == 1
    model.arch_con = pyo.Constraint(architects, rule=arch_match)
    def eng_match(mdl, e):
        return sum(mdl.x[a, e] for a in architects) == 1
    model.eng_con = pyo.Constraint(engineers, rule=eng_match)
    def stability_rule(mdl, a, e):
        better_a = sum(mdl.x[a, ep] for ep in engineers if ra[a][ep] < ra[a][e])
        better_e = sum(mdl.x[ap, e] for ap in architects if re[e][ap] < re[e][a])
        return better_a + better_e + mdl.x[a, e] >= 1
    model.stab = pyo.Constraint(architects, engineers, rule=stability_rule)
    model.obj = pyo.Objective(
        expr=sum(
            model.x[a, e] * (w_arch * ra[a][e] + w_eng * re[e][a])
            for a in architects for e in engineers
        ),
        sense=pyo.minimize,
    )
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}