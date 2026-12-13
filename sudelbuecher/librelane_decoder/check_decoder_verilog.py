#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Christoph Maier
# SPDX-License-Identifier: Apache-2.0
"""Checks s16_sm_decoder_3v3.v: yosys elaborates it (cell models without power pins, as in the Avalon library's
function), the flattened gate netlist is simulated for random inputs, and compared with a direct evaluation of the
logic table of gen_s16_sm_decoder.py.  usage: check_decoder_verilog.py <gen.py> <decoder.v> [n_vectors]"""
import json, random, subprocess, sys, tempfile, os
gen, vfile = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
ns = {"__file__": gen}
exec(compile(open(gen).read().split("# ---- drawing")[0], gen, "exec"), ns)
LOGIC, OUT3, LS = ns["LOGIC"], ns["OUT3"], ns["LS"]
F = {"inv": lambda a: [1 - a["A"]], "nand": lambda a: [1 - (a["A"] & a["B"])], "nor": lambda a: [1 - (a["A"] | a["B"])],
     "mux": lambda a: [[a["A"], a["B"], a["C"], a["D"]][a["S0"] + 2 * a["S1"]]]}
OUTP = {"inv": "Y", "nand": "Y", "nor": "Y", "mux": "Y", "tieh": "ONE", "tiel": "ZERO"}
cells = [c for _, cs in LOGIC for c in cs]
def ref(inp):                      # inp: dict net -> 0/1; iterate to a fixed point (the netlist is acyclic)
    v = dict(inp)
    for _ in range(60):
        ch = False
        for inst, cell, pins in cells:
            o = pins[OUTP[cell]]
            if cell == "tieh": r = 1
            elif cell == "tiel": r = 0
            else:
                ins = {p: v.get(n) for p, n in pins.items() if p != OUTP[cell]}
                if any(x is None for x in ins.values()): continue
                r = F[cell](ins)[0]
            if v.get(o) != r: v[o] = r; ch = True
        if not ch: break
    return v
# models without power pins
models = """
module gf180mcu_as_sc_mcu7t3v3__inv_2(input A, output Y); assign Y = ~A; endmodule
module gf180mcu_as_sc_mcu7t3v3__nand2_2(input A, B, output Y); assign Y = ~(A & B); endmodule
module gf180mcu_as_sc_mcu7t3v3__nor2_2(input A, B, output Y); assign Y = ~(A | B); endmodule
module gf180mcu_as_sc_mcu7t3v3__mux4_2(input A, B, C, D, S0, S1, output Y);
 assign Y = (A & ~S0 & ~S1) | (B & S0 & ~S1) | (C & ~S0 & S1) | (D & S0 & S1); endmodule
module gf180mcu_as_sc_mcu7t3v3__tieh_4(output ONE); assign ONE = 1'b1; endmodule
module gf180mcu_as_sc_mcu7t3v3__tiel_4(output ZERO); assign ZERO = 1'b0; endmodule
"""
d = tempfile.mkdtemp(prefix="deccheck_", dir=os.environ.get("TMPDIR", "/var/tmp"))
open(f"{d}/m.v", "w").write(models)
subprocess.run(["yosys", "-q", "-p", f"read_verilog {d}/m.v {vfile}; hierarchy -top s16_sm_decoder_3v3; flatten -noscopeinfo; proc; "
                f"opt_clean; techmap; simplemap; opt -fast; write_json {d}/f.json"], check=True)
mod = json.load(open(f"{d}/f.json"))["modules"]["s16_sm_decoder_3v3"]
ports = mod["ports"]
nl = mod["cells"]
def sim(invals):                   # invals: {port: [bits]}
    v = {0: 0, 1: 1}
    for p, bits in invals.items():
        for b, val in zip(ports[p]["bits"], bits): v[b] = val
    pending = list(nl.values())
    while pending:
        rest = []
        for c in pending:
            if c["type"] == "$scopeinfo": continue
            t, cn = c["type"], c["connections"]
            g = lambda k: v.get(cn[k][0])
            if t == "$_NOT_": a = g("A"); r = None if a is None else 1 - a
            elif t in ("$_AND_", "$_OR_", "$_XOR_"):
                a, b = g("A"), g("B")
                r = None if a is None or b is None else {"$_AND_": a & b, "$_OR_": a | b, "$_XOR_": a ^ b}[t]
            elif t == "$_MUX_":
                a, b, s = g("A"), g("B"), g("S"); r = None if None in (a, b, s) else (b if s else a)
            else: raise SystemExit("unexpected cell " + t)
            if r is None: rest.append(c)
            else: v[cn["Y"][0]] = r
        if len(rest) == len(pending): raise SystemExit("combinational loop or undriven input")
        pending = rest
    return {p: [v[b] for b in info["bits"]] for p, info in ports.items() if info["direction"] == "output"}
random.seed(1)
outs_ref = ["en_s2d", "en_d2s"] + sorted({a for _, a, *_ in LS})
bad = 0
for i in range(N):
    dig = random.getrandbits(24); en = random.getrandbits(1)
    if i < 4: dig, en = [0, (1 << 24) - 1, 0x100001, 0x200001][i], 1      # a few fixed ones
    inp = {"enable": en, **{f"dig_in[{k}]": dig >> k & 1 for k in range(24)}}
    r = ref(inp)
    o = sim({"enable": [en], "dig_in": [dig >> k & 1 for k in range(24)]})
    for n in outs_ref:
        if o[n][0] != r[n]: bad += 1; print("MISMATCH", n, hex(dig), en, o[n][0], r[n])
    for k in range(12):
        if o["dig_out"][k] != r[f"dig_out[{k}]"]: bad += 1; print("MISMATCH dig_out", k, hex(dig), en)
print(f"{N} vectors, {len(outs_ref)+12} outputs compared, {bad} mismatches")
sys.exit(1 if bad else 0)
