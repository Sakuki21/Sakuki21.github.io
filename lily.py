import math
from lily_screen import Screen, grid, mix, ease, smooth, dot, rotate, along, project

WORD = "для тебя "
TEPALS = [(3, 1.09, .148), (3, 1.13, .165)]         # (доли, длина, полуширина)
STAMENS = 6
LEAVES = [(.64, 0.22, .86), (.80, math.pi + 0.12, .80), (.52, -0.52, .56)]
BRACTS = [(0.45, .36), (2.55, .33), (4.70, .34)]      # прицветники под чашечкой
LIGHT = (-0.40, -0.42, 0.82)

def tepal(whorl, i, u, v, bloom):
    k, length, width = TEPALS[whorl]
    phi = 2 * math.pi * i / k + whorl * math.pi / 3
    tilt = mix(0.05, 0.93 - whorl * 0.05, ease(bloom))
    curl = mix(-0.03, 1.44 + whorl * 0.10, ease(bloom))
    tilt += 0.050 * math.sin(i * 1.63 + 1.1) * bloom   # лёгкая асимметрия долей
    curl += 0.060 * math.sin(i * 2.71 + 0.2) * bloom
    length *= 1 + 0.040 * math.sin(i * 2.17 + 0.4) * bloom
    a = tilt + curl * u ** 1.7
    ruffle = 1 + 0.075 * smooth(0.28, 0.70, u) * math.sin(17 * u + i * 1.9 + 0.5)
    hw = width * 2.38 * u ** 0.55 * (1 - u) ** 0.72 * ruffle   # волнистый край
    cup = mix(2.40, 0.28, ease(bloom)) * (1 - 1.05 * u)
    return rotate(phi, along(u * length, a), v * hw, cup * v * v)

def shade(normal):
    diffuse = max(0.0, dot(normal, LIGHT))
    rim = (1 - abs(normal.y)) ** 2 * 0.35
    return 0.10 + 0.62 * diffuse + rim

def petal(shade, whorl, i, u, v, bloom):
    r, g, b = shade * 255, shade * 124, shade * 160
    if whorl == 0:                                     # внешний круг жемчужнее
        r, g, b = mix(r, 255, .05), mix(g, 234, .05), mix(b, 226, .05)
    vein = 0.035 + 0.095 * (0.5 + 0.5 * math.cos(v * math.pi * 4.6 + i * 0.4)) ** 3
    vein *= smooth(0.10, 0.38, u) * (1 - 0.55 * smooth(0.72, 1.0, u))
    r, g, b = mix(r, 255, vein), mix(g, 178, vein * .85), mix(b, 198, vein * .90)
    mid = 0.44 * math.exp(-v * v * 95) * smooth(0.08, 0.30, u)
    mid *= (1 - 0.40 * smooth(0.70, 1.0, u))           # светлая центральная жилка
    r, g, b = mix(r, 255, mid), mix(g, 214, mid * .82), mix(b, 206, mid * .78)
    throat = max(0.0, 1 - u / 0.46) ** 2 * 0.86 * bloom    # золотистый зев
    r, g, b = mix(r, 255, throat), mix(g, 190, throat), mix(b, 106, throat)
    if bloom > 0.45 and 0.06 < u < 0.45 and abs(v) < 0.86:
        dark = math.sin(i * 12.9898 + int(u * 54) * 78.233 + int((v + 1) * 18) * 37.719)
        if dark * 43758.5453 % 1 > 0.85:                # крапинки у зева
            r, g, b = mix(r, 92, .72 * bloom), mix(g, 10, .72 * bloom), mix(b, 48, .72 * bloom)
        dust = math.sin(i * 31.7 + int(u * 72) * 12.37 + int((v + 1) * 26) * 91.71)
        if dust * 43758.5453 % 1 > 0.90:                # золотая пыльца на крапинках
            r, g, b = mix(r, 255, .5 * bloom), mix(g, 204, .5 * bloom), mix(b, 112, .5 * bloom)
    edge = min(1.0, smooth(0.80, 0.98, abs(v)) * 1.55 + smooth(0.70, 1.0, u))
    edge *= 0.40 + 0.60 * bloom                        # жемчужная кайма и кончик
    return mix(r, 255, edge), mix(g, 234, edge), mix(b, 232, edge)

def stamen(i, t):
    psi = 2 * math.pi * i / STAMENS + math.pi / 6
    ext = ease((t - 1.45) / 1.9)
    reach = mix(0.07, 0.38 + 0.03 * math.sin(i * 1.31 + 0.4), ext)
    lift = mix(0.10, 0.46 + 0.03 * math.cos(i * 2.13 + 0.3), ext)
    bend = 0.04 * ext * ext * math.sin(i * 1.7 + 0.6 + t * 0.45)
    filament = arc(psi, bend, reach, lift)             # нить: к пыльнику розовеет
    anther = ellipsoid(0.156 * ext, 0.054 * ext, tilt=-0.42, groove=0.17, dust=0.16)
    return rotate(psi, along(filament, lift), anther)  # бороздка и крупинки пыльцы

def pistil(t):
    ext = ease((t - 1.30) / 1.8)
    style = tube(0.02, 0.02 + 0.56 * ext, r0=0.034, r1=0.022, ribs=3)
    stigma = lobes(3, radius=0.08 * ext)               # трёхлопастное рыльце
    return style + stigma

def foliage(screen, t, stem):
    grow = ease((t - 0.20) / 1.45)
    for k in range(34):                                # стебель: рёбрышки и крапинки
        p = stem(k / 34 * grow)
        screen.tube(p, radius=0.052 - 0.018 * k / 34, ribs=3, spots=0.10, tint=(148, 74, 112))
    for s, phi, length in LEAVES:                      # листья: жилка и светлая кайма
        screen.leaf(stem(s), phi, length * ease((t - 0.42) / 1.5), veins=True, wave=t)
    open_ = smooth(0.10, 0.95, ease((t - 0.6) / 2.3))
    for phi, length in BRACTS:                         # прицветники отгибаются при цветении
        fol = length * mix(0.78, 1.0, open_)
        screen.leaf(stem(0.018), phi, fol, cup=mix(1.40, 1.05, open_))

def render(screen, t):
    zbuf = {}
    for whorl, (k, _, _) in enumerate(TEPALS):
        for i in range(k):
            e = ease((t - (0.95 + whorl * 0.16 + i * 0.05)) / 1.65)
            for u, v in grid(62, 58):
                p, n = tepal(whorl, i, u, v, e), normal(whorl, i, u, v, e)
                x, y, depth = project(p, yaw=t * 0.45)
                if depth < zbuf.get((x, y), math.inf):
                    zbuf[(x, y)] = depth
                    ch = WORD[(x + y * 3) % len(WORD)]
                    screen.put(x, y, ch, petal(shade(n), whorl, i, u, v, e))
    for i in range(STAMENS):
        screen.put(*project(stamen(i, t), yaw=t * 0.45), gold(0.86))
    screen.put(*project(pistil(t), yaw=t * 0.45), cream_green(0.78))
    foliage(screen, t, stem)
    for m in pollen(22, t):                            # золотая пыльца в воздухе
        screen.speck(m.x, m.y, m.size, m.alpha)
    screen.glow(radius=5, strength=0.55)

def dissolve(screen, t):
    for p in screen.particles():
        p.x += (p.vx + 60) * dt
        p.y += math.sin(t * 3 + p.phase) * 18 * dt
        p.fade(1.7)

def main():
    screen = Screen(title="для тебя:")
    while screen.open:
        t = screen.time % 15
        render(screen, t) if t < 10.9 else dissolve(screen, t)
        screen.flip(fps=60)

if __name__ == "__main__":
    main()
