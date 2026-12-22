from pathlib import Path
import csv
from models.body import Rectangle, Point
from operations.solver import integrate
from operations.graphics import draw_all


def main():
    body = Rectangle(Point(4, 2), 3, 2)
    paths = integrate(body, 100)
    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    with (out / "points.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["point", "t", "x", "y"])
        for i, path in enumerate(paths):
            for t, p in zip(path.times, path.points):
                writer.writerow([i, t, p.x, p.y])
    draw_all(paths, out)
    print("Результаты:", out)


if __name__ == "__main__":
    main()
