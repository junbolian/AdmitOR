import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_substances = params["num_substances"]
    num_incompatibility_edges = params["num_incompatibility_edges"]
    edge_list = params["edge_list"]

    model = pyo.ConcreteModel()
    substances = range(num_substances)
    sections = range(num_substances)

    model.x = pyo.Var(substances, sections, domain=pyo.Binary)
    model.y = pyo.Var(sections, domain=pyo.Binary)

    model.obj = pyo.Objective(expr=sum(model.y[k] for k in sections), sense=pyo.minimize)

    def assign_rule(mod, i):
        return sum(mod.x[i, k] for k in sections) == 1
    model.assign = pyo.Constraint(substances, rule=assign_rule)

    def conflict_rule(mod, e, k):
        i, j = edge_list[e]
        return mod.x[i, k] + mod.x[j, k] <= 1
    model.conflict = pyo.Constraint(range(num_incompatibility_edges), sections, rule=conflict_rule)

    def use_rule(mod, i, k):
        return mod.x[i, k] <= mod.y[k]
    model.use = pyo.Constraint(substances, sections, rule=use_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}