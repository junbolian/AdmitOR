import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    I = range(5)
    J = range(6)
    model.x = pyo.Var(I, J, domain=pyo.NonNegativeReals)
    model.y = pyo.Var(I, J, domain=pyo.Binary)

    def obj_rule(mod):
        return sum(params["cost"][i][j] * mod.x[i, j] for i in I for j in J)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def cap_rule(mod, i):
        return sum(mod.x[i, j] for j in J) <= params["capacity"][i]
    model.cap = pyo.Constraint(I, rule=cap_rule)

    def dem_rule(mod, j):
        return sum(mod.x[i, j] for i in I) >= params["demand"][j]
    model.dem = pyo.Constraint(J, rule=dem_rule)

    def min_cont_rule(mod, j):
        return sum(mod.y[i, j] for i in I) >= params["min_contributors"][j]
    model.min_cont = pyo.Constraint(J, rule=min_cont_rule)

    def link_lb_rule(mod, i, j):
        return mod.x[i, j] >= params["min_delivery"][i] * mod.y[i, j]
    model.link_lb = pyo.Constraint(I, J, rule=link_lb_rule)

    def link_ub_rule(mod, i, j):
        return mod.x[i, j] <= params["capacity"][i] * mod.y[i, j]
    model.link_ub = pyo.Constraint(I, J, rule=link_ub_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}