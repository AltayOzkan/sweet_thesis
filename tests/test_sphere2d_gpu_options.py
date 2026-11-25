"""Run with python3 tests/test_sphere2d_gpu_options.py (Python <= 3.14)."""
from pathlib import Path
import os
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mule/python'))
from mule.JobCompileOptions import JobCompileOptions
class GPUOptions(unittest.TestCase):
    def options(self):
        opt=JobCompileOptions()
        opt.program='programs/PDE_SWESphere2D'
        opt.threading='off'
        return opt
    def test_backend_binary_names(self):
        opt=self.options()
        with patch.dict(os.environ,{'MULE_SOFTWARE_ROOT_DIR':str(ROOT)}):
            cpu=opt.getProgramExec()
            opt.sphere2d_gpu='enable'
            gpu=opt.getProgramExec()
        self.assertNotEqual(cpu,gpu)
        self.assertIn('_spgpu',gpu)
        self.assertIn('--sphere2d-gpu=enable',opt.getSConsParams())
    def test_single_thread_gpu(self):
        opt=self.options();opt.sphere2d_gpu='enable';opt.sconsValidateOptions()
    def test_unsafe_concurrency_rejected(self):
        for name,value in [('threading','omp'),('rexi_thread_parallel_sum','enable'),('parallel_sdc_par_model','omp')]:
            with self.subTest(option=name):
                opt=self.options();opt.sphere2d_gpu='enable';setattr(opt,name,value)
                with self.assertRaisesRegex(Exception,'separate GPU plans'):opt.sconsValidateOptions()
    def test_cpu_openmp_allowed(self):
        opt=self.options();opt.threading='omp';opt.sconsValidateOptions()
if __name__=='__main__':unittest.main()
