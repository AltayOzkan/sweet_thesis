#! /usr/bin/env bash


mule.postprocessing.pickle.alljobs.sphere2d_data_norms_grid_space || exit 1

for p in postprocessing_plot_*; do
	./$p || exit 1
done

