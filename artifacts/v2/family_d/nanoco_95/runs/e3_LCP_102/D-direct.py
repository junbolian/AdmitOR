import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    n_zones = params["num_warehouse_zones"]
    n_pairs = params["num_incompatibility_pairs"]
    pairs = params["incompatibility_pairs"]
    allowed = [params[f"zone_{z}_allowed_types"] for z in range(n_zones)]
    all_types = sorted({t for zone_types in allowed for t in zone_types})

    model = pyo.ConcreteModel()
    model.Z = pyo.RangeSet(0, n_zones - 1)
    model.T = pyo.Set(initialize=all_types)
    model.x = pyo.Var(model.Z, model.T, domain=pyo.Binary)
    model.max_type = pyo.Var(domain=pyo.Reals)

    def disallowed_rule(m, z, t):
        if t not in allowed[z]:
            return m.x[z, t] == 0
        return pyo.Constraint.Skip
    model.disallowed = pyo.Constraint(model.Z, model.T, rule=disallowed_rule)

    def assign_rule(m, z):
        return sum(m.x[z, t] for t in m.T) == 1
    model.assign = pyo.Constraint(model.Z, rule=assign_rule)

    def conflict_rule(m, p, t):
        i = pairs[p][0]
        j = pairs[p][1]
        return m.x[i, t] + m.x[j, t] <= 1
    model.conflict = pyo.Constraint(range(n_pairs), model.T, rule=conflict_rule)

    def max_rule(m, z, t):
        return m.max_type >= t * m.x[z, t]
    model.max_bound = pyo.Constraint(model.Z, model.T, rule=max_rule)

    model.obj = pyo.Objective(expr=model.max_type, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}