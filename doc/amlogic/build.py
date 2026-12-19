"""Rebuild the A113D V1.1 mechanical reference from the supplied DXF and STEP.
All design coordinates in mm from the PCB left, front and top planes.
"""

import argparse
from pathlib import Path

import cadquery as cq
import ezdxf

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1] / "3d"
SOURCE = HERE.parent / "amlogic-model.step"
DXF = HERE.parent / "amlogic drawing.dxf"
# The DXF includes the protruding connectors. Its extents are not the PCB extents.
DXF_ORIGIN = (159.8824455657918, 71.7532858987826)
# Step assembly instance order for this particular Onshape export.
source = cq.importers.importStep(str(SOURCE)).val().Solids()
assert len(source) == 20
board = source[12].BoundingBox()
assert abs(board.xlen - 110) < 0.001 and abs(board.ylen - 100) < 0.001
datum = cq.Vector(board.xmin, board.ymin, board.zmax)
s = [part.translate(-datum) for part in source]
pcb = s[12]
drawing = ezdxf.readfile(DXF).modelspace()
circles = {
    (
        round(c.dxf.center.x - DXF_ORIGIN[0], 3),
        round(c.dxf.center.y - DXF_ORIGIN[1], 3),
        round(c.dxf.radius, 3),
    )
    for c in drawing.query("CIRCLE")
}
mounts = sorted(c for c in circles if c[2] in (1.5, 1.75))
assert len(mounts) == 5
step_holes = {
    (round(e.arcCenter().x, 3), round(e.arcCenter().y, 3), round(e.radius(), 3))
    for e in pcb.Edges()
    if e.geomType() == "CIRCLE" and abs(e.arcCenter().z) < 0.001
}
assert set(mounts) <= step_holes

green = "075442"
black, graphite, ceramic = "202329", "38393c", "473d38"
metal, tin, gold, white = "b8bfc2", "919b9f", "dba748", "ede7d2"
LED_HEIGHT = 10.0  # Measured from the top PCB surface, including the gap
LED_GAP = 1.75  # Estimated from IMG_1336
CAP_HEIGHT = 12.57  # Installed EC2 and EC3 height above the PCB, including markings
parts = {}
drills = []


def box(x, y, z, w, d, h, r=0):
    """Rectangular body centered in XY, based at z, with optional corner radius."""
    q = cq.Workplane("XY").box(w, d, h, centered=(True, True, False))
    if r:
        q = q.edges("|Z").fillet(r)
    return q.val().translate((x, y, z))


def cyl(x, y, z, r, h):
    return cq.Solid.makeCylinder(r, h, (x, y, z))


def front(x, y, z, r, length):
    return cq.Solid.makeCylinder(r, length, (x, y, z), (0, -1, 0))


def add(name, shape, color):
    if isinstance(shape, list):
        shape = cq.Compound.makeCompound(shape)
    assert shape.isValid() and name not in parts, name
    parts[name] = (shape, color)


def bore(x, y, r):
    drills.append(cyl(x, y, -2, r, 2.5))


def ring(x, y, r, R):
    return cyl(x, y, 0, R, 0.025).cut(cyl(x, y, -0.01, r, 0.05))


def step_part(name, i, color, radius, lift=0):
    # Use each pin end face to locate its board clearance. These holes are
    # inferred for mechanical visualization only, never for manufacturing.
    # Align to the through-hole rows in IMG_1335. Keep the STEP pin pitch.
    shift = {16: 1.2, 15: 0.45, 3: 0.34}.get(i, 0)
    body = s[i].translate((0, shift, lift))
    if i == 16:
        # No pair of locating-post holes on this six-pin power socket.
        body = body.cut(box(99, 87, -4, 17, 5, 4))
    for f in body.Faces():
        if f.geomType() == "PLANE" and f.BoundingBox().zmax < -1 and f.normalAt().z < -0.99:
            p = f.Center()
            bore(p.x, p.y, radius)
    add(name, body, color)


