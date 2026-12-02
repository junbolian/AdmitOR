import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    products = [1, 2, 3]
    schools = [1, 2, 3, 4]
    profit = {
        (1, 1): params["profit_p1_s1"],
        (2, 1): params["profit_p2_s1"],
        (3, 1): params["profit_p3_s1"],
        (1, 2): params["profit_p1_s2"],
        (2, 2): params["profit_p2_s2"],
        (3, 2): params["profit_p3_s2"],
        (1, 3): params["profit_p1_s3"],
        (2, 3): params["profit_p2_s3"],
        (3, 3): params["profit_p3_s3"],
        (1, 4): params["profit_p1_s4"],
        (2, 4): params["profit_p2_s4"],
        (3, 4): params["profit_p3_s4"],
    }
    demand = {
        (1, 1): params["demand_p1_s1"],
        (2, 1): params["demand_p2_s1"],
        (3, 1): params["demand_p3_s1"],
        (1, 2): params["demand_p1_s2"],
        (2, 2): params["demand_p2_s2"],
        (3, 2): params["demand_p3_s2"],
        (1, 3): params["demand_p1_s3"],
        (2, 3): params["demand_p2_s3"],
        (3, 3): params["demand_p3_s3"],
        (1, 4): params["demand_p1_s4"],
        (2, 4): params["demand_p2_s4"],
        (3, 4): params["demand_p3_s4"],
    }
    model.x = pyo.Var(products, schools, domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(
        expr=sum(profit[p, s] * model.x[p, s] for p in products for s in schools),
        sense=pyo.maximize,
    )
    def demand_rule(mdl, p, s):
        return mdl.x[p, s] == demand[p, s]
    model.demand_con = pyo.Constraint(products, schools, rule=demand_rule)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}