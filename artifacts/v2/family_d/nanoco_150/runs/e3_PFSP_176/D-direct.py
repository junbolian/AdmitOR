import pyomo.environ as pyo

def solve(params):
    processing_times = params["processing_times"]
    num_vehicles = params["num_vehicles"]
    num_workstations = params["num_workstations"]

    model = pyo.ConcreteModel()
    model.V = pyo.RangeSet(0, num_vehicles - 1)
    model.W = pyo.RangeSet(0, num_workstations - 1)
    model.K = pyo.RangeSet(0, num_vehicles - 1)

    model.x = pyo.Var(model.K, model.V, within=pyo.Binary)
    model.C = pyo.Var(model.K, model.W, within=pyo.NonNegativeReals)

    def one_vehicle_per_pos(mod, k):
        return sum(mod.x[k, v] for v in mod.V) == 1
    model.one_per_pos = pyo.Constraint(model.K, rule=one_vehicle_per_pos)

    def one_pos_per_vehicle(mod, v):
        return sum(mod.x[k, v] for k in mod.K) == 1
    model.one_per_veh = pyo.Constraint(model.V, rule=one_pos_per_vehicle)

    def job_seq_rule(mod, k, j):
        pt = sum(processing_times[v][j] * mod.x[k, v] for v in mod.V)
        if k == 0:
            if j == 0:
                return mod.C[k, j] >= pt
            else:
                return pyo.Constraint.Skip
        else:
            return mod.C[k, j] >= mod.C[k - 1, j] + pt
    model.job_precedence = pyo.Constraint(model.K, model.W, rule=job_seq_rule)

    def mach_seq_rule(mod, k, j):
        if j == 0:
            return pyo.Constraint.Skip
        pt = sum(processing_times[v][j] * mod.x[k, v] for v in mod.V)
        return mod.C[k, j] >= mod.C[k, j - 1] + pt
    model.machine_precedence = pyo.Constraint(model.K, model.W, rule=mach_seq_rule)

    model.makespan = pyo.Objective(
        expr=model.C[num_vehicles - 1, num_workstations - 1], sense=pyo.minimize
    )

    from pyomo.contrib.appsi.solvers.highs import Highs
    Highs().solve(model)

    try:
        obj_val = float(pyo.value(model.makespan))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "infeasible"}