def connectors(populate_j2):
    for label, i, r in [
        ("JP2", 0, 0.51),
        ("JP1", 8, 0.51),
        ("J4", 19, 0.51),
        ("J10", 14, 0.43),
        ("CH0", 3, 0.43),
        ("CH1", 7, 0.43),
        ("CH2", 5, 0.43),
    ]:
        step_part(label, i, black if i in (0, 8, 19) else white, r)
    if populate_j2:
        step_part("J2", 15, black, 0.51)
    else:
        pads = []
        for i in range(6):
            x = 8.27 + i * 2.54
            bore(x, 78.593, 0.51)
            pads.append(ring(x, 78.593, 0.51, 0.88))
        add("J2 unpopulated", pads, tin)
    # J1 has two 0.2 mm molded ribs below the original seating plane.
    step_part("J1 power", 16, white, 1.02, lift=0.2)
    # Restore the original library geometry where the translated B-reps fail
    # validation. Keep the capacitor bases and leads seated on the PCB.
    cap = cq.importers.importStep(str(next(LIB.glob("CAP-SMD_BD10.0-*.step")))).val().Solids()[0]
    # Extend the straight section of the can, preserving the 0.2 mm rolled rim.
    lower = cap.translate((0, 0, 1.2)).intersect(box(0, 0, 0, 14, 14, 10))
    upper = (cq.Workplane("XY", origin=(0, 0, 10)).circle(5).extrude(CAP_HEIGHT - 10)
             .edges(">Z").fillet(0.2).val())
    stripe = cyl(0, 0, CAP_HEIGHT - 0.015, 4.72, 0.015).intersect(
        box(4, 0, CAP_HEIGHT - 0.02, 4, 10, 0.03)
    )
    can = lower.fuse(upper).clean().cut(stripe)
    assert abs(can.BoundingBox().zmax - CAP_HEIGHT) < 1e-5
    assert abs(can.BoundingBox().zmin) < 1e-5
    above = box(55, 50, 0, 130, 130, 20)
    for n, (x, y, r) in enumerate(sorted(c for c in circles if c[2] == 5), 2):
        assert abs(x - [64.85, 83.05][n - 2]) < 0.01 and abs(y - 78.15) < 0.01
        add(f"EC{n} 330uF", can.translate((x, y, 0)), metal)
        add(f"EC{n} stripe", stripe.translate((x, y, 0)), "992b55")
    usb = cq.importers.importStep(str(next(LIB.glob("MICRO-USB-SMD_*.step")))).val().Solids()
    add("J6 insert", usb[0].translate((27.35, 1.9, 1.225)), black)
    add("J6 shell", usb[1].translate((27.35, 1.9, 1.225)).intersect(above), metal)
    for x in (25.35, 29.35):
        bore(x, 3.8, 0.42)
    # J5 shell extents from STEP. IMG_1336 shows the latch at the top,
    # contact row at the bottom and two corner light pipes.
    jack = (
        s[13]
        .cut(box(56, 3.65, 1.55, 12.4, 12, 7.6))
        .cut(box(56, 3.65, 9, 8.6, 12, 2.8))
        .cut(box(56, -1.5, 11.7, 5.2, 1.6, 1.6))
    )
    for x, color in [(50.45, "deaa30"), (61.55, "64944c")]:
        jack = jack.cut(box(x, -0.8, 9.6, 2.35, 3, 2.25, 0.12))
        add("J5 light pipe " + str(x), box(x, -0.7, 9.65, 2.25, 2.8, 2.15, 0.15), color)
    add("J5 Ethernet shield", jack, metal)
    add("J5 socket liner", box(56, 9.45, 1.55, 12.4, 0.2, 7.6), black)
    add(
        "J5 contacts",
        [box(56 + (i - 3.5) * 1.02, 5.1, 1.55, 0.42, 8.4, 0.36) for i in range(8)],
        gold,
    )
    add("J5 locating posts", [tail(x, 3.2, 1.53, 3.1) for x in (49.65, 62.35)], black)
    add("J5 shield tabs", [tail(x, 6.95, 0.86, 3.25) for x in (47.85, 64.05)], tin)
    add(
        "J5 signal tails",
        [tail(56 + (i - 3.5) * 1.02, 5.86 if i % 2 == 0 else 7.72, 0.24, 2.95) for i in range(8)]
        + [tail(x, 12.33, 0.24, 2.9) for x in (49, 51.3, 60.4, 62.7)],
        tin,
    )
    # The four solder joints put the light pipes at x=87. The housing is raised
    # above the board. LED_HEIGHT is the measured overall installed height.
    add("Stacked indicator housing", box(87, 4.2, LED_GAP, 4.5, 9, LED_HEIGHT - LED_GAP, 0.16), black)
    add(
        "Indicator leads",
        [tail(x, y, 0.25, 2.95, LED_GAP) for x in (85.73, 88.27) for y in (5, 7.54)],
        tin,
    )
    for label, z, color in [
        ("green", LED_HEIGHT - 6.45, "38ab60"),
        ("red", LED_HEIGHT - 1.95, "dc3923"),
    ]:
        add(
            "Indicator " + label,
            front(87, -0.3, z, 1.5, 1.5).fuse(cq.Solid.makeSphere(1.5, (87, -1.8, z), (0, -1, 0))),
            color,
        )


