import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    model.cities = pyo.Set(initialize=[0, 1, 2, 3])
    model.products = pyo.Set(initialize=[0, 1])
    model.arcs = pyo.Set(
        initialize=[(i, j) for i in model.cities for j in model.cities if i != j],
        dimen=2,
    )

    cap = {}
    for i in model.cities:
        for j in model.cities:
            if i != j:
                cap[(i, j, 0)] = params[f"product0_capacity_{i}{j}"]
                cap[(i, j, 1)] = params[f"product1_capacity_{i}{j}"]

    net = {}
    for c in model.cities:
        for p in model.products:
            net[(c, p)] = params[f"net_flow_{c}_product{p}"]

    model.x = pyo.Var(model.arcs, model.products, domain=pyo.NonNegativeReals)

    tc = params["transport_cost"]
    model.obj = pyo.Objective(
        expr=tc * sum(model.x[i, j, p] for (i, j) in model.arcs for p in model.products),
        sense=pyo.minimize,
    )

    jc = params["joint_capacity"]

    def joint_rule(mod, i, j):
        return sum(mod.x[i, j, p] for p in mod.products) <= jc

    model.joint = pyo.Constraint(model.arcs, rule=joint_rule)

    def pcap_rule(mod, i, j, p):
        return mod.x[i, j, p] <= cap[(i, j, p)]

    model.pcap = pyo.Constraint(model.arcs, model.products, rule=pcap_rule)

    def balance_rule(mod, c, p):
        outflow = sum(mod.x[c, j, p] for j in mod.cities if j != c)
        inflow = sum(mod.x[i, c, p] for i in mod.cities if i != c)
        return outflow - inflow == net[(c, p)]

    model.balance = pyo.Constraint(model.cities, model.products, rule=balance_rule)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "failed"}