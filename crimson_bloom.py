"""Crimson Bloom. Run with Python 3 and Tk to open the Turtle animation."""
import math
import time

DURATION = 12
LAYER_COUNTS = (24, 22, 20, 17, 14, 11, 8, 6, 5)
ROSE_COUNTS = (7, 7, 6, 6, 5, 5, 4, 4, 3)


def mix(a, b, fraction):
    return a + (b - a) * fraction


def ease(value):
    value = min(1, max(0, value))
    return value * value * (3 - 2 * value)


def petal(angle, root, tip, width, curl, side, start=0, stop=1):
    """Sample a curled centerline and its two tapered edges."""
    points = []
    for direction, positions in ((-1, range(13)), (1, range(12, -1, -1))):
        for step in positions:
            u = mix(start, stop, step / 12)
            radius = mix(root, tip, u)
            rotation = angle + curl * u * u
            half_width = width * math.sin(math.pi * u) ** 0.83
            x = radius * math.cos(rotation)
            y = radius * math.sin(rotation) * 0.86
            offset = (side + direction * (0.16 if side else 1)) * half_width
            points.append([
                round(x - math.sin(rotation) * offset, 2),
                round(y + math.cos(rotation) * offset * 0.86, 2),
            ])
    return points


def shape(ring, index, count, rose):
    angle = math.tau * index / count + ring * (0.46 if rose else 0.31)
    variation = math.sin(index * 5.31 + ring * 2.36)
    tip = (229 - 24 * ring) * (1 + variation * 0.035)
    root = tip * (0.22 if rose else 0.20)
    width = tip * (0.40 if rose else 0.125) + (1 if rose else 3)
    curl = (0.64 if rose else 0.36) + variation * 0.13
    return [
        petal(angle, root, tip, width, curl, 0),
        petal(angle, root, tip, width, curl, -0.63, 0.08, 0.98),
        petal(angle, root, tip, width, curl, 0.58, 0.26, 0.96),
        petal(angle, root, tip, width, curl, 0.28, 0.61, 0.97),
    ]


def geometry():
    petals = []
    for ring, count in enumerate(LAYER_COUNTS):
        rose_count = ROSE_COUNTS[ring]
        anchors = {round(i * count / rose_count): i for i in range(rose_count)}
        for index in range(count):
            rose_index = anchors.get(index)
            light = (1 + math.cos(math.tau * index / count + ring * 0.31 + 2.35)) / 2
            petals.append([
                shape(ring, rose_index, rose_count, True) if rose_index is not None else None,
                shape(ring, index, count, False),
                round(light, 3),
                ring,
            ])
    return petals


BALL_PALETTE = [(67, 0, 16), (152, 3, 31), (232, 20, 48), (255, 97, 112), (255, 213, 210)]
PETAL_COLORS = [(140, 2, 26), (83, 0, 20), (230, 17, 48), (255, 87, 106)]


def ball_layers():
    for i in range(36):
        u = i / 35
        color_index = u * 3.98
        k = int(color_index)
        color = tuple(round(mix(a, b, color_index - k))
                      for a, b in zip(BALL_PALETTE[k], BALL_PALETTE[k + 1]))
        yield (-46 * u, -52 * u, 139 * (1 - 0.95 * u), color)


def state(t):
    return ease((t - 0.9) / 3.0), ease((t - 5.0) / 4.0), 1 - ease((t - 10.9) / 1.1)


def pose(t, petals):
    bloom, morph, end = state(t)
    rotation = 0.33 * bloom + 0.47 * morph + 0.07 * math.sin(t * 1.4) * bloom
    c, s = math.cos(rotation), math.sin(rotation)
    for rose, mum, light, ring in petals:
        opening = ease(bloom * 1.42 - ring * 0.049)
        extra = ease((morph - 0.08 - ring * 0.017) / 0.83)
        if rose is None and extra < 0.002:
            continue
        scale = (0.48 + 0.52 * opening) * (1 if rose else 0.42 + 0.58 * extra)
        opacity = opening * end * (1 if rose else extra)
        if opacity < 0.002:
            continue
        for layer, (target, base) in enumerate(zip(mum, PETAL_COLORS)):
            source = rose[layer] if rose else target
            blend = morph if rose else 1
            points = []
            for (ax, ay), (bx, by) in zip(source, target):
                x, y = mix(ax, bx, blend) * scale, mix(ay, by, blend) * scale
                points.append((c * x - s * y, s * x + c * y))
            strength = 0.74 + 0.30 * light + 0.015 * ring
            shine = 0.47 + 0.53 * morph if layer == 3 else 1
            color = tuple(min(255, round(channel * strength * shine)) for channel in base)
            yield points, color, opacity


def run_turtle():
    import turtle

    screen = turtle.Screen()
    screen.setup(640, 680)
    screen.title("Crimson Bloom")
    screen.bgcolor("#160711")
    screen.tracer(0)
    canvas = screen.getcanvas()
    petals = geometry()
    start = time.monotonic()

    def frame():
        t = (time.monotonic() - start) % DURATION
        bloom, _, end = state(t)
        canvas.delete("bloom")
        sphere = max(1 - ease((bloom - 0.22) / 0.69), 1 - end)
        for x, y, radius, color in ball_layers():
            if sphere > 0.01:
                r = radius * (1 - 0.2 * bloom * end)
                shaded = tuple(round(mix(bg, channel, sphere))
                               for bg, channel in zip((22, 7, 17), color))
                canvas.create_oval(x-r, y-r, x+r, y+r, fill="#%02x%02x%02x" % shaded,
                                   outline="", tags="bloom")
        for points, color, opacity in pose(t, petals):
            if opacity < 0.46:
                continue
            coords = [value for point in points for value in point]
            canvas.create_polygon(*coords, fill="#%02x%02x%02x" % color,
                                  outline="", tags="bloom")
        canvas.create_text(0, -260, text="CRIMSON BLOOM", fill="#fff0e6",
                           font=("Georgia", 27), tags="bloom")
        canvas.create_text(0, 248, text="RED BALL   /   ROSE   /   CHRYSANTHEMUM",
                           fill="#efacb8", font=("Arial", 12), tags="bloom")
        screen.update()
        screen.ontimer(frame, 33)

    frame()
    screen.mainloop()


if __name__ == "__main__":
    run_turtle()
