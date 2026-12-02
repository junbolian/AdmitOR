import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    companies = [0, 1, 2]
    products = [0, 1]
    regions = [0, 1, 2, 3, 4]

    demand = {}
    for p in products:
        for r in regions:
            demand[p, r] = params[f"demand_product{p}_region{r}"]

    profit = {}
    for c in companies:
        for p in products:
            for r in regions:
                profit[c, p, r] = params[f"profit_company{c}_product{p}_region{r}"]

    model.x = pyo.Var(companies, products, regions, domain=pyo.NonNegativeReals)

    def demand_rule(mdl, p, r):
        return sum(mdl.x[c, p, r] for c in companies) == demand[p, r]

    model.demand_con = pyo.Constraint(products, regions, rule=demand_rule)

    def obj_rule(mdl):
        return sum(
            profit[c, p, r] * mdl.x[c, p, r]
            for c in companies
            for p in products
            for r in regions
        )

    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.maximize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
    except Exception:
        return {"objective": None, "status": "failed"}
    return {"objective": obj_val, "status": "optimal"}