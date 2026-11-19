


latex_pretty_names = {
	'ln_erk' : "$L(U)+N(U)$: RK",

	'l_irk_n_erk_ver0'	: "$L(U)$: CN, $N(U)$: RK, SSv0",
	'l_irk_n_erk_ver1'	: "$L(U)$: CN, $N(U)$: RK, SSv1",

	'lg_irk_lc_n_erk_ver0'	: "$L_g(U)$: CN, $L_c(U)+N(U)$: RK, SSv0",
	'lg_irk_lc_n_erk_ver1'	: "$L_g(U)$: CN, $L_c(U)+N(U)$: RK, SSv1",

	'l_rexi_n_erk_ver0'	: "$L(U)$: REXI, $N(U)$: RK, SSv0",
	'l_rexi_n_erk_ver1'	: "$L(U)$: REXI, $N(U)$: RK, SSv1",
	'lg_rexi_lc_n_erk_ver0'	: "$L_g(U)$: REXI, $L_c(U)+N(U)$: RK, SSv0",
	'lg_rexi_lc_n_erk_ver1'	: "$L_g(U)$: REXI, $L_c(U)+N(U)$: RK, SSv1",
	'l_rexi_n_etdrk'	: "$L(U)$: REXI, $N(U)$: ETD2RK",
	'lg_rexi_lc_n_etdrk'	: "$L_g(U)$: REXI, $L_c(U)+N(U)$: ETD2RK",

	'l_erk'	: "$L(U)$: ERK",


    "SLETDRK(EXP(lg),na_uv(sl_order=2),ADDT(lc,nr_uv),order=1,version=default)": "SLETD1RK-new",
    "SLETDRK(EXP(lg),na_uv(sl_order=2),ADDT(lc,nr_uv),order=2,version=default)": "SLETD2RK-new",
    "SLETDRK(EXP(lg),na_uv(sl_order=2),ADDT(lc,nr_uv),order=1,version=deprecated)": "SLETD1RK",
    "SLETDRK(EXP(lg),na_uv(sl_order=2),ADDT(lc,nr_uv),order=2,version=deprecated)": "SLETD2RK",


	'xbraid_error_ref_prog_phi_pert.res_norm_l1'	: '$L_1$ norm on geopotential (res. normalized)',
	'xbraid_error_ref_prog_phi_pert.res_norm_l2'	: '$L_2$ norm on geopotential (res. normalized)',
	'xbraid_error_ref_prog_phi_pert.res_norm_linf'	: '$L_{\infty}$ norm on geopotential (res. normalized)',

	'xbraid_error_ref_prog_vrt.res_norm_l1'	: '$L_1$ norm vorticity (res. normalized)',
	'xbraid_error_ref_prog_vrt.res_norm_l2'	: '$L_2$ norm vorticity (res. normalized)',
	'xbraid_error_ref_prog_vrt.res_norm_linf'	: '$L_{\infty}$ norm vorticity (res. normalized)',

	'xbraid_error_ref_prog_div.res_norm_l1'	: '$L_1$ norm divergence (res. normalized)',
	'xbraid_error_ref_prog_div.res_norm_l2'	: '$L_2$ norm divergence (res. normalized)',
	'xbraid_error_ref_prog_div.res_norm_linf'	: '$L_{\infty}$ norm divergence (res. normalized)',


	'sphere2d_data_diff_prog_phi_pert.res_norm_l1'	: '$L_1$ norm on geopotential (res. normalized)',
	'sphere2d_data_diff_prog_phi_pert.res_norm_l2'	: '$L_2$ norm on geopotential (res. normalized)',
	'sphere2d_data_diff_prog_phi_pert.res_norm_linf'	: '$L_{\infty}$ norm on geopotential',

	'sphere2d_data_diff_prog_vrt.res_norm_l1'	: '$L_1$ norm vorticity (res. normalized)',
	'sphere2d_data_diff_prog_vrt.res_norm_l2'	: '$L_2$ norm vorticity (res. normalized)',
	'sphere2d_data_diff_prog_vrt.res_norm_linf'	: '$L_{\infty}$ norm vorticity',

	'sphere2d_data_diff_prog_div.res_norm_l1'	: '$L_1$ norm divergence (res. normalized)',
	'sphere2d_data_diff_prog_div.res_norm_l2'	: '$L_2$ norm divergence (res. normalized)',
	'sphere2d_data_diff_prog_div.res_norm_linf'	: '$L_{\infty}$ norm divergence',

    'SS(IRK(l,order=2),ERK(ADDT(na_uv,nr_uv),order=2),order=2);SS(ETDRK(EXP(lg),ADDT(lc,na_uv,nr_uv),order=2),IRK(visc(order=4,visc=1000000000000000.0),order=1),order=1)': '$\\nu = 10^{15}$',
    'SS(IRK(l,order=2),ERK(ADDT(na_uv,nr_uv),order=2),order=2);SS(ETDRK(EXP(lg),ADDT(lc,na_uv,nr_uv),order=2),IRK(visc(order=4,visc=1e+16),order=1),order=1)': '$\\nu = 10^{16}$',
    'SS(IRK(l,order=2),ERK(ADDT(na_uv,nr_uv),order=2),order=2);SS(ETDRK(EXP(lg),ADDT(lc,na_uv,nr_uv),order=2),IRK(visc(order=4,visc=1e+17),order=1),order=1)': '$\\nu = 10^{17}$',

    'SS(IRK(l,order=2),ERK(ADDT(na_uv,nr_uv),order=2),order=2);SS(ETDRK(EXP(lg),ADDT(lc,na_uv,nr_uv),order=2),IRK(visc(order=6,visc=1e+25),order=1),order=1)': '$\\nu = 10^{25}$',
    'SS(IRK(l,order=2),ERK(ADDT(na_uv,nr_uv),order=2),order=2);SS(ETDRK(EXP(lg),ADDT(lc,na_uv,nr_uv),order=2),IRK(visc(order=6,visc=1e+26),order=1),order=1)': '$\\nu = 10^{26}$',
    'SS(IRK(l,order=2),ERK(ADDT(na_uv,nr_uv),order=2),order=2);SS(ETDRK(EXP(lg),ADDT(lc,na_uv,nr_uv),order=2),IRK(visc(order=6,visc=1e+27),order=1),order=1)': '$\\nu = 10^{27}$',
}


def get_pretty_name(name):
	if name in latex_pretty_names:
		return latex_pretty_names[name]
	else:
		return name.replace('_', '\\_')


# order of time stepping methods
tms_order = [
    # Linear
    'l_erk',
    'lg_irk_lc_erk_ver0',
    'lg_irk_lc_erk_ver1',


    # Nonlinear
	'ln_erk',

	'l_irk_n_erk_ver0',
	'l_irk_n_erk_ver1',

	'lg_irk_lc_n_erk_ver0',
	'lg_irk_lc_n_erk_ver1',

	'l_rexi_n_erk_ver0',
	'l_rexi_n_erk_ver1',
	'lg_rexi_lc_n_erk_ver0',
	'lg_rexi_lc_n_erk_ver1',
	'l_rexi_n_etdrk',
	'lg_rexi_lc_n_etdrk',
]


def get_pretty_name_order(name):
	pos = tms_order.index(name)
	if pos >= 0:
		return str(pos).zfill(3)
	return 666
