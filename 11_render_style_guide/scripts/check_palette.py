#!/usr/bin/env python3
"""
check_palette.py - validate a style.json palette against the style's value/chroma rules (04_PALETTE.md).

Hue is free (that is what changes per project). Lightness (CIE L*) and chroma (C*) per ROLE are not:
they are what keep the image pastel, light, and readable. Prints each role with L*, C*, hue and PASS/FIX.

usage: python3 -I check_palette.py palettes/my_project.json
"""
import json, math, sys

# role: (L* min, L* max, C* min, C* max)
RULES = {
    "paper":         (97, 100, 0, 4),
    "sky":           (91, 98, 0, 10),
    "ceiling":       (91, 97, 0, 9),
    "white_wall":    (93, 98.5, 0, 9),
    "floor":         (76, 88, 3, 14),
    "masonry":       (84, 93, 0, 9),
    "glass":         (85, 95, 0, 9),
    "massing":       (85, 94, 0, 10),
    "structure":     (60, 76, 12, 32),
    "accent_wall":   (50, 70, 10, 30),
    "furniture":     (50, 68, 8, 24),
    "soil":          (20, 35, 2, 16),
    "light_housing": (24, 40, 0, 5),
    "light_lens":    (95, 100, 0, 10),
    "ink":           (14, 30, 0, 12),
}

def lab(hexs):
    h = hexs.lstrip("#"); rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    X = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    Y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    Z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    L = 116 * f(Y) - 16; a = 500 * (f(X) - f(Y)); b = 200 * (f(Y) - f(Z))
    return L, math.hypot(a, b), (math.degrees(math.atan2(b, a)) + 360) % 360

def main():
    roles = json.load(open(sys.argv[1]))["roles"]
    bad = 0
    print(f"{'role':14s} {'hex':8s} {'L*':>6s} {'C*':>6s} {'hue':>5s}  verdict")
    for k, v in roles.items():
        L, C, h = lab(v)
        r = RULES.get(k)
        if r is None: verdict = "(no rule)"
        else:
            msg = []
            if L < r[0]: msg.append(f"lighter: L* >= {r[0]}")
            if L > r[1]: msg.append(f"darker: L* <= {r[1]}")
            if C < r[2]: msg.append(f"more colour: C* >= {r[2]}")
            if C > r[3]: msg.append(f"greyer: C* <= {r[3]}")
            verdict = "PASS" if not msg else "FIX (" + "; ".join(msg) + ")"
            bad += bool(msg)
        print(f"{k:14s} {v:8s} {L:6.1f} {C:6.1f} {h:5.0f}  {verdict}")
    # relationships that matter more than any single colour
    L = {k: lab(v)[0] for k, v in roles.items()}
    checks = [("ceiling", ">", "floor", "the ceiling must be the brightest big plane, brighter than the floor"),
              ("floor", ">", "accent_wall", "the accent field must be darker than the floor"),
              ("structure", ">", "furniture", "structure should read lighter than furniture/planters"),
              ("furniture", ">", "soil", "soil must be clearly darker than its planter")]
    for a, op, b, why in checks:
        if a in L and b in L and not L[a] > L[b] + 3:
            print(f"FIX relationship: {a} vs {b}: {why}"); bad += 1
    print("palette OK" if not bad else f"{bad} thing(s) to fix")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
