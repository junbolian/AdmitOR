import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    bolt_length = params["bolt_length"]
    strip_lengths = params["strip_lengths"]
    demands = params["demands"]
    n_types = len(strip_lengths)
    num_bolts_ub = max(0, int(sum(demands)))
    model = pyo.ConcreteModel()
    model.bolts = pyo.Set(initialize=range(num_bolts_ub))
    model.types = pyo.Set(initialize=range(n_types))
    model.x = pyo.Var(model.bolts, model.types, domain=pyo.NonNegativeIntegers)
    model.y = pyo.Var(model.bolts, domain=pyo.Binary)

    def demand_con(mod, i):
        return sum(mod.x[b, i] for b in mod.bolts) >= demands[i]
    model.demand_con = pyo.Constraint(model.types, rule=demand_con)

    def length_con(mod, b):
        return sum(strip_lengths[i] * mod.x[b, i] for i in mod.types) <= bolt_length * mod.y[b]
    model.length_con = pyo.Constraint(model.bolts, rule=length_con)

    def obj_rule(mod):
        return sum(mod.y[b] for b in mod.bolts)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}