def tail(x, y, r, depth, top=0):
    bore(x, y, r + 0.1)
    return cyl(x, y, -depth, r, depth + top)


def fans():
    # Saved HC-2510-4AW dimensions and offsets. Photo shows overhang at rear.
    # The 3.11 mm magnitude in the old worksheet is treated as an overhang.
    # The unused alternate terminal pattern is visible from below.
    fan_pads = []
    for n, x in enumerate([79.86, 69.26, 58.26, 47.66], 1):
        for u in (x + 3.0, x + 7.16):
            for v in (87.0, 92.5):
                if n > 2:
                    bore(u, v, 1)
                    fan_pads.append(ring(u, v, 1, 1.32).translate((0, 0, -1.625)))
                else:
                    fan_pads.append(cyl(u, v, -1.69, 1.24, 0.09))
        center = x + 5.08
        y = 103.11 - 11.6
        base = box(center, y + 1.6, 0, 10.16, 3.2, 5.8, 0.12)
        tongue = box(center, y + 7.4, 0, 7.5, 8.4, 1.6, 0.32)
        pins = []
        for k in range(4):
            px = x + 1.27 + 2.54 * k
            bore(px, 89.9, 0.52)
            base = base.cut(box(px, y + 1.6, 2.26, 0.68, 3.6, 0.68))
            post = box(px, 89.9, -3.4, 0.64, 0.64, 6.32)
            pin = box(px, (89.9 + y + 11.3) / 2, 2.28, 0.64, y + 11.3 - 89.9, 0.64)
            pins.append(post.fuse(pin).clean())
        add(f"FAN{n} insulator", base.fuse(tongue).clean(), white)
        add(f"FAN{n} pins", pins, metal)
    add("Alternate fan pads", fan_pads, tin)


def controls():
    # The button fronts and their paired anchoring tabs are separate references.
    for label, x, face, reach, row in [("S1", 39.4, 2.7, 5.4, 7.7), ("S2", 78.05, 1.4, 1.35, 6.6)]:
        add(label + " case", box(x, face + 2.55, 0.85, 6.6, 4.6, 5.95, 0.22), black)
        frame = box(x, face + 0.125, 0.85, 6.6, 0.25, 5.95, 0.04).cut(
            front(x, face + 0.3, 3.85, 1.91, 0.36)
        )
        for dx in (-2.12, 2.12):
            for z in (1.65, 6):
                frame = frame.cut(front(x + dx, face + 0.3, z, 0.6, 0.36))
        add(
            label + " frame",
            [frame] + [box(x + dx, face + 2.55, 0.85, 0.2, 4.6, 5.95) for dx in (-3.4, 3.4)],
            metal,
        )
        add(label + " actuator", front(x, face + 0.25, 3.85, 1.78, reach + 0.25), graphite)
        add(
            label + " pins",
            [tail(x + dx, row - 2.55, 0.32, 3, 0.85) for dx in (-2.25, 2.25)]
            + [tail(x + dx, row, 0.48, 3.12, 0.85) for dx in (-3.45, 3.45)],
            tin,
        )


