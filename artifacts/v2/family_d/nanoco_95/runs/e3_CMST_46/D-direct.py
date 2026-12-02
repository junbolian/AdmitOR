import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    port_limit = params["port_limit"]
    cost = params["cost_matrix"]
    nodes = range(16)
    customers = range(1, 16)
    model = pyo.ConcreteModel()
    model.arcs = pyo.Set(initialize=[(i, j) for i in nodes for j in nodes if i != j], dimen=2)
    model.y = pyo.Var(model.arcs, domain=pyo.Binary)
    model.f = pyo.Var(model.arcs, domain=pyo.NonNegativeReals)

    def obj_rule(mod):
        return sum(cost[i][j] * mod.y[i, j] for (i, j) in mod.arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    def one_parent_rule(mod, j):
        return sum(mod.y[i, j] for i in nodes if i != j) == 1
    model.one_parent = pyo.Constraint(customers, rule=one_parent_rule)

    def no_into_root_rule(mod, i):
        return mod.y[i, 0] == 0
    model.no_into_root = pyo.Constraint(customers, rule=no_into_root_rule)

    def flow_root_rule(mod):
        return sum(mod.f[0, j] for j in customers) - sum(mod.f[i, 0] for i in customers) == 15
    model.flow_root = pyo.Constraint(rule=flow_root_rule)

    def flow_cust_rule(mod, k):
        inflow = sum(mod.f[i, k] for i in nodes if i != k)
        outflow = sum(mod.f[k, j] for j in nodes if j != k)
        return inflow - outflow == 1
    model.flow_cust = pyo.Constraint(customers, rule=flow_cust_rule)

    def cap_rule(mod, i, j):
        return mod.f[i, j] <= port_limit * mod.y[i, j]
    model.cap = pyo.Constraint(model.arcs, rule=cap_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}