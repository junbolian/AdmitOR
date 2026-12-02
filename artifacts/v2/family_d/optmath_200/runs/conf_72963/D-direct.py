import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()

    T = [0, 1, 2]
    G = [0, 1]

    base_cost = params["base_cost_per_generator_per_period"]
    power_cost = params["power_cost_per_mw"]
    su_cost = [params["startup_cost_type0"], params["startup_cost_type1"]]
    demand = params["demand_per_period"]
    cap_dem = params["capacity_margin_demand"]
    min_out = [params["min_output_type0"], params["min_output_type1"]]
    max_out = [params["max_output_type0"], params["max_output_type1"]]
    max_n = params["max_generators_per_type_per_period"]
    off0 = params["type0_period0_operating_limit_offset"]
    off1 = params["type1_period0_operating_limit_offset"]

    model.n = pyo.Var(G, T, domain=pyo.NonNegativeIntegers, bounds=(0, max_n))
    model.s = pyo.Var(G, T, domain=pyo.NonNegativeIntegers)
    model.p = pyo.Var(G, T, domain=pyo.NonNegativeReals)

    def total_cost(mdl):
        return sum(
            base_cost * mdl.n[g, t] + power_cost * mdl.p[g, t] + su_cost[g] * mdl.s[g, t]
            for g in G for t in T
        )
    model.objective = pyo.Objective(rule=total_cost, sense=pyo.minimize)

    model.power_lb = pyo.Constraint(G, T, rule=lambda mdl, g, t: mdl.p[g, t] >= min_out[g] * mdl.n[g, t])
    model.power_ub = pyo.Constraint(G, T, rule=lambda mdl, g, t: mdl.p[g, t] <= max_out[g] * mdl.n[g, t])
    model.demand_req = pyo.Constraint(T, rule=lambda mdl, t: mdl.p[0, t] + mdl.p[1, t] >= demand[t])
    model.capacity_req = pyo.Constraint(
        T, rule=lambda mdl, t: max_out[0] * mdl.n[0, t] + max_out[1] * mdl.n[1, t] >= cap_dem[t]
    )

    model.init_op_0 = pyo.Constraint(expr=model.n[0, 0] <= off0 + model.s[0, 0])
    model.init_op_1 = pyo.Constraint(expr=model.n[1, 0] <= off1 + model.s[1, 0])

    model.op_trans = pyo.ConstraintList()
    for g in G:
        for t in (1, 2):
            model.op_trans.add(model.n[g, t] <= model.n[g, t - 1] + model.s[g, t])

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.objective))
        return {'objective': obj_val, 'status': 'optimal'}
    except Exception:
        return {'objective': None, 'status': 'infeasible'}