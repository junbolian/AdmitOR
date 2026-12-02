import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    lab_preferences = params["lab_preferences"]
    site_preferences = params["site_preferences"]
    rank_index_min = params["rank_index_min"]
    rank_index_max = params["rank_index_max"]
    num_labs = params["num_labs"]
    num_sites = params["num_sites"]

    labs = range(num_labs)
    sites = range(num_sites)

    lab_rank = [[0] * num_sites for _ in labs]
    for l in labs:
        for r, s in enumerate(lab_preferences[l]):
            lab_rank[l][s] = r

    site_rank = [[0] * num_labs for _ in sites]
    for s in sites:
        for r, l in enumerate(site_preferences[s]):
            site_rank[s][l] = r

    model = pyo.ConcreteModel()
    model.L = pyo.Set(initialize=list(labs))
    model.S = pyo.Set(initialize=list(sites))
    model.x = pyo.Var(model.L, model.S, domain=pyo.Binary)

    def obj_rule(m):
        return sum(
            m.x[l, s] * (lab_rank[l][s] + site_rank[s][l])
            for l in m.L for s in m.S
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def lab_assign(m, l):
        return sum(m.x[l, s] for s in m.S) == 1
    model.lab_assign = pyo.Constraint(model.L, rule=lab_assign)

    def site_assign(m, s):
        return sum(m.x[l, s] for l in m.L) == 1
    model.site_assign = pyo.Constraint(model.S, rule=site_assign)

    def stability(m, l, s):
        sum_lab = sum(
            m.x[l, sp]
            for sp in m.S
            if lab_rank[l][sp] <= lab_rank[l][s]
        )
        sum_site = sum(
            m.x[lp, s]
            for lp in m.L
            if site_rank[s][lp] <= site_rank[s][l]
        )
        return sum_lab + sum_site >= 1
    model.stability = pyo.Constraint(model.L, model.S, rule=stability)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except ValueError:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}