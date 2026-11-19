#! /usr/bin/env python3
import numpy as np
import matplotlib.pyplot as plt

from mule.postprocessing.JobsData import *
from mule.postprocessing.JobsDataConsolidate import *
from mule.plotting.Plotting import *

mule_plotting_usetex(False)

plt.rc('font', size=12)
plt.rcParams['lines.linewidth'] = 2
plt.rcParams['axes.titlesize'] = 18
plt.rcParams['axes.labelsize'] = 16
plt.rcParams['xtick.labelsize'] = 16
plt.rcParams['ytick.labelsize'] = 16
plt.rcParams['xtick.major.pad'] = 5
plt.rcParams['ytick.major.pad'] = 5
plt.rcParams['axes.labelpad'] = 6
plt.rcParams['markers.fillstyle'] = 'none'
plt.rcParams['lines.markersize'] = 7.0
plt.rcParams['lines.markeredgewidth'] = 1.5
plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['mathtext.rm'] = 'serif'
plt.rcParams['figure.max_open_warning'] = 100

sys.path.append('../')
sys.path.pop()

#
# Load data
#
j = JobsData('job_bench_*', verbosity=0)


#
# Create groups
#
groups = ['parallelization.pType']
c = JobsDataConsolidate(j)
job_groups = c.create_groups(groups)

print("Groups:")
for key, g in job_groups.items():
	print(" -", key)

sim0 = list(g.keys())[0]
tEnd = g[sim0]['runtime.max_simulation_time']
dt = g[sim0]['runtime.timestep_size']
nSteps = int(round(tEnd/dt))
nDDL = g[sim0]['runtime.space_res_spectral']
nDDL **= 2

for timing in ["main_timestepping"]:
	print(f"Extracting timings for {timing}")
	#
	# Make ready for plotting
	#
	d = JobsData_GroupsPlottingScattered(
			job_groups,
			'parallelization.nProc',
			f'output.simulation_benchmark_timings.{timing}'
		)

	data_plotting = d.get_data_float()
	print(data_plotting)

	#
	# Plot!
	#

	# Utility function
	iSym = [0]
	lSym = ['o', '^']
	def sym():
		s = lSym[iSym[0]]
		iSym[0] += 1
		return s


	tBase = data_plotting['Space Parallel']['y_values'][0]
	i = 0
	for group, data in data_plotting.items():

		nProc = np.array(data['x_values'])
		tComp = np.array(data['y_values'])
		s = sym()

		plt.figure(f'scaledWallclock_{timing}')
		plt.loglog(nProc, tComp/nSteps/nDDL, s+'-', label=group)
		if i == 0:
			plt.loglog(nProc, tBase/nSteps/nDDL/nProc, '--', c='gray')

		plt.figure(f'speedup_{timing}')
		plt.loglog(nProc, tBase/tComp, s+'-', label=group)
		if i == 0:
			plt.loglog(nProc, nProc, '--', c='gray')
		# plt.ylim(0, 1.2*max(tBase/tComp))

		i += 1

	for figName in [f'scaledWallclock_{timing}', f'speedup_{timing}']:
		plt.figure(figName)
		plt.xlabel('nProc')
		plt.ylabel(figName)
		plt.legend()
		plt.grid()
		plt.tight_layout()
		plt.savefig(f'output_{figName}_{timing}.pdf')


	nProcSpace = np.array(data_plotting['Space Parallel']['x_values'])

	tSpaceOnly = np.array(data_plotting['Space Parallel']['y_values'])
	tSpaceTime = np.array(data_plotting['Space-Time Parallel']['y_values'])
	nPoints = tSpaceTime.size

	nProcSpace = nProcSpace[:nPoints]
	tSpaceOnly = tSpaceOnly[:nPoints]

	timeGain = tSpaceOnly/tSpaceTime

	plt.figure(f'TimeGain_{timing}')
	plt.semilogx(nProcSpace, timeGain, 'o-', label='Parallel SDC')
	plt.semilogx(nProcSpace, 0*nProcSpace+4, '--', c='gray')
	plt.legend()
	plt.xlabel('nProc (Space only)')
	plt.ylabel('speedup')
	plt.ylim(0, 4.5)
	plt.grid()
	plt.tight_layout()
	plt.savefig(f'output_timeGain_{timing}.pdf')
