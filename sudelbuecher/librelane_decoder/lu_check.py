#!/usr/bin/env python3
"""Core latch-up rules of the GF180MCU design manual, section 14.3.1 (not coded in the KLayout DRC deck), checked on
flattened layouts. The owner (2026-12-03, via the coordinator, migration 67245e31): "DOUBLE GUARD RING MAY BE
EXCESSIVE"; where a ring is dropped, the PDK latch-up rule is quoted. Rules for MV (5 / 6 V) devices outside DNWELL:

  LU.3  max. LVPWELL (Psub) tap outside DNWELL space to every point on the boundary of NCOMP outside NWELL/DNWELL:
        MV 15 um (LV 15 / 30 / 50 um by the NWELL-to-NCOMP space y)
  LU.4  max. Nwell tap space to every point on the boundary of PCOMP inside Nwell: MV 15 um
  LU.7* maximize the contacts in substrate and well taps; total contact area over the channel area generating
        substrate current (Poly2 intersecting COMP) should be more than 3 % (guideline, not coded)

Per cell: the largest distance from a point on the boundary of an NMOS (PMOS) diffusion to the nearest substrate
(n-well) tap of the same cell, and the tap contact area over the gate area. A cell without a tap of one kind gets its
tie-down from the block (the stretto stage), and its row says so; the block is then checked as a whole.

Diffusion under Latchup_MK (137/5: pad output devices, ESD diodes) falls under the I/O latch-up rules IO.1-IO.4,
not LU.3 / LU.4 (coordinator, 2026-12-03): it is left out of the LU.3 / LU.4 / LU.7 figures and reported in a row of
its own (area per region; IO.1-IO.4 are not checked here). --with-latchup-mk keeps the earlier behaviour (counted).

    python3 scripts/l2_slot/lu_check.py [--with-latchup-mk] <gds> [...] > table.md
    python3 scripts/l2_slot/lu_check.py [--with-latchup-mk] --per-well <gds>     # per n-well and the substrate
A closing **Verdict** line counts separately: LU.3 / LU.4 distances over the MV limit and regions without a tap
(rules), and LU.7 ratios below 3 % (a guideline: "This is a guideline only"); a "(< 3 %)" in the table is a
guideline shortfall, not "ok" (task V row 4, 4 Dec).
"""
import math
import os
import sys

import klayout.db as kdb

COMP, NWELL, POLY2, PPLUS, NPLUS, CONT, DNWELL = (22, 0), (21, 0), (30, 0), (31, 0), (32, 0), (33, 0), (12, 0)
LATCHUP_MK = (137, 5)
WITH_MK = False      # --with-latchup-mk: count Latchup_MK diffusion under LU.3 / LU.4 (the earlier behaviour)
LIMIT_MV = 15.0
STEP = 0.25


def region(ly, top, ln):
    li = ly.find_layer(*ln)
    return kdb.Region(top.begin_shapes_rec(li)).merged() if li is not None else kdb.Region()


def boundary_points(reg, dbu):
    pts = []
    for poly in reg.each():
        for e in poly.each_edge():
            n = max(1, int(math.ceil(e.length() * dbu / STEP)))
            for k in range(n + 1):
                pts.append((e.p1.x + (e.p2.x - e.p1.x) * k / n, e.p1.y + (e.p2.y - e.p1.y) * k / n))
    return pts


def max_dist(src, taps, dbu):
    """largest distance (um) from a boundary point of src to the nearest tap (0 inside a tap); None without taps"""
    if src.is_empty():
        return "n/a"
    if taps.is_empty():
        return None
    edges = [(e.p1.x, e.p1.y, e.p2.x, e.p2.y) for poly in taps.each() for e in poly.each_edge()]
    worst = 0.0
    for (x, y) in boundary_points(src, dbu):
        if taps.interacting(kdb.Region(kdb.Box(int(x) - 1, int(y) - 1, int(x) + 1, int(y) + 1))).count():
            continue
        best = math.inf
        for (x1, y1, x2, y2) in edges:
            dx, dy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
            best = min(best, math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)))
        worst = max(worst, best)
    return worst * dbu


def check(gds):
    ly = kdb.Layout()
    ly.read(gds)
    top = ly.top_cell()
    dbu = ly.dbu
    comp, nw, poly = region(ly, top, COMP), region(ly, top, NWELL), region(ly, top, POLY2)
    pp, npl, cont, dnw = region(ly, top, PPLUS), region(ly, top, NPLUS), region(ly, top, CONT), region(ly, top, DNWELL)
    if not WITH_MK:
        comp = comp - region(ly, top, LATCHUP_MK)
    diff = comp - poly
    gate = comp & poly
    ncomp_out = ((comp & npl) - nw - dnw)            # NMOS diffusions in the substrate
    pcomp_in = ((comp & pp) & nw)                    # PMOS diffusions in the n-well
    psub_tap = ((diff & pp) - nw - dnw).interacting(cont)
    nw_tap = ((diff & npl) & nw).interacting(cont)
    ncomp_sd = ncomp_out - gate
    pcomp_sd = pcomp_in - gate
    lu3 = max_dist(ncomp_sd, psub_tap, dbu)
    lu4 = max_dist(pcomp_sd, nw_tap, dbu)
    ngate, pgate = (gate & npl) - nw, (gate & pp) & nw
    a = lambda r: r.area() * dbu * dbu  # noqa: E731
    lu7n = (100 * a(cont & psub_tap) / a(ngate)) if a(ngate) and not psub_tap.is_empty() else None
    lu7p = (100 * a(cont & nw_tap) / a(pgate)) if a(pgate) and not nw_tap.is_empty() else None
    return top.name, lu3, lu4, lu7n, lu7p


