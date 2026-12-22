import unittest
from models.body import Point, Rectangle
from operations.solver import exact, integrate, streamline, velocity

BODY = Rectangle(Point(4, 2), 3, 2)


def error(n):
    return max(max(abs(q.x-r.x), abs(q.y-r.y))
               for path in integrate(BODY, n)
               for t, q in zip(path.times, path.points)
               for r in [exact(t, path.points[0])])


class Checks(unittest.TestCase):
    def test_geometry(self):
        grid = BODY.grid()
        self.assertEqual(len(set(grid)), 35)
        self.assertEqual(grid[0], Point(2.5, 1))
        self.assertEqual(grid[-1], Point(5.5, 3))
        with self.assertRaises(ValueError):
            Rectangle(Point(1, 1), 2, 1)

    def test_times(self):
        path = integrate(BODY)[0]
        self.assertEqual(path.times[20::40], [0.2, 0.6, 1])
        with self.assertRaises(ValueError):
            integrate(BODY, 17)

    def test_accuracy(self):
        self.assertLess(error(100), 1e-6)

    def test_order(self):
        self.assertAlmostEqual(error(50)/error(100), 8, delta=0.5)

    def test_tangent(self):
        p = exact(0.6, BODY.center)
        v = velocity(0.6, p)
        self.assertEqual(streamline(0.6, p, p.x), p.y)
        h = 1e-5
        slope = (streamline(0.6, p, p.x+h)-streamline(0.6, p, p.x-h))/(2*h)
        self.assertAlmostEqual(slope, v.y/v.x)


if __name__ == "__main__":
    for n in (25, 50, 100, 200):
        print(n, error(n))
    unittest.main()
