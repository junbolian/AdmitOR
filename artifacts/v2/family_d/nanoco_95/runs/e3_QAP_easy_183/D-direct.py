import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    flow = params["flow"]
    distance = params["distance"]
    x_coords = params["x_coords"]
    y_coords = params["y_coords"]
    n_departments = int(params["n_departments"])
    n_zones = int(params["n_zones"])
    _ = (x_coords, y_coords)

    depts = list(range(n_departments))
    zones = list(range(n_zones))
    pairs = [(d1, d2) for d1 in depts for d2 in depts if d1 < d2]
    pair_ids = list(range(len(pairs)))

    model = pyo.ConcreteModel()
    model.assign = pyo.Var(depts, zones, domain=pyo.Binary)

    def dept_rule(mdl, d):
        return sum(mdl.assign[d, z] for z in zones) == 1
    model.dept_assign = pyo.Constraint(depts, rule=dept_rule)

    def zone_rule(mdl, z):
        return sum(mdl.assign[d, z] for d in depts) == 1
    model.zone_assign = pyo.Constraint(zones, rule=zone_rule)

    model.prod = pyo.Var(pair_ids, zones, zones, domain=pyo.NonNegativeReals)

    def prod_c1_rule(mdl, p, z1, z2):
        d1, d2 = pairs[p]
        return mdl.prod[p, z1, z2] <= mdl.assign[d1, z1]
    model.prod_c1 = pyo.Constraint(pair_ids, zones, zones, rule=prod_c1_rule)

    def prod_c2_rule(mdl, p, z1, z2):
        d1, d2 = pairs[p]
        return mdl.prod[p, z1, z2] <= mdl.assign[d2, z2]
    model.prod_c2 = pyo.Constraint(pair_ids, zones, zones, rule=prod_c2_rule)

    def prod_c3_rule(mdl, p, z1, z2):
        d1, d2 = pairs[p]
        return mdl.prod[p, z1, z2] >= mdl.assign[d1, z1] + mdl.assign[d2, z2] - 1
    model.prod_c3 = pyo.Constraint(pair_ids, zones, zones, rule=prod_c3_rule)

    def obj_rule(mdl):
        expr = 0
        for p in pair_ids:
            d1, d2 = pairs[p]
            for z1 in zones:
                for z2 in zones:
                    expr += flow[d1][d2] * distance[z1][z2] * mdl.prod[p, z1, z2]
        return expr
    model.objective = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}