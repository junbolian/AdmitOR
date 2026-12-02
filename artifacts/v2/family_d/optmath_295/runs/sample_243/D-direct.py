import pyomo.environ as pyo
from pyomo.contrib.appsi.solvers.highs import Highs


def solve(params):
    target_return = float(params["target_return"])
    max_allocation = float(params["max_allocation"])
    total_allocation = float(params["total_allocation"])
    expected_returns = params["expected_returns"]
    covariance_matrix = params["covariance_matrix"]
    asset_count = int(params["asset_count"])

    n = asset_count
    cov_scale = 0.0
    for i in range(n):
        for j in range(n):
            a = abs(float(covariance_matrix[i][j]))
            if a > cov_scale:
                cov_scale = a
    ret_scale = 0.0
    for i in range(n):
        a = abs(float(expected_returns[i]))
        if a > ret_scale:
            ret_scale = a
    grad_scale = 2.0 * cov_scale * abs(total_allocation) + ret_scale + 1.0

    order = sorted(range(n), key=lambda k: float(expected_returns[k]), reverse=True)
    remaining = total_allocation
    max_r_dot_w = 0.0
    for k in order:
        if remaining <= 0.0:
            break
        take = max_allocation if max_allocation < remaining else remaining
        max_r_dot_w += float(expected_returns[k]) * take
        remaining -= take
    M_slack = max_r_dot_w - target_return
    if M_slack < 0.0:
        M_slack = 0.0

    last_obj = None
    for mult in (1.0e3, 1.0e5, 1.0e7, 1.0e9):
        M_dual = float(mult) * grad_scale

        model = pyo.ConcreteModel()
        model.I = pyo.RangeSet(0, n - 1)
        model.w = pyo.Var(model.I, bounds=(0.0, max_allocation))
        model.lam = pyo.Var(within=pyo.NonNegativeReals)
        model.gamma = pyo.Var(within=pyo.Reals)
        model.nu = pyo.Var(model.I, within=pyo.NonNegativeReals)
        model.mu = pyo.Var(model.I, within=pyo.NonNegativeReals)
        model.b_nu = pyo.Var(model.I, within=pyo.Binary)
        model.b_mu = pyo.Var(model.I, within=pyo.Binary)
        model.b_lam = pyo.Var(within=pyo.Binary)

        # Primal-dual KKT system of the convex QP (HiGHS APPSI accepts MILP only).
        # Every feasible point is a global minimizer of portfolio variance.
        # Minimizing duals selects a numerically bounded multiplier solution.
        model.obj = pyo.Objective(
            expr=model.lam + sum(model.nu[i] + model.mu[i] for i in model.I),
            sense=pyo.minimize,
        )

        model.return_con = pyo.Constraint(
            expr=sum(float(expected_returns[i]) * model.w[i] for i in model.I)
            >= target_return
        )
        model.budget_con = pyo.Constraint(
            expr=sum(model.w[i] for i in model.I) == total_allocation
        )

        def stationarity_rule(mdl, i):
            expr = 0.0
            for j in mdl.I:
                coef = float(covariance_matrix[int(i)][int(j)]) + float(
                    covariance_matrix[int(j)][int(i)]
                )
                expr += coef * mdl.w[j]
            expr = (
                expr
                - float(expected_returns[int(i)]) * mdl.lam
                - mdl.gamma
                - mdl.nu[i]
                + mdl.mu[i]
            )
            return expr == 0.0

        model.stationarity = pyo.Constraint(model.I, rule=stationarity_rule)

        def lower_w_rule(mdl, i):
            return mdl.w[i] <= max_allocation * mdl.b_nu[i]

        def lower_nu_rule(mdl, i):
            return mdl.nu[i] <= M_dual * (1.0 - mdl.b_nu[i])

        def upper_w_rule(mdl, i):
            return (max_allocation - mdl.w[i]) <= max_allocation * mdl.b_mu[i]

        def upper_mu_rule(mdl, i):
            return mdl.mu[i] <= M_dual * (1.0 - mdl.b_mu[i])

        model.lower_w_comp = pyo.Constraint(model.I, rule=lower_w_rule)
        model.lower_nu_comp = pyo.Constraint(model.I, rule=lower_nu_rule)
        model.upper_w_comp = pyo.Constraint(model.I, rule=upper_w_rule)
        model.upper_mu_comp = pyo.Constraint(model.I, rule=upper_mu_rule)

        model.ret_slack_comp = pyo.Constraint(
            expr=sum(float(expected_returns[i]) * model.w[i] for i in model.I)
            - target_return
            <= M_slack * model.b_lam
        )
        model.ret_dual_comp = pyo.Constraint(
            expr=model.lam <= M_dual * (1.0 - model.b_lam)
        )

        model.variance = pyo.Expression(
            expr=sum(
                float(covariance_matrix[int(i)][int(j)]) * model.w[i] * model.w[j]
                for i in model.I
                for j in model.I
            )
        )

        Highs().solve(model)

        try:
            obj_val = float(pyo.value(model.variance))
            lam_val = float(pyo.value(model.lam))
            dual_hit = lam_val >= 0.999 * M_dual
            if not dual_hit:
                for i in model.I:
                    if float(pyo.value(model.nu[i])) >= 0.999 * M_dual or float(
                        pyo.value(model.mu[i])
                    ) >= 0.999 * M_dual:
                        dual_hit = True
                        break
        except Exception:
            continue

        if not dual_hit:
            return {"objective": obj_val, "status": "optimal"}
        last_obj = obj_val

    if last_obj is not None:
        return {"objective": float(last_obj), "status": "optimal"}
    return {"objective": None, "status": "infeasible"}