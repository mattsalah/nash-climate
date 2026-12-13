python generate_cscc_vs_cntfc.py
python generate_implied_carbon_price.py
python generate_eps_stringency.py
python generate_structural_break_abatement.py
python generate_policy_break_abatement.py
python generate_green_subsidies.py
python generate_green_spending.py
python generate_lobbymap_country_scores.py
python generate_rice_vs_cntfc.py
python generate_local_air_standards.py
python plot_MAC_MAB.py ind 1 --outcome both
python plot_MAC_MAB.py nld 2 --outcome both
python plot_MAC_MAB.py eu 2 --outcome both
python plot_pred_vs_policy.py 2020 --dataset cscc --spec 1
python plot_pred_vs_policy.py 2020 --dataset cscc --spec 2
python plot_pred_vs_policy.py 2020 --dataset cscc --spec 3
python plot_pred_vs_policy.py 2020 --dataset cscc --spec 4
python plot_pred_vs_policy.py 2022 --dataset rice --spec 1
python plot_pred_vs_policy.py 2022 --dataset rice --spec 2
python plot_pred_vs_policy.py 2022 --dataset rice --spec 3
python plot_pred_vs_policy.py 2022 --dataset rice --spec 4
python plot_pred_vs_policy.py 2020 --dataset cscc --spec 1 --outcome strng
python plot_pred_vs_policy.py 2020 --dataset cscc --spec 2 --outcome strng
python plot_pred_vs_policy.py 2022 --dataset rice --spec 1 --outcome strng
python report_regression_coeffs.py
python regress_population.py
python regress_eps_stringency.py
python regress_carbon_price_cscc.py
python regress_green_subsidies.py
python regress_green_spending.py
python regress_kitchen_sink.py
python regress_eps_price_split.py
python regress_eps_price_split_sensitivity.py
python regress_eps_period_gradient.py
python slides_subsidy_tax/make_slides.py
python regress_subsidy_tax_split.py
python regress_pred1_controls.py
python regress_eps_subindex.py
python generate_eps_clusters.py
python regress_dolphin_hurdle.py
python generate_policy_panel.py
python regress_carbon_price_adoption.py
python regress_damages_total_vs_pc.py
python plot_carbon_price_population.py
python regress_population_hump.py
