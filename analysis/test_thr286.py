"""Independent checks for geometry, perturbations, reset and time resolution."""
import json
import unittest
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq

from thr286 import BASE, PULSE, DEFAULT, CASES, Model, evolve, protocol, replay, slow_control, threshold


class Thr286(unittest.TestCase):
    def test_physical_bounds_and_input(self):
        for m in CASES.values():
            for q in (0, .02, .5, 1):
                self.assertGreaterEqual(m.flux(0,q),0)
                self.assertLessEqual(m.flux(1,q),0)
                for p,slope,_ in m.equilibria(q):
                    self.assertLess(abs(m.flux(p,q)), 1e-10)
                    h = 1e-7
                    fd = (m.flux(p+h,q)-m.flux(p-h,q))/(2*h)
                    self.assertAlmostEqual(fd,slope,places=6)
        with self.assertRaises(ValueError):
            Model(km=0)
        with self.assertRaises(ValueError):
            evolve(DEFAULT,-1,BASE,2)
        with self.assertRaises(ValueError):
            DEFAULT.equilibria(1.1)

    def test_independent_brackets(self):
        grid = np.linspace(0,1,1001)
        f = DEFAULT.flux(grid,BASE)
        ids = np.flatnonzero(np.diff(np.signbit(f)))
        roots = [brentq(lambda p: DEFAULT.flux(p,BASE),grid[i],grid[i+1]) for i in ids]
        pts = DEFAULT.equilibria(BASE)
        self.assertEqual([s for _,_,s in pts],["stable","unstable","stable"])
        np.testing.assert_allclose(roots,[p for p,_,_ in pts],atol=1e-10)

    def test_two_basins(self):
        low,sep,high = [r[0] for r in DEFAULT.equilibria(BASE)]
        for start,expected in [(0,low),(sep-.005,low),(sep+.005,high),(1,high)]:
            p = evolve(DEFAULT,start,BASE,60)[1][-1]
            self.assertAlmostEqual(p,expected,places=7)

    def test_folds_and_controls(self):
        folds = DEFAULT.folds()
        self.assertEqual(len(folds),2)
        for q,p in folds:
            self.assertLess(abs(DEFAULT.flux(p,q)),1e-9)
            self.assertLess(abs(DEFAULT.slope(p,q)),1e-9)
        for q,count in [(folds[0][0]-1e-5,1),(folds[0][0]+1e-5,3),
                        (folds[1][0]-1e-5,3),(folds[1][0]+1e-5,1)]:
            self.assertEqual(len(DEFAULT.equilibria(q)),count)
        for key,m in CASES.items():
            if key != "feedback":
                self.assertEqual(len(m.equilibria(BASE)),1)
            self.assertEqual(len(m.equilibria(0)),1)
            self.assertEqual(m.equilibria(0)[0][0],0)

    def test_switch_time_by_quadrature(self):
        lo,sep,_ = DEFAULT.equilibria(BASE)
        dt = quad(lambda p: 1/DEFAULT.flux(p,PULSE),lo[0],sep[0])[0]
        self.assertAlmostEqual(threshold(),dt,places=9)
        for tol in (1e-7,1e-10):
            for factor in (.99,1.01):
                p = evolve(DEFAULT,lo[0],PULSE,dt*factor,rtol=tol)[1][-1]
                self.assertEqual(p>sep[0],factor>1)

    def test_persistence_reset_and_snapshot(self):
        archived = json.loads(Path(__file__).with_name("thr286.json").read_text())
        for key,m in CASES.items():
            end = {row[0]:row[3] for row in protocol(m)}
            self.assertAlmostEqual(end["return"],end["baseline"],places=7)
            self.assertAlmostEqual(end["hold"],m.equilibria(BASE)[-1][0],places=5)
            for phase,p in end.items():
                self.assertAlmostEqual(p,archived["phase_end_p"][key][phase],places=7)
        self.assertLess(protocol(DEFAULT,.02)[-1][3],.01)
        self.assertLess(dict((r[0],r[3]) for r in protocol(DEFAULT,.02))["hold"],.01)

    def test_slow_transient(self):
        p = slow_control()
        self.assertGreater(p["20"],.7)
        self.assertLess(p["2000"],.003)

    def test_pulse_replay(self):
        for gap in (75,220):
            trace = replay(gap)
            self.assertEqual(len(trace),1201)
            self.assertAlmostEqual(trace[800][0],8.)
            self.assertGreater(trace[-1][1],DEFAULT.equilibria(BASE)[1][0])
