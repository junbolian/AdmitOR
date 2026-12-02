import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    stock_length = params["stock_length"]
    segment_lengths = params["segment_lengths"]
    demands = params["demands"]
    n_types = len(segment_lengths)
    max_reels = sum(demands)
    model = pyo.ConcreteModel()
    model.I = pyo.RangeSet(0, n_types - 1)
    model.R = pyo.RangeSet(0, max_reels - 1)
    model.y = pyo.Var(model.R, model.I, domain=pyo.NonNegativeIntegers)
    model.use = pyo.Var(model.R, domain=pyo.Binary)

    def demand_con(mod, i):
        return sum(mod.y[r, i] for r in mod.R) == demands[i]

    model.demand_con = pyo.Constraint(model.I, rule=demand_con)

    def capacity_con(mod, r):
        return sum(segment_lengths[i] * mod.y[r, i] for i in mod.I) <= stock_length * mod.use[r]

    model.capacity_con = pyo.Constraint(model.R, rule=capacity_con)
    model.obj = pyo.Objective(expr=sum(model.use[r] for r in model.R), sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}