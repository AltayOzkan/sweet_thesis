import json
from pathlib import Path
import tempfile
import unittest
import run_server as runner


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cpu, self.gpu = self.root/'cpu.csv', self.root/'gpu.csv'
        self.cpu.write_text('0 0 180\n-45 2 3\n45 4 5\n')
        self.gpu.write_text(self.cpu.read_text())

    def test_equal_fields(self):
        result = runner.compare(self.cpu,self.gpu,(2,2),0,0)
        self.assertTrue(result['passed'])
        self.assertEqual(result['points'],4)
        self.assertEqual(result['relative_l2'],0)

    def test_changed_field_fails(self):
        self.gpu.write_text('0 0 180\n-45 2 30\n45 4 5\n')
        self.assertEqual(runner.compare(self.cpu,self.gpu,(2,2),0,0)['failed_points'],1)

    def test_bad_shape_and_coordinates(self):
        with self.assertRaises(ValueError):
            runner.compare(self.cpu,self.gpu,(3,3),0,0)
        self.gpu.write_text('0 0 90\n-45 2 3\n45 4 5\n')
        with self.assertRaises(ValueError):
            runner.compare(self.cpu,self.gpu,(2,2),0,0)

    def test_invalid_grids(self):
        for value in ('','0 0\n0 nan\n','0 0 1\n0 2\n'):
            with self.subTest(value=value):
                self.gpu.write_text(value)
                with self.assertRaises(ValueError): runner.load_grid(self.gpu)

    def test_final_time_must_be_unique(self):
        with self.assertRaises(ValueError): runner.final_file(self.root,'vrt',60)
        expected=self.root/'output_prog_vrt_t60.csv';expected.touch()
        self.assertEqual(runner.final_file(self.root,'vrt',60),expected)
        (self.root/'output_prog_vrt_t060.0.csv').touch()
        with self.assertRaises(ValueError): runner.final_file(self.root,'vrt',60)

    def test_tolerances_are_validated(self):
        path=self.root/'tolerances.json'
        for bad in (-1,True,'1e-10',float('inf')):
            data={f:{'atol':bad,'rtol':0} for f in runner.FIELDS}
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError): runner.tolerances(path)

    def test_absolute_boundary(self):
        self.cpu.write_text('0 0\n0 0\n');self.gpu.write_text('0 0\n0 0.125\n')
        self.assertTrue(runner.compare(self.cpu,self.gpu,(1,1),.125,0)['passed'])
        self.assertFalse(runner.compare(self.cpu,self.gpu,(1,1),.124,0)['passed'])


if __name__ == '__main__': unittest.main()
