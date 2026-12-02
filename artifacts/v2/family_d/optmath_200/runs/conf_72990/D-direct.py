import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    assets = range(8)
    model.weights = pyo.Var(assets, bounds=(0, params["max_weight"]))
    model.portfolio_risk = pyo.Var(within=pyo.NonNegativeReals)
    model.budget_con = pyo.Constraint(
        expr=sum(model.weights[i] for i in assets) == params["budget"]
    )
    model.return_con = pyo.Constraint(
        expr=sum(model.weights[i] * params["expected_returns"][i] for i in assets) >= params["min_return"]
    )
    # Unit variances and zero covariances (no covariance data supplied)
    model.risk_con = pyo.Constraint(
        expr=model.portfolio_risk >= sum(model.weights[i] * model.weights[i] for i in assets)
    )
    model.obj = pyo.Objective(expr=model.portfolio_risk, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}