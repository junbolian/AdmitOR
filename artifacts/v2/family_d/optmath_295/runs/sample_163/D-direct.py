import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs

def solve(params):
    model = pyo.ConcreteModel()
    nodes = [0, 1, 2, 3, 4]
    model.x = pyo.Var(nodes, within=pyo.Binary)
    pair_list = [(i, j) for i in nodes for j in nodes if i != j]
    model.pairs = pyo.Set(initialize=pair_list, dimen=2)
    model.z = pyo.Var(model.pairs, within=pyo.NonNegativeReals)

    benef = {}
    benef[(0, 1)] = params["coverage_benefit_01"]
    benef[(0, 2)] = params["coverage_benefit_02"]
    benef[(0, 3)] = params["coverage_benefit_03"]
    benef[(0, 4)] = params["coverage_benefit_04"]
    benef[(1, 0)] = params["coverage_benefit_10"]
    benef[(1, 2)] = params["coverage_benefit_12"]
    benef[(1, 3)] = params["coverage_benefit_13"]
    benef[(1, 4)] = params["coverage_benefit_14"]
    benef[(2, 0)] = params["coverage_benefit_20"]
    benef[(2, 1)] = params["coverage_benefit_21"]
    benef[(2, 3)] = params["coverage_benefit_23"]
    benef[(2, 4)] = params["coverage_benefit_24"]
    benef[(3, 0)] = params["coverage_benefit_30"]
    benef[(3, 1)] = params["coverage_benefit_31"]
    benef[(3, 2)] = params["coverage_benefit_32"]
    benef[(3, 4)] = params["coverage_benefit_34"]
    benef[(4, 0)] = params["coverage_benefit_40"]
    benef[(4, 1)] = params["coverage_benefit_41"]
    benef[(4, 2)] = params["coverage_benefit_42"]
    benef[(4, 3)] = params["coverage_benefit_43"]

    model.total_coverage = pyo.Objective(
        expr=sum(benef[i, j] * model.z[i, j] for (i, j) in pair_list),
        sense=pyo.maximize
    )

    def z_le_xi_rule(m, i, j):
        return m.z[i, j] <= m.x[i]
    model.z_le_xi = pyo.Constraint(model.pairs, rule=z_le_xi_rule)

    def z_le_xj_rule(m, i, j):
        return m.z[i, j] <= m.x[j]
    model.z_le_xj = pyo.Constraint(model.pairs, rule=z_le_xj_rule)

    def z_ge_rule(m, i, j):
        return m.z[i, j] >= m.x[i] + m.x[j] - 1
    model.z_ge = pyo.Constraint(model.pairs, rule=z_ge_rule)

    model.exact_number = pyo.Constraint(
        expr=sum(model.x[n] for n in nodes) == params["num_centers_to_select"]
    )

    Highs().solve(model)
    try:
        obj_val = float(pyo.value(model.total_coverage))
        return {"objective": obj_val, "status": "optimal"}
    except:
        return {"objective": None, "status": "failed"}