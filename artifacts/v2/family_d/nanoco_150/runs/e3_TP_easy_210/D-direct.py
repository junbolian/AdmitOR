import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    supply = params["supply"]
    demand = params["demand"]
    cost = params["cost"]
    capacity = params["capacity"]

    sources = [0, 1, 2]
    sinks = [3, 4, 5, 6]
    arcs = [(i, j) for i in sources for j in sinks]

    model = pyo.ConcreteModel()
    model.x = pyo.Var(arcs, domain=pyo.NonNegativeReals)

    def obj_rule(m):
        return sum(cost[k] * m.x[arcs[k]] for k in range(len(arcs)))
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def supply_rule(m, i):
        return sum(m.x[i, j] for j in sinks) == supply[i]
    model.supply_con = pyo.Constraint(sources, rule=supply_rule)

    def demand_rule(m, j):
        return sum(m.x[i, j] for i in sources) == demand[j - 3]
    model.demand_con = pyo.Constraint(sinks, rule=demand_rule)

    def cap_rule(m, k):
        return m.x[arcs[k]] <= capacity[k]
    model.cap_con = pyo.Constraint(range(len(arcs)), rule=cap_rule)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}