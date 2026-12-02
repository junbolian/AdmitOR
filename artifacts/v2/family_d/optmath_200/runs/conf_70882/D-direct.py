import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    L = range(12)
    OD = range(15)
    model.select = pyo.Var(L, domain=pyo.Binary)
    model.freq = pyo.Var(L, domain=pyo.NonNegativeReals)
    model.unsat = pyo.Var(OD, domain=pyo.NonNegativeReals)
    model.hub_station0 = pyo.Var(domain=pyo.Binary)
    fixed = sum(params["fixed_cost"][l] * model.select[l] for l in L)
    oper = sum(params["operational_cost"][l] * model.freq[l] for l in L)
    pen = sum(params["penalty_cost"][o] * model.unsat[o] for o in OD)
    model.obj = pyo.Objective(expr=fixed + oper + pen, sense=pyo.minimize)
    model.freq_lb = pyo.Constraint(L, rule=lambda mod, l: mod.freq[l] >= params["min_frequency_if_selected"] * mod.select[l])
    model.freq_ub = pyo.Constraint(L, rule=lambda mod, l: mod.freq[l] <= params["max_frequency_if_selected"] * mod.select[l])
    model.vehicle = pyo.Constraint(expr=sum(params["vehicle_time_per_frequency"][l] * model.freq[l] for l in L) <= params["total_vehicle_capacity"])
    rel = [1, 2, 8, 9, 10]
    model.od_demand = pyo.Constraint(expr=sum(model.freq[l] for l in rel) + model.unsat[0] >= params["example_od_7_4_demand"])
    model.od_min_freq = pyo.Constraint(expr=sum(model.freq[l] for l in rel) >= params["min_od_frequency"])
    lines_s0 = [0, 1, 2, 9, 11]
    model.hub_req = pyo.Constraint(expr=sum(model.select[l] for l in lines_s0) >= params["min_transfer_hub_lines"] * model.hub_station0)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}