def components():
    # Reference packages, not manufacturer CAD. Width, depth, height in mm.
    for name, x, y, w, d, h in [
        ("U8 A113D", 49.25, 59.2, 13.1, 13.1, 1.6),
        ("U13", 66.1, 56.35, 13.5, 7.65, 1.35),
        ("U9 memory", 87.8, 31.3, 18.15, 11.85, 1.25),
        ("U10", 54.6, 35.55, 4.8, 4.8, 1),
        ("T1 magnetics", 55.95, 22.3, 12.7, 7.1, 6.2),
    ]:
        add(name, box(x, y, 0, w, d, h, 0.18), black)
        add(name + " index", cyl(x - w / 2 + 0.8, y - d / 2 + 0.8, h, 0.22, 0.01), tin)
    add(
        "U9 leads",
        [
            box(87.8 + side * 9.5, 31.3 + (i - 11.5) * 0.5, 0, 0.85, 0.24, 0.5)
            for side in (-1, 1)
            for i in range(24)
        ],
        tin,
    )
    add(
        "T1 leads",
        [
            box(55.95 + (i - 3.5) * 1.27, 22.3 + side * 4.25, 0, 0.45, 1.4, 1.1)
            for side in (-1, 1)
            for i in range(8)
        ],
        metal,
    )
    add("Crystal base", box(64.7, 35.5, 0, 3.2, 4, 1, 0.2), white)
    add("Crystal lid", box(64.7, 35.5, 1, 2.65, 3.45, 0.26, 0.24), gold)
    for label, x, y, size, h in [
        ("L1", 90.45, 59.95, 3.2, 2.1),
        ("L2", 28.1, 38.1, 3.2, 2.1),
        ("L3", 27.2, 55.9, 3.2, 2.1),
        ("L4", 90.65, 47.65, 4.1, 2.6),
        ("L10", 33.65, 67.7, 3.25, 2.1),
        ("L11", 16.2, 29.5, 3.3, 2.1),
    ]:
        add(label, box(x, y, 0, size, size, h, 0.42), ceramic)
    for label, x, y in [
        ("U1", 85.8, 63.2),
        ("U2", 11.3, 33.0),
        ("U3", 24.55, 33),
        ("U4", 24.6, 50.9),
        ("U5", 17.8, 66.9),
        ("U6", 85.7, 51.2),
        ("U7", 24.6, 60.4),
        ("U14", 23.6, 18.3),
    ]:
        add(label, box(x, y, 0, 1.65, 2.95, 1.25, 0.08), black)
        add(
            label + " leads",
            [
                box(x + side * 1.13, y + dy, 0, 0.6, 0.36, 0.55)
                for side in (-1, 1)
                for dy in (-0.95, 0, 0.95)
            ],
            tin,
        )
    for n, x in enumerate([95.5, 98.1, 92.9], 1):
        add("D" + str(n), box(x, 67.3, 0, 1.8, 3.15, 1.25, 0.13), graphite)
        add("D%d ends" % n, [box(x, y, 0, 1.8, 0.52, 1.0) for y in (65.465, 69.135)], metal)
    for i, (x, y, vertical) in enumerate(
        [
            (85.7, 68.15, 0),
            (85.6, 55.7, 0),
            (11.35, 37.9, 0),
            (19.85, 33.2, 1),
            (19.8, 51.1, 1),
            (69, 4.4, 1),
            (74.6, 79, 1),
        ]
    ):
        w, d = (1.65, 3.25) if vertical else (3.25, 1.65)
        add("Chip %d" % i, box(x, y, 0, w, d, 1.55, 0.12), ceramic if i != 5 else black)
        add(
            "Chip %d terminals" % i,
            [
                box(
                    x + (0 if vertical else side * 1.85),
                    y + (side * 1.85 if vertical else 0),
                    0,
                    0.45 if not vertical else w,
                    d if not vertical else 0.45,
                    1.42,
                )
                for side in (-1, 1)
            ],
            tin,
        )


def surface_details():
    # Approximate visible resistor and capacitor banks. Omit unoccupied sites.
    banks = [
        # x, y, count, step X, step Y, long axis along Y
        (8.3, 69.9, 4, 1.18, 0, True),
        (14.7, 69.9, 2, 1.18, 0, True),
        (22.4, 8.3, 10, 1.08, 0, True),
        (22.4, 9.9, 10, 1.08, 0, True),
        (20.2, 46.75, 8, 1.07, 0, True),
        (20.35, 29.0, 8, 1.12, 0, True),
        (49.2, 47.0, 15, 1.06, 0, True),
        (49.2, 45.25, 15, 1.06, 0, True),
        (49.3, 41.75, 9, 1.08, 0, True),
        (49.3, 39.85, 9, 1.08, 0, True),
        (49.4, 37.7, 5, 0, -1.08, False),
        (59.3, 38.45, 7, 0, -1.08, False),
        (74.4, 35.2, 6, 0, -1.08, False),
        (101, 36.5, 9, 0, -1.08, False),
        (43.4, 69.5, 10, 1.12, 0, True),
        (71.7, 70.5, 8, 1.12, 0, True),
        (82, 47.6, 4, 1.12, 0, True),
        (94.4, 46.5, 6, 1.22, 0, True),
    ]
    bodies, ends = [], []
    for x, y, n, dx, dy, vertical in banks:
        for k in range(n):
            u, v = x + dx * k, y + dy * k
            bodies.append(
                box(u, v, 0, 0.55, 0.7, 0.5) if vertical else box(u, v, 0, 0.7, 0.55, 0.5)
            )
            for a in (-0.46, 0.46):
                ends.append(
                    box(u, v + a, 0, 0.55, 0.22, 0.5)
                    if vertical
                    else box(u + a, v, 0, 0.22, 0.55, 0.5)
                )
    add("Passive banks", bodies, graphite)
    add("Passive terminations", ends, tin)
    # Copper strips follow the two routed board edges and the side notches.
    strips = []
    for x in [1.5, 108.5]:
        strip = pcb.intersect(box(x, 52.8, -0.025, 3.0, 92.8, 0.025)).translate((0, 0, 0.025))
        for u, v, r in mounts:
            if abs(u - x) < 5:
                strip = strip.cut(cyl(u, v, -0.02, r + 0.77, 0.1))
        strips.append(strip)
    add("Edge lands", strips, gold)


