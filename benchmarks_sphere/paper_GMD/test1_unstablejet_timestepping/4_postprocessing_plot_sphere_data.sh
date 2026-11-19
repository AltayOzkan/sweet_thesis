#!/bin/bash

geometry=sphere
plot_type=map
extent_type=zoom_unstable_jet
compare_solution=0
filename_ref=job_benchref_REFJOB_COMP_spspec_spdeal_fft_thomp_rxthpar_release_RT_tsm_ERK_ln_o_4__tso4_tsob4_dt00015.00_M0512
roll=1
lim_ref=0

## plot initial solution
for filename in {output_prog_phi_t00000000000.00000000.sweet,output_prog_phi_pert_t00000000000.00000000.sweet,output_prog_vrt_t00000000000.00000000.sweet}; do
	for f in job*; do
		./plot_sphere_data.py $f/$filename $geometry $plot_type $extent_type $compare_solution $filename_ref $roll $lim_ref
	done
done

## plor final solution
for filename in {output_prog_phi_t00000086400.00000000.sweet,output_prog_phi_pert_t00000086400.00000000.sweet,output_prog_vrt_t00000086400.00000000.sweet}; do
	for f in job*; do
		./plot_sphere_data.py $f/$filename $geometry $plot_type $extent_type $compare_solution $filename_ref $roll $lim_ref
	done
done