def per_well(gds):
    """LU.4 / LU.7 per n-well (merged NWELL polygon): the largest PMOS-diffusion-to-n-tap distance inside it and its
    tap contact area over its PMOS gate area; and LU.3 / LU.7 for the substrate (outside every n-well)."""
    ly = kdb.Layout()
    ly.read(gds)
    top = ly.top_cell()
    dbu = ly.dbu
    comp, nw, poly = region(ly, top, COMP), region(ly, top, NWELL), region(ly, top, POLY2)
    pp, npl, cont, dnw = region(ly, top, PPLUS), region(ly, top, NPLUS), region(ly, top, CONT), region(ly, top, DNWELL)
    mk = comp & region(ly, top, LATCHUP_MK)
    if not WITH_MK:
        comp = comp - mk
    diff, gate = comp - poly, comp & poly
    a = lambda r: r.area() * dbu * dbu  # noqa: E731
    rows = []
    for k, w in enumerate(nw.each()):
        wr = kdb.Region(w)
        pc = ((comp & pp) & wr) - gate
        tap = ((diff & npl) & wr).interacting(cont)
        g = (gate & pp) & wr
        d = max_dist(pc, tap, dbu)
        r7 = (100 * a(cont & tap) / a(g)) if a(g) and not tap.is_empty() else None
        bb = w.bbox()
        rows.append((f"n-well {k + 1} ({bb.left * dbu:.1f}, {bb.bottom * dbu:.1f}; {bb.width() * dbu:.1f} x "
                     f"{bb.height() * dbu:.1f} um)", "LU.4", d, r7))
    nc = ((comp & npl) - nw - dnw) - gate
    ptap = ((diff & pp) - nw - dnw).interacting(cont)
    g = (gate & npl) - nw
    rows.append(("substrate", "LU.3", max_dist(nc, ptap, dbu),
                 (100 * a(cont & ptap) / a(g)) if a(g) and not ptap.is_empty() else None))
    if not mk.is_empty():
        rows.append((f"Latchup_MK diffusion: {a(mk & nw):.1f} um2 in n-wells, {a(mk - nw):.1f} um2 in the substrate"
                     + (" (counted above: --with-latchup-mk)" if WITH_MK else " (left out above)"),
                     "IO.1-IO.4", "not checked", None))
    return rows


def fmt_d(d):
    if d == "not checked":
        return d
    if d == "n/a":
        return "-"
    if d is None:
        return "no tap in the cell: tie-down from the block"
    return f"{d:.2f} ({'ok' if d <= LIMIT_MV else '**> 15**'})"


def fmt_r(r, dflt="-"):
    return dflt if r is None else f"{r:.1f} % ({'ok' if r >= 3.0 else '< 3 %'})"


def verdict(items):
    """closing line: rule distances over the MV limit, regions without a tap, and LU.7 guideline shortfalls, counted
    separately (a "(< 3 %)" in the table is a guideline shortfall, not "ok"). items: (name, [(rule, distance)], [ratio])"""
    over = [f"{n} {r} {d:.2f} um" for n, ds, _ in items for r, d in ds if isinstance(d, float) and d > LIMIT_MV]
    notap = [f"{n} {r}" for n, ds, _ in items for r, d in ds if d is None]
    low = [f"{n} {x:.2f} %" for n, _, rs in items for x in rs if x is not None and x < 3.0]
    lst = lambda v: ": " + "; ".join(v) if v else ""  # noqa: E731
    return (f"**Verdict:** LU.3 / LU.4 (rules, MV <= {LIMIT_MV:g} um): {len(over)} over the limit{lst(over)}; "
            f"{len(notap)} without a tap in the region{lst(notap)}. LU.7* (guideline, Design Manual 14.3.1, > 3 %): "
            f"{len(low)} below 3 %{lst(low)}.")


def main():
    global WITH_MK
    if "--with-latchup-mk" in sys.argv:
        WITH_MK = True
        sys.argv.remove("--with-latchup-mk")
    if sys.argv[1] == "--per-well":
        print("| region | rule | max distance to its tap (um; MV <= 15) | LU.7 tap contacts / gate area (>= 3 %) |")
        print("| --- | --- | --- | --- |")
        items = []
        for name, rule, d, r7 in per_well(sys.argv[2]):
            if d == "n/a" and r7 is None:
                continue
            print(f"| {name} | {rule} | {fmt_d(d)} | {fmt_r(r7)} |", flush=True)
            if rule != "IO.1-IO.4":
                items.append((name.split(" (")[0], [(rule, d)], [r7]))
        print()
        print(verdict(items))
        return
    print("| cell | LU.3: NMOS diffusion to substrate tap, max (um; MV <= 15) | LU.4: PMOS diffusion to n-well tap, max "
          "(um; MV <= 15) | LU.7 NMOS: tap contacts / gate area (>= 3 %) | LU.7 PMOS |")
    print("| --- | --- | --- | --- | --- |")
    items = []
    for gds in sys.argv[1:]:
        name, lu3, lu4, r7n, r7p = check(gds)
        print(f"| `{name}` | {fmt_d(lu3)} | {fmt_d(lu4)} | {fmt_r(r7n)} | {fmt_r(r7p)} |", flush=True)
        items.append((name, [("LU.3", lu3), ("LU.4", lu4)], [r7n, r7p]))
    print()
    print(verdict(items))


if __name__ == "__main__":
    main()
