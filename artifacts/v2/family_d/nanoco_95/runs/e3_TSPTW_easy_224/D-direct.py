import math
import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    N = list(range(8))
    customers = list(range(1, 8))

    vx = params["vault_depot_x"]
    vy = params["vault_depot_y"]
    ax = params["atm_x"]
    ay = params["atm_y"]
    pos_x = [vx] + list(ax)
    pos_y = [vy] + list(ay)

    dist = [[0.0] * 8 for _ in range(8)]
    for i in N:
        for j in N:
            if i != j:
                dx = pos_x[i] - pos_x[j]
                dy = pos_y[i] - pos_y[j]
                dist[i][j] = math.sqrt(dx * dx + dy * dy)

    T = [[0.0] * 8 for _ in range(8)]
    vtimes = params["vault_to_atm_times"]
    for k, tt in enumerate(vtimes):
        T[0][k + 1] = tt
        T[k + 1][0] = tt
    a1times = params["atm1_to_atm_times"]
    for k, tt in enumerate(a1times):
        T[1][k + 2] = tt
        T[k + 2][1] = tt
    a2times = params["atm2_to_atm_times"]
    for k, tt in enumerate(a2times):
        T[2][k + 3] = tt
        T[k + 3][2] = tt
    a3times = params["atm3_to_atm_times"]
    for k, tt in enumerate(a3times):
        T[3][k + 4] = tt
        T[k + 4][3] = tt
    a4times = params["atm4_to_atm_times"]
    for k, tt in enumerate(a4times):
        T[4][k + 5] = tt
        T[k + 5][4] = tt
    a5times = params["atm5_to_atm_times"]
    for k, tt in enumerate(a5times):
        T[5][k + 6] = tt
        T[k + 6][5] = tt
    t67 = params["atm6_to_atm7_time"]
    T[6][7] = t67
    T[7][6] = t67

    a = [0] * 8
    b = [0] * 8
    a[0] = params["vault_time_window_start"]
    b[0] = params["vault_time_window_end"]
    a[1] = params["atm1_time_window_start"]
    b[1] = params["atm1_time_window_end"]
    a[2] = params["atm2_time_window_start"]
    b[2] = params["atm2_time_window_end"]
    a[3] = params["atm3_time_window_start"]
    b[3] = params["atm3_time_window_end"]
    a[4] = params["atm4_time_window_start"]
    b[4] = params["atm4_time_window_end"]
    a[5] = params["atm5_time_window_start"]
    b[5] = params["atm5_time_window_end"]
    a[6] = params["atm6_time_window_start"]
    b[6] = params["atm6_time_window_end"]
    a[7] = params["atm7_time_window_start"]
    b[7] = params["atm7_time_window_end"]
    service = params["service_time"]
    H = params["horizon"]

    max_t = max(T[i][j] for i in N for j in N)
    M = H + max_t + service + 1

    arcs = [(i, j) for i in N for j in N if i != j]
    model.x = pyo.Var(arcs, domain=pyo.Binary)
    model.tau = pyo.Var(customers, domain=pyo.NonNegativeReals)
    model.start = pyo.Var(domain=pyo.NonNegativeReals, bounds=(a[0], b[0]))

    def obj_rule(mod):
        return sum(dist[i][j] * mod.x[i, j] for (i, j) in arcs)
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    model.out_depot = pyo.Constraint(expr=sum(model.x[0, j] for j in customers) == 1)
    model.in_depot = pyo.Constraint(expr=sum(model.x[i, 0] for i in customers) == 1)

    def out_c(mod, i):
        return sum(mod.x[i, j] for j in N if j != i) == 1
    model.out_c = pyo.Constraint(customers, rule=out_c)

    def in_c(mod, j):
        return sum(mod.x[i, j] for i in N if i != j) == 1
    model.in_c = pyo.Constraint(customers, rule=in_c)

    def tau_low(mod, i):
        return mod.tau[i] >= a[i]
    model.tau_low = pyo.Constraint(customers, rule=tau_low)

    def tau_up(mod, i):
        return mod.tau[i] <= b[i]
    model.tau_up = pyo.Constraint(customers, rule=tau_up)

    def depot_to_c(mod, j):
        return mod.tau[j] >= mod.start + service + T[0][j] - M * (1 - mod.x[0, j])
    model.depot_to_c = pyo.Constraint(customers, rule=depot_to_c)

    def c_to_c(mod, i, j):
        if i == j:
            return pyo.Constraint.Skip
        return mod.tau[j] >= mod.tau[i] + service + T[i][j] - M * (1 - mod.x[i, j])
    model.c_to_c = pyo.Constraint(customers, customers, rule=c_to_c)

    def ret_b(mod, i):
        return mod.tau[i] + service + T[i][0] <= b[0] + M * (1 - mod.x[i, 0])
    model.ret_b = pyo.Constraint(customers, rule=ret_b)

    def ret_h(mod, i):
        return mod.tau[i] + service + T[i][0] <= H + M * (1 - mod.x[i, 0])
    model.ret_h = pyo.Constraint(customers, rule=ret_h)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}