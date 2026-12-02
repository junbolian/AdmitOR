import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_cells = params["num_cells"]
    num_links = params["num_links"]
    interference_links = params["interference_links"]
    frequency_pools = params["frequency_pools"]
    num_frequency_bands = params["num_frequency_bands"]

    model = pyo.ConcreteModel()
    model.cells = pyo.Set(initialize=range(num_cells))

    pools = [list(set(frequency_pools[c])) for c in range(num_cells)]
    allowed = [(c, f) for c in range(num_cells) for f in pools[c]]
    model.allowed = pyo.Set(initialize=allowed, dimen=2)

    model.x = pyo.Var(model.allowed, domain=pyo.Binary)
    model.max_band = pyo.Var(domain=pyo.NonNegativeReals, bounds=(0, num_frequency_bands))

    def max_rule(mod, c, f):
        return mod.max_band >= f * mod.x[c, f]
    model.max_def = pyo.Constraint(model.allowed, rule=max_rule)

    model.obj = pyo.Objective(expr=model.max_band, sense=pyo.minimize)

    def one_rule(mod, c):
        return sum(mod.x[c, f] for f in pools[c]) == 1
    model.exactly_one = pyo.Constraint(model.cells, rule=one_rule)

    conflicts = []
    for k in range(num_links):
        i = interference_links[k][0]
        j = interference_links[k][1]
        for f in set(pools[i]) & set(pools[j]):
            conflicts.append((i, j, f))
    model.conflicts = pyo.Set(initialize=conflicts, dimen=3)

    def differ_rule(mod, i, j, f):
        return mod.x[i, f] + mod.x[j, f] <= 1
    model.no_same = pyo.Constraint(model.conflicts, rule=differ_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}