def underside():
    """Component centres read in the top-view datum after reversing IMG_1335.
    Sizes are package envelopes. Local z=0 is the PCB top, z=-1.6 its bottom.
    """
    # widths, depths, estimated projection and termination width
    packages = {
        "large": (3.4, 1.9, 1.75, 0.55),
        "mid": (2.15, 1.3, 1.25, 0.36),
        "small": (1.6, 0.82, 0.82, 0.28),
        "tiny": (1, 0.55, 0.55, 0.20),
        "bead": (2.45, 1.55, 1.35, 0.41),
    }
    # The last field rotates the long axis from X to Y.
    layout = [
        ("C125", 69.25, 17.35, "large", False),
        ("C142", 43.55, 43.25, "large", False),
        ("C141", 44.05, 45.45, "mid", False),
        ("C140", 44.05, 47.4, "mid", False),
        ("C53", 44.05, 49.1, "small", False),
        ("C52", 44.05, 50.5, "small", False),
        ("C1", 11.6, 31.8, "small", False),
        ("C10", 25.65, 50.8, "small", True),
        ("C9", 26.15, 32.85, "small", True),
        ("C101", 78.7, 30.2, "small", False),
        ("C25", 85.9, 62.2, "small", False),
        ("C21", 85.9, 50.1, "small", False),
        ("C121", 49.85, 30.2, "mid", True),
        ("FB2", 48.1, 30.2, "bead", True),
        ("C122", 46.4, 30.2, "mid", True),
        ("C124", 52.55, 26.5, "tiny", False),
        ("C118", 57.35, 33.45, "tiny", False),
        ("C117", 54.05, 33.1, "tiny", True),
        ("C120", 57.25, 36.2, "tiny", True),
        ("C123", 54.05, 38, "tiny", True),
        ("C119", 57.25, 38.15, "tiny", True),
    ]
    # Individual locations of the visible unlabeled decoupling components.
    # Cluster coordinates are in mm. No attempt to assign electrical values.
    for x, y, k, v in [
        (40.45, 57.7, "small", 1),
        (42.35, 53.9, "small", 1),
        (42.2, 58.1, "tiny", 1),
        (43.45, 58.1, "tiny", 1),
        (44.7, 58.1, "tiny", 1),
        (44.0, 54.8, "tiny", 1),
        (45.2, 54.8, "tiny", 1),
        (50.7, 56.4, "tiny", 1),
        (50.5, 51.9, "tiny", 1),
        (51.95, 52.0, "tiny", 1),
        (52.95, 51.2, "tiny", 1),
        (55.9, 54.6, "mid", 0),
        (51.35, 47.5, "small", 0),
        (50.8, 63.3, "small", 0),
        (46.35, 64.8, "tiny", 0),
        (46.35, 63.6, "tiny", 0),
        (61.55, 60.65, "small", 0),
        (61.45, 58.5, "tiny", 1),
        (62.5, 58.5, "tiny", 1),
        (63.4, 53.35, "small", 0),
        (62.85, 49.2, "small", 0),
        (69.9, 53.3, "small", 0),
        (65.55, 60.3, "tiny", 0),
        (67.7, 60.75, "tiny", 1),
        (69.55, 59.9, "tiny", 0),
        (69.55, 58.9, "tiny", 0),
        (69.55, 57.75, "tiny", 0),
        (70.8, 58.95, "tiny", 1),
        (72.15, 58.95, "tiny", 1),
        (63.85, 59.55, "tiny", 1),
        (66.2, 57.9, "tiny", 0),
        (66.3, 56.9, "tiny", 0),
        (61.1, 53.9, "tiny", 1),
        (64.85, 53.75, "tiny", 1),
        (65.95, 53.7, "tiny", 1),
        (67.35, 54.4, "tiny", 0),
        (67.35, 55.55, "tiny", 0),
        (67.35, 52.85, "tiny", 0),
        (69.8, 54.7, "tiny", 0),
        (71.95, 53.75, "tiny", 1),
        (72.95, 53.75, "tiny", 1),
        (74.1, 53.75, "tiny", 1),
        (72.05, 51.9, "tiny", 0),
        (72.05, 50.45, "tiny", 0),
        (70, 51.9, "tiny", 0),
        (70, 50.45, "tiny", 0),
        (66, 51.9, "tiny", 0),
        (66, 50.6, "tiny", 0),
        (62.55, 51.9, "tiny", 0),
        (62.55, 50.6, "tiny", 0),
        (60.55, 51.9, "tiny", 0),
        (64.55, 51.9, "tiny", 0),
    ]:
        layout.append((None, x, y, k, v))
    for x, y, n, pitch in [
        (47.8, 56.4, 6, 1.18),
        (46.7, 51.85, 3, 1.08),
        (50.45, 59.3, 3, 1.1),
        (51.3, 48.95, 3, 1.02),
        (51.6, 57.45, 2, 1.04),
    ]:
        layout.extend((None, x, y + j * pitch, "tiny", False) for j in range(n))
    ends, bank = [], []
    for ref, x, y, k, v in layout:
        w, d, h, e = packages[k]

        def ceramic_box(u, width):
            if v:
                return box(x, y + u, -1.6 - h, d, width, h)
            return box(x + u, y, -1.6 - h, width, d, h)

        body = ceramic_box(0, w - 2 * e)
        if ref:
            add("Bottom " + ref, body, graphite if k == "bead" else "aa8661")
        else:
            bank.append(body)
        ends.extend(ceramic_box(side * (w - e) / 2, e) for side in (-1, 1))
    add("Bottom decoupling", bank, "977e60")
    add("Bottom terminations", ends, metal)
    add(
        "Bottom mounting lands",
        [
            ring(x, y, r, r + 0.72 if r < 1.6 else 3.13).translate((0, 0, -1.625))
            for x, y, r in mounts
        ],
        gold,
    )
    add(
        "Bottom test lands",
        [
            ring(x, y, r, 0.73).translate((0, 0, -1.625))
            for x, y, r in sorted(step_holes)
            if r == 0.5
        ],
        gold,
    )
    rails = []
    for x in (1.5, 108.5):
        rail = pcb.intersect(box(x, 52.8, -1.6, 3, 92.8, 0.025)).translate((0, 0, -0.025))
        for u, v, r in mounts:
            if abs(u - x) < 5:
                rail = rail.cut(cyl(u, v, -1.65, r + 0.73, 0.1))
        rails.append(rail)
    add("Bottom edge lands", rails, gold)


