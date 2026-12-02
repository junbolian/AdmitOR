import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    p = {
        (0, 1): params["processing_time_B0_on_U1_stage1"],
        (0, 2): params["processing_time_B0_on_U0_stage2"],
        (0, 3): params["processing_time_B0_on_U2_stage3"],
        (1, 1): params["processing_time_B1_on_U1_stage1"],
        (1, 2): params["processing_time_B1_on_U0_stage2"],
        (1, 3): params["processing_time_B1_on_U2_stage3"],
        (2, 1): params["processing_time_B2_on_U2_stage1"],
        (2, 2): params["processing_time_B2_on_U1_stage2"],
        (2, 3): params["processing_time_B2_on_U0_stage3"],
    }
    batches = [0, 1, 2]
    stages = [1, 2, 3]
    unit_of = {
        (0, 1): 1,
        (0, 2): 0,
        (0, 3): 2,
        (1, 1): 1,
        (1, 2): 0,
        (1, 3): 2,
        (2, 1): 2,
        (2, 2): 1,
        (2, 3): 0,
    }
    ops_on_unit = {0: [], 1: [], 2: []}
    for b in batches:
        for s in stages:
            ops_on_unit[unit_of[b, s]].append((b, s))
    T = sum(p.values())
    M = 2 * T
    model.start = pyo.Var(batches, stages, within=pyo.NonNegativeReals)
    model.makespan = pyo.Var(within=pyo.NonNegativeReals)
    pair_list = []
    for u in ops_on_unit:
        oplist = ops_on_unit[u]
        for i in range(len(oplist)):
            for j in range(i + 1, len(oplist)):
                pair_list.append((oplist[i], oplist[j]))
    model.precedes = pyo.Var(pair_list, within=pyo.Binary)
    model.job_prec = pyo.ConstraintList()
    for b in batches:
        for s in (1, 2):
            model.job_prec.add(model.start[b, s + 1] >= model.start[b, s] + p[b, s])
    model.ms_def = pyo.ConstraintList()
    for b in batches:
        for s in stages:
            model.ms_def.add(model.makespan >= model.start[b, s] + p[b, s])
    model.machine_seq = pyo.ConstraintList()
    for op1, op2 in pair_list:
        model.machine_seq.add(
            model.start[op1] + p[op1] <= model.start[op2] + M * (1 - model.precedes[op1, op2])
        )
        model.machine_seq.add(
            model.start[op2] + p[op2] <= model.start[op1] + M * model.precedes[op1, op2]
        )
    model.obj = pyo.Objective(expr=model.makespan, sense=pyo.minimize)
    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.obj))
        return {"objective": obj_val, "status": "optimal"}
    except ValueError:
        return {"objective": None, "status": "infeasible"}