import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    cap = params["truck_capacity"]
    n_trucks = params["num_trucks"]
    dem_list = [
        params["demand_segment_0_3"],
        params["demand_segment_0_4"],
        params["demand_segment_2_6"],
        params["demand_segment_5_7"],
    ]
    dist = params["distance_matrix"]
    segs = [(0, 3), (0, 4), (2, 6), (5, 7)]
    task_start = []
    task_end = []
    task_dem = []
    for s in range(4):
        u, v = segs[s]
        task_start.append(u)
        task_end.append(v)
        task_dem.append(dem_list[s])
        task_start.append(v)
        task_end.append(u)
        task_dem.append(dem_list[s])
    n_tasks = 8
    model = pyo.ConcreteModel()
    model.K = pyo.RangeSet(0, n_trucks - 1)
    model.T = pyo.RangeSet(0, n_tasks - 1)
    model.use = pyo.Var(model.T, model.K, within=pyo.Binary)
    model.nextv = pyo.Var(model.T, model.T, model.K, within=pyo.Binary)
    model.from_dep = pyo.Var(model.T, model.K, within=pyo.Binary)
    model.to_dep = pyo.Var(model.T, model.K, within=pyo.Binary)
    model.pos = pyo.Var(model.T, model.K, within=pyo.NonNegativeReals)

    def one_dir_rule(mod, s):
        return sum(mod.use[2 * s, k] + mod.use[2 * s + 1, k] for k in mod.K) == 1
    model.one_dir = pyo.Constraint(range(4), rule=one_dir_rule)

    def cap_rule(mod, k):
        return sum(task_dem[t] * mod.use[t, k] for t in mod.T) <= cap
    model.capacity = pyo.Constraint(model.K, rule=cap_rule)

    def no_self_rule(mod, t, k):
        return mod.nextv[t, t, k] == 0
    model.no_self = pyo.Constraint(model.T, model.K, rule=no_self_rule)

    def pred_rule(mod, t, k):
        return mod.use[t, k] == mod.from_dep[t, k] + sum(
            mod.nextv[t2, t, k] for t2 in mod.T if t2 != t
        )
    model.pred = pyo.Constraint(model.T, model.K, rule=pred_rule)

    def succ_rule(mod, t, k):
        return mod.use[t, k] == mod.to_dep[t, k] + sum(
            mod.nextv[t, t2, k] for t2 in mod.T if t2 != t
        )
    model.succ = pyo.Constraint(model.T, model.K, rule=succ_rule)

    def one_start_rule(mod, k):
        return sum(mod.from_dep[t, k] for t in mod.T) <= 1
    model.one_start = pyo.Constraint(model.K, rule=one_start_rule)

    def one_end_rule(mod, k):
        return sum(mod.to_dep[t, k] for t in mod.T) <= 1
    model.one_end = pyo.Constraint(model.K, rule=one_end_rule)

    def next_use1_rule(mod, t1, t2, k):
        if t1 == t2:
            return pyo.Constraint.Skip
        return mod.nextv[t1, t2, k] <= mod.use[t1, k]
    model.next_use1 = pyo.Constraint(model.T, model.T, model.K, rule=next_use1_rule)

    def next_use2_rule(mod, t1, t2, k):
        if t1 == t2:
            return pyo.Constraint.Skip
        return mod.nextv[t1, t2, k] <= mod.use[t2, k]
    model.next_use2 = pyo.Constraint(model.T, model.T, model.K, rule=next_use2_rule)

    def from_use_rule(mod, t, k):
        return mod.from_dep[t, k] <= mod.use[t, k]
    model.from_use = pyo.Constraint(model.T, model.K, rule=from_use_rule)

    def to_use_rule(mod, t, k):
        return mod.to_dep[t, k] <= mod.use[t, k]
    model.to_use = pyo.Constraint(model.T, model.K, rule=to_use_rule)

    M = n_tasks
    def mtz_rule(mod, t1, t2, k):
        if t1 == t2:
            return pyo.Constraint.Skip
        return mod.pos[t2, k] >= mod.pos[t1, k] + 1 - M * (1 - mod.nextv[t1, t2, k])
    model.mtz = pyo.Constraint(model.T, model.T, model.K, rule=mtz_rule)

    def obj_rule(mod):
        service_cost = sum(
            dist[task_start[t]][task_end[t]] * mod.use[t, k]
            for t in mod.T for k in mod.K
        )
        dead_from = sum(
            dist[0][task_start[t]] * mod.from_dep[t, k]
            for t in mod.T for k in mod.K
        )
        dead_to = sum(
            dist[task_end[t]][0] * mod.to_dep[t, k]
            for t in mod.T for k in mod.K
        )
        dead_between = sum(
            dist[task_end[t1]][task_start[t2]] * mod.nextv[t1, t2, k]
            for t1 in mod.T for t2 in mod.T if t1 != t2 for k in mod.K
        )
        return service_cost + dead_from + dead_to + dead_between
    model.obj = pyo.Objective(rule=obj_rule, sense=pyo.minimize)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {'objective': obj_val, 'status': 'optimal'}
    except:
        return {'objective': None, 'status': 'failed'}