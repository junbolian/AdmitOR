import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    N = 5
    for s in range(N):
        params[f"coord_x{s}"]
        params[f"coord_y{s}"]

    def get_param(prefix, p, q):
        if p == q:
            return 0.0
        a, b = (p, q) if p < q else (q, p)
        return params[f"{prefix}_{a}{b}"]

    divisions = list(range(N))
    sites = list(range(N))
    div_pairs = [(i, k) for i in divisions for k in divisions if i < k]

    model = pyo.ConcreteModel()
    model.pair_set = pyo.Set(initialize=div_pairs, dimen=2)
    model.site_set = pyo.Set(initialize=sites)

    model.x = pyo.Var(divisions, sites, within=pyo.Binary)
    model.y = pyo.Var(model.pair_set, model.site_set, model.site_set, within=pyo.NonNegativeReals)

    def div_rule(mdl, i):
        return sum(mdl.x[i, j] for j in sites) == 1
    model.div_assign = pyo.Constraint(divisions, rule=div_rule)

    def site_rule(mdl, j):
        return sum(mdl.x[i, j] for i in divisions) == 1
    model.site_assign = pyo.Constraint(sites, rule=site_rule)

    def y_ub1_rule(mdl, i, k, j, l):
        return mdl.y[i, k, j, l] <= mdl.x[i, j]
    model.y_ub1 = pyo.Constraint(model.pair_set, model.site_set, model.site_set, rule=y_ub1_rule)

    def y_ub2_rule(mdl, i, k, j, l):
        return mdl.y[i, k, j, l] <= mdl.x[k, l]
    model.y_ub2 = pyo.Constraint(model.pair_set, model.site_set, model.site_set, rule=y_ub2_rule)

    def y_lb_rule(mdl, i, k, j, l):
        return mdl.y[i, k, j, l] >= mdl.x[i, j] + mdl.x[k, l] - 1
    model.y_lb = pyo.Constraint(model.pair_set, model.site_set, model.site_set, rule=y_lb_rule)

    def obj_rule(mdl):
        return sum(
            get_param("flow", i, k) * get_param("dist", j, l) * mdl.y[i, k, j, l]
            for i, k in div_pairs
            for j in sites
            for l in sites
        )
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}