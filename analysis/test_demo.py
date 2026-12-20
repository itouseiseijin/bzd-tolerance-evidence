import unittest
import numpy as np
from demo import fit, residual, response, spectrum


class DemoTests(unittest.TestCase):
    def test_identifiability(self):
        self.assertAlmostEqual(response(1,1,.5,.6), response(1,1.4,.5,1))
        self.assertNotAlmostEqual(response(0,1,.5,.6), response(0,1.4,.5,1))

    def test_single(self):
        t = np.arange(50.)
        p, pred = fit(t, np.exp(-t/9), 1)
        self.assertAlmostEqual(p[0], 9, places=5)
        self.assertAlmostEqual(pred(0), 1)

    def test_two(self):
        t = np.arange(61.)
        y = residual(t, 3, 20, .55)
        p, pred = fit(t[:36], y[:36], 2)
        np.testing.assert_allclose(p, [3,20,.55], rtol=1e-4)
        np.testing.assert_allclose(pred(t[36:]), y[36:], atol=1e-5)

    def test_psd(self):
        t = np.arange(1024)/128
        x = np.sin(2*np.pi*10*t) + .6*np.sin(2*np.pi*20*t)
        f, power = spectrum(x, 128)
        for hz in (10,20):
            mask = abs(f-hz) < 2
            self.assertEqual(f[mask][power[mask].argmax()], hz)
        self.assertAlmostEqual(power.sum()*(f[1]-f[0]), np.var(x))

    def test_bad_data(self):
        with self.assertRaises(ValueError):
            spectrum([0, 1], 128)
        with self.assertRaises(ValueError):
            fit([0,1,2,2,4], np.ones(5), 1)
        with self.assertRaises(ValueError):
            fit(np.arange(5), [1,2,3,4,np.nan], 2)
