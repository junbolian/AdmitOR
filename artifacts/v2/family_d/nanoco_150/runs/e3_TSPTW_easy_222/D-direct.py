import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    num_nodes = params["num_nodes"]
    coords = params["coords"]
    dist = params["distance_matrix"]
    tw = params["time_windows"]
    service = params["service_times"]
    horizon = params["horizon"]

    model = pyo.ConcreteModel()
    N = range(num_nodes)
    C = range(1, num_nodes)

    model.x = pyo.Var(N, N, domain=pyo.Binary)

    def no_loop_rule(mod, i):
        return mod.x[i, i] == 0
    model.no_loop = pyo.Constraint(N, rule=no_loop_rule)

    def out_rule(mod, i):
        return sum(mod.x[i, j] for j in N) == 1
    model.out_degree = pyo.Constraint(N, rule=out_rule)

    def in_rule(mod, j):
        return sum(mod.x[i, j] for i in N) == 1
    model.in_degree = pyo.Constraint(N, rule=in_rule)

    model.t = pyo.Var(C, domain=pyo.NonNegativeReals)
    model.ret_time = pyo.Var(domain=pyo.NonNegativeReals)

    def t_lb_rule(mod, i):
        return mod.t[i] >= tw[i][0]
    model.t_lb = pyo.Constraint(C, rule=t_lb_rule)

    def t_ub_rule(mod, i):
        return mod.t[i] <= tw[i][1]
    model.t_ub = pyo.Constraint(C, rule=t_ub_rule)

    model.ret_lb = pyo.Constraint(expr=model.ret_time >= tw[0][0])
    model.ret_ub = pyo.Constraint(expr=model.ret_time <= min(tw[0][1], horizon))

    max_dist = max(dist[i][j] for i in N for j in N)
    max_serv = max(service)
    max_tw = max(tw[i][1] for i in N)
    min_tw = min(tw[i][0] for i in N)
    bigM = max_tw + max_serv + max_dist - min_tw + 1

    def depot_to_c_rule(mod, j):
        return mod.t[j] >= service[0] + dist[0][j] - bigM * (1 - mod.x[0, j])
    model.depot_to_c = pyo.Constraint(C, rule=depot_to_c_rule)

    def c_to_c_rule(mod, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mod.t[j] >= mod.t[i] + service[i] + dist[i][j] - bigM * (1 - mod.x[i, j])
    model.c_to_c = pyo.Constraint(C, C, rule=c_to_c_rule)

    def c_to_depot_rule(mod, i):
        return mod.ret_time >= mod.t[i] + service[i] + dist[i][0] - bigM * (1 - mod.x[i, 0])
    model.c_to_depot = pyo.Constraint(C, rule=c_to_depot_rule)

    def obj_rule(mod):
        return sum(dist[i][j] * mod.x[i, j] for i in N for j in N)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}