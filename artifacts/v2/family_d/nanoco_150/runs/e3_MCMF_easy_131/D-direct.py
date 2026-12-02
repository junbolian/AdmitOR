import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    capacities = params["capacities"]
    unit_costs = params["unit_costs"]
    node_coords_x = params["node_coords_x"]
    node_coords_y = params["node_coords_y"]
    arcs = [(0,1),(1,2),(1,7),(2,3),(2,6),(3,4),(3,8),(3,9),(4,5),(4,8),(5,6),(6,7),(7,8),(7,9),(8,9)]
    A = range(15)
    inter = range(1, 9)

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(A, domain=pyo.NonNegativeReals)

    def cap_rule(m, a):
        return m.flow[a] <= capacities[a]
    model.capacity = pyo.Constraint(A, rule=cap_rule)

    def bal_rule(m, n):
        inflow = sum(m.flow[a] for a in A if arcs[a][1] == n)
        outflow = sum(m.flow[a] for a in A if arcs[a][0] == n)
        return inflow == outflow
    model.conservation = pyo.Constraint(inter, rule=bal_rule)

    def flow_rule(m):
        return sum(m.flow[a] for a in A if arcs[a][0] == 0)
    model.obj = pyo.Objective(rule=flow_rule, sense=pyo.maximize)

    Highs().solve(model)
    try:
        max_flow = float(pyo.value(model.obj))
    except:
        return {"objective": None, "status": "infeasible"}

    model = pyo.ConcreteModel()
    model.flow = pyo.Var(A, domain=pyo.NonNegativeReals)

    def cap_rule2(m, a):
        return m.flow[a] <= capacities[a]
    model.capacity = pyo.Constraint(A, rule=cap_rule2)

    def bal_rule2(m, n):
        inflow = sum(m.flow[a] for a in A if arcs[a][1] == n)
        outflow = sum(m.flow[a] for a in A if arcs[a][0] == n)
        return inflow == outflow
    model.conservation = pyo.Constraint(inter, rule=bal_rule2)

    model.deliver = pyo.Constraint(expr=sum(model.flow[a] for a in A if arcs[a][0] == 0) == max_flow)

    def cost_rule(m):
        return sum(unit_costs[a] * m.flow[a] for a in A)
    model.obj = pyo.Objective(rule=cost_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}