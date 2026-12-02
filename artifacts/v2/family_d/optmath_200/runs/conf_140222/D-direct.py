import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    C = [0, 1, 2]
    P = [0, 1]
    D = [0, 1]
    Z = [0, 1, 2, 3]
    model.C = pyo.Set(initialize=C)
    model.P = pyo.Set(initialize=P)
    model.D = pyo.Set(initialize=D)
    model.Z = pyo.Set(initialize=Z)

    sc = params["shipping_cost"]
    fc = params["fixed_cost_dc"]
    tc = params["throughput_cost"]
    ps = params["plant_supply"]
    dem = params["demand"]
    dmin = params["dc_min_throughput"]
    dmax = params["dc_max_throughput"]
    zone_dem = [sum(dem[c][z] for c in C) for z in Z]

    def ship_cost(c, p, d, z):
        val = sc
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return val
        for idx in (c, p, d, z):
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                return val
            val = val[idx]
        return val

    model.flow = pyo.Var(model.C, model.P, model.D, model.Z, within=pyo.NonNegativeReals)
    model.assign = pyo.Var(model.D, model.Z, within=pyo.Binary)
    model.open_dc = pyo.Var(model.D, within=pyo.Binary)

    def objective_rule(m):
        shipping = sum(
            ship_cost(c, p, d, z) * m.flow[c, p, d, z]
            for c in C for p in P for d in D for z in Z
        )
        fixed = sum(fc[d] * m.open_dc[d] for d in D)
        throughput = sum(
            tc[d][z] * zone_dem[z] * m.assign[d, z]
            for d in D for z in Z
        )
        return shipping + fixed + throughput

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

    def one_dc_per_zone(m, z):
        return sum(m.assign[d, z] for d in D) == 1

    model.one_dc = pyo.Constraint(model.Z, rule=one_dc_per_zone)

    def link_open(m, d, z):
        return m.assign[d, z] <= m.open_dc[d]

    model.link_open = pyo.Constraint(model.D, model.Z, rule=link_open)

    def meet_demand(m, c, d, z):
        return sum(m.flow[c, p, d, z] for p in P) >= dem[c][z] * m.assign[d, z]

    model.meet_demand = pyo.Constraint(model.C, model.D, model.Z, rule=meet_demand)

    def supply_limit(m, p, c):
        return sum(m.flow[c, p, d, z] for d in D for z in Z) <= ps[p][c]

    model.supply_limit = pyo.Constraint(model.P, model.C, rule=supply_limit)

    def min_throughput(m, d):
        return sum(zone_dem[z] * m.assign[d, z] for z in Z) >= dmin[d] * m.open_dc[d]

    model.min_throughput = pyo.Constraint(model.D, rule=min_throughput)

    def max_throughput(m, d):
        return sum(zone_dem[z] * m.assign[d, z] for z in Z) <= dmax[d] * m.open_dc[d]

    model.max_throughput = pyo.Constraint(model.D, rule=max_throughput)

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {"objective": obj_val, "status": "optimal"}
    except Exception:
        return {"objective": None, "status": "infeasible"}