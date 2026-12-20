import unittest
import numpy as np
from camkii import integrate, pulses


class Kinetics(unittest.TestCase):
    def test_exact_solution(self):
        for dt in (.01, .1):
            a = integrate(np.ones(round(2/dt)), dt)
            self.assertAlmostEqual(a[-1], (1-np.exp(-1.4*2))/1.4)

    def test_equal_area_and_decay(self):
        for gap in (75,220):
            c = pulses(gap)
            self.assertEqual(c.sum(),200)
            self.assertEqual(np.flatnonzero(c)[-1],799)
            a = integrate(c,.01)
            self.assertTrue(((a>=0)&(a<=1)).all())
            self.assertAlmostEqual(a[-1], a[800]*np.exp(-.4*4))
            self.assertAlmostEqual(a[-1],integrate(np.repeat(c,2),.005)[-1])

    def test_guards(self):
        np.testing.assert_array_equal(integrate([0,0], .1),[0,0,0])
        for c in ([],[-1],[np.nan],[np.inf]):
            with self.assertRaises(ValueError):
                integrate(c,.1)
