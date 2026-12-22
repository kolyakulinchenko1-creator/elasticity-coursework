from math import hypot
from PIL import Image, ImageDraw, ImageFont
from models.body import Point
from operations.solver import streamline, velocity

NAVY, BLUE, RED = "#19364b", "#006e86", "#bf4624"
GRID, GREY = "#dde5ea", "#547083"


def font(size):
    for name in ("arial.ttf", "DejaVuSans.ttf", "Arial.ttf", "LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise OSError("Установите Arial или DejaVu Sans для кириллицы")


class Plot:
    """Общая область 0 ≤ x ≤ 9, 0 ≤ y ≤ 7. Обе оси в одном масштабе."""
    def __init__(self, title):
        self.image = Image.new("RGB", (1100, 900), "white")
        self.d = ImageDraw.Draw(self.image)
        self.label(80, 40, title, NAVY, 37)
        for i in range(10):
            self.d.line((85+i*105, 95, 85+i*105, 830), GRID if i else NAVY, 2)
            self.label(85+i*105, 861, str(i), GREY, 28, "mm")
        for j in range(8):
            self.d.line((85, 830-j*105, 1030, 830-j*105), GRID if j else NAVY, 2)
            self.label(55, 830-j*105, str(j), GREY, 28, "mm")
        self.label(1052, 830, "x", NAVY)
        self.label(36, 48, "y", NAVY)

    def label(self, x, y, text, color, size=30, anchor="lm"):
        self.d.text((x, y), text, color, font(size), anchor=anchor)

    @staticmethod
    def xy(p):
        return round(85+105*p.x), round(830-105*p.y)

    def line(self, points, color, width=5):
        if len(points) > 1:
            self.d.line([self.xy(p) for p in points], color, width, joint="curve")

    def dot(self, p, color, r=8):
        x, y = self.xy(p)
        self.d.ellipse((x-r, y-r, x+r, y+r), color, "white", 2)

    def arrow(self, p, q, color, head=11):
        x, y = self.xy(q)
        a, b = self.xy(p)
        length = hypot(x-a, y-b)
        if length < 2:
            return
        u, v = (x-a)/length, (y-b)/length
        h = min(head, length*0.65)
        self.d.line((a, b, x, y), color, 3)
        self.d.polygon([(x, y), (x-h*u-h*v/2, y-h*v+h*u/2),
                        (x-h*u+h*v/2, y-h*v-h*u/2)], color)

    def body(self, paths, k, color):
        self.line([paths[i].points[k] for i in (0, 6, 34, 28, 0)], color)
        for path in paths:
            self.dot(path.points[k], color, 6)

    def flow(self, t, p, color, width):
        # Начинаем около оси и обрезаем кривую по верхней границе.
        curve = []
        for i in range(1, 901):
            x = i/100
            y = streamline(t, p, x)
            if y > 7:
                break
            curve.append(Point(x, y))
        self.line(curve, color, width)
        if len(curve) > 50:
            i = int(0.83*len(curve))
            self.arrow(curve[i-16], curve[i], color, 14)


def pair(path, k):
    t, p = path.times[k], path.points[k]
    time = f"t = {t:g}".replace(".", ",")
    left = Plot("Поле скоростей     " + time)
    right = Plot("Линии тока     " + time)
    for i in range(14):
        for j in range(10):
            a = Point(.3+.6*i, .4+.6*j)
            left.arrow(a, a.shift(velocity(t, a), .105), BLUE)
    for i in range(1, 12):
        right.flow(t, Point(9, i*.6), "#75aeb9", 3)
    for i in range(1, 15):
        right.flow(t, Point(i*.6, 7), "#75aeb9", 3)
    right.flow(t, p, BLUE, 6)
    for plot in (left, right):
        plot.line(path.points, RED, 6)
        plot.dot(p, NAVY, 11)
    result = Image.new("RGB", (2200, 900), "white")
    result.paste(left.image)
    result.paste(right.image, (1100, 0))
    return result


def draw_all(paths, out):
    center = paths[17]
    n = len(center.times)-1
    shape = Plot("Форма тела")
    shape.label(485, 42, "●  t = 0", BLUE)
    shape.label(775, 42, "●  t = 1", RED)
    shape.body(paths, 0, BLUE)
    shape.body(paths, n, RED)
    shape.image.save(out / "shape.png")

    tracks = Plot("Траектории углов и центра")
    for i in (0, 6, 28, 34, 17):
        pts = paths[i].points
        color = RED if i == 17 else BLUE
        tracks.line(pts, color)
        tracks.dot(pts[0], color)
        tracks.arrow(pts[-6], pts[-1], color, 16)
    tracks.image.save(out / "tracks.png")

    for k in (n//5, 3*n//5, n):
        pair(center, k).save(out / f"field_{k}.png")

    k = 3*n//5
    p = center.points[k]
    graph = Plot("Сравнение при t = 0,6")
    graph.flow(center.times[k], p, BLUE, 6)
    graph.line(center.points, RED, 7)
    graph.dot(p, NAVY, 11)
    graph.label(120, 155, "Линия тока", BLUE)
    graph.label(120, 205, "Траектория центра", RED)
    graph.label(605, 501, "C", NAVY)
    graph.image.save(out / "compare.png")

    frames = []
    for k in range(0, n+1, 2):
        frame = Plot(f"Движение тела     t = {center.times[k]:.2f}".replace(".", ","))
        frame.body(paths, 0, "#a9bec8")
        frame.body(paths, k, BLUE)
        frame.line(center.points[:k+1], RED)
        frame.dot(center.points[k], RED, 10)
        frames.append(frame.image.resize((660, 540), Image.Resampling.LANCZOS))
    frames[0].save(out / "motion.gif", save_all=True, append_images=frames[1:],
                   duration=[90]*(len(frames)-1)+[1300], loop=0)
