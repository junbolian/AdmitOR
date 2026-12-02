import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    labor_limit_S1 = params["labor_limit_S1"]
    labor_limit_S2 = params["labor_limit_S2"]
    labor_limit_S3 = params["labor_limit_S3"]
    labor_req = params["labor_req"]
    bid_price = params["bid_price"]
    num_subcontractors = params["num_subcontractors"]
    num_phases = params["num_phases"]

    labor_limits = [labor_limit_S1, labor_limit_S2, labor_limit_S3]

    model = pyo.ConcreteModel()
    model.S = pyo.RangeSet(0, num_subcontractors - 1)
    model.P = pyo.RangeSet(0, num_phases - 1)
    model.x = pyo.Var(model.S, model.P, domain=pyo.Binary)

    def obj_rule(mdl):
        return sum(bid_price[s][p] * mdl.x[s, p] for s in mdl.S for p in mdl.P)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def assign_rule(mdl, p):
        return sum(mdl.x[s, p] for s in mdl.S) == 1
    model.assign_con = pyo.Constraint(model.P, rule=assign_rule)

    def labor_rule(mdl, s):
        return sum(labor_req[s][p] * mdl.x[s, p] for p in mdl.P) <= labor_limits[s]
    model.labor_con = pyo.Constraint(model.S, rule=labor_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "infeasible"}
    return {"objective": obj_val, "status": "optimal"}