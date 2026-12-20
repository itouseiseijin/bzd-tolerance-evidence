"""Cross-check fixed points, finite-state balance and reproducible outputs."""
import csv
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.sparse.csgraph import connected_components

from glun2b import (BASE, CASES, COUPLED, DEFAULT, PULSE, WIDTHS,
                    Coupling, fold, generator, ode_history, pair_history, stationary)


class CoupledTests(unittest.TestCase):
    def test_reductions(self):
        for p in np.linspace(0,1,13):
            for q in (0,BASE,PULSE,1):
                self.assertAlmostEqual(CASES["original"].flux(p,0,q)[0],DEFAULT.flux(p,q))
                self.assertAlmostEqual(CASES["no_protection"].flux(p,p*.25,q)[0],
                                       CASES["turnover_only"].flux(p,0,q)[0])

    def test_jacobian_and_roots(self):
        for name,m in CASES.items():
            roots = m.equilibria()
            self.assertEqual(len(roots),1 if name=="fast_turnover" else 3)
            np.testing.assert_allclose(roots,m.equilibria(steps=16000),atol=1e-9)
            for p,b,e in roots:
                self.assertTrue(0<=b<=min(p,m.sites))
                np.testing.assert_allclose(m.flux(p,b),0.,atol=1e-10)
                x = np.array([p,b])
                h = 1e-7
                diffs = [(m.flux(*(x+d))-m.flux(*(x-d)))/(2*h) for d in h*np.eye(2)]
                np.testing.assert_allclose(m.jacobian(p,b),np.array(diffs).T,atol=1e-7)

    def test_switch_and_fold(self):
        for name,guess in [("coupled",(.255,.13,.435)),("turnover_only",(.39,0.,.17))]:
            m = CASES[name]
            p,b,rate = fold(m,guess)
            for delta,count in [(-1e-4,3),(1e-4,1)]:
                self.assertEqual(len(replace(m,turnover=rate+delta).equilibria()),count)
            for w,r in zip(WIDTHS,[0,-1]):
                np.testing.assert_allclose(ode_history(m,w)[-1],m.equilibria()[r][:2],atol=1e-7)
        self.assertEqual(len(COUPLED.equilibria(0)),1)

    def test_probability_and_drift(self):
        for m in (COUPLED,CASES["turnover_only"]):
            states,G = generator(m,10,BASE)
            np.testing.assert_allclose(G.sum(axis=0),0.,atol=1e-12)
            self.assertEqual(connected_components(G,connection="strong")[0],1)
            self.assertTrue(np.all(G.diagonal()<=0))
            rows,cols=G.nonzero()
            self.assertTrue(np.all(np.asarray(G[rows,cols]).ravel()[rows!=cols]>=0))
            np.testing.assert_allclose(G.T@(states/10),m.flux(*(states.T/10)).T,atol=1e-12)
            pi = stationary(G)
            self.assertAlmostEqual(pi.sum(),1)
            np.testing.assert_allclose(G@pi,0.,atol=1e-10)

    def test_dense_reference(self):
        states,G = generator(COUPLED,5,BASE)
        _,H = generator(COUPLED,5,PULSE)
        rows,_,_ = pair_history(COUPLED,5,(0,2,10))
        for i,w in enumerate(WIDTHS):
            dist = expm(10*G.toarray())@expm(w*H.toarray())@expm((2.2-w)*G.toarray())[:,0]
            self.assertAlmostEqual(rows[-1][1+i],dist@states[:,0]/5,places=9)
        self.assertTrue(np.all(np.diff([r[-1] for r in rows])<=1e-9))

    def test_archived_result(self):
        with Path(__file__).with_name("glun2b_memory.csv").open() as f:
            data = [r for r in csv.DictReader(f) if r["case"]=="coupled" and r["N"]=="10"]
        rows,_,_ = pair_history(COUPLED,10,[int(r["time"]) for r in data])
        np.testing.assert_allclose([float(r["tv_p"]) for r in data],[r[-2] for r in rows],atol=1e-9)
        self.assertLess(rows[-1][-2],1e-7)

    def test_validation(self):
        with self.assertRaises(ValueError):
            generator(COUPLED,7,BASE)
        with self.assertRaises(ValueError):
            Coupling(residual=1.1)
        with self.assertRaises(ValueError):
            Coupling(turnover=-1)