def build(populate_j2=True):
    parts.clear()
    drills.clear()
    connectors(populate_j2)
    fans()
    controls()
    components()
    surface_details()
    underside()
    add("PCB A113D V1.1", pcb.cut(*drills), green)
    add(
        "Mounting annuli", [ring(x, y, r, r + 0.76 if r < 1.6 else 3.3) for x, y, r in mounts], gold
    )
    add("Test lands", [ring(x, y, r, 0.89) for x, y, r in sorted(step_holes) if r == 0.5], gold)
    assembly = cq.Assembly(name="A113D V1.1")
    for name, (shape, color) in parts.items():
        assembly.add(shape, name=name, loc=cq.Location(datum), color=cq.Color("#" + color))
    return assembly


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-j2", action="store_true", help="omit the six-pin header")
    args = parser.parse_args()
    assembly = build(not args.no_j2)
    target = HERE / ("amlogic-v1.1-rev4-no-j2.step" if args.no_j2 else "amlogic-v1.1-rev4.step")
    assembly.export(str(target))
    readback = cq.importers.importStep(str(target)).val()
    assert len(readback.Solids()) == sum(len(p.Solids()) for p, c in parts.values())
    assert readback.isValid()
    print(target, len(parts), "groups,", len(readback.Solids()), "valid solids")
