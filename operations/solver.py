from math import exp, log1p
from models.body import Body, Point, Trajectory


def velocity(t, p):
    # В v1 = -A(t)*x два минуса сокращаются.
    return Point(log1p(t)*p.x, exp(-t)*p.y)


def step(t, p, h, field=velocity):
    """Таблица Бутчера № 5. k1, k2, k3 имеют размерность скорости."""
    k1 = field(t, p)
    k2 = field(t + 2*h/3, p.shift(k1, 2*h/3))
    stage3 = p.shift(k1, -h/3).shift(k2, h)
    k3 = field(t + 2*h/3, stage3)
    return p.shift(k1, h/4).shift(k2, h/2).shift(k3, h/4)


def integrate(body: Body, n=100):
    if n <= 0 or n % 5:
        raise ValueError("Число шагов должно быть положительным и кратным пяти")
    times = [i/n for i in range(n+1)]
    paths = []
    for p in body.grid():
        points = [p]
        for t in times[:-1]:
            points.append(step(t, points[-1], 1/n))
        paths.append(Trajectory(times, points))
    return paths


def exact(t, p):
    """Точное решение для независимой проверки."""
    return Point(p.x*exp((1+t)*log1p(t)-t), p.y*exp(1-exp(-t)))


def streamline(t, p, x):
    """Ордината линии тока через p при фиксированном t > 0."""
    return p.y*(x/p.x)**(exp(-t)/log1p(t))
