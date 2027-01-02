"""Common pin order, digital views for the small logic library."""
import json


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text.rstrip() + "\n").encode("utf8"))


FUNCTIONS = {
    "INV_X1": ("A", "~A"), "INV_X2": ("A", "~A"), "INV_X4": ("A", "~A"),
    "BUF_X1": ("A", "A"), "BUF_X2": ("A", "A"),
    "NAND2": ("A B", "~(A & B)"), "NAND3": ("A B C", "~(A & B & C)"),
    "NOR2": ("A B", "~(A | B)"), "NOR3": ("A B C", "~(A | B | C)"),
    "AND2": ("A B", "A & B"), "OR2": ("A B", "A | B"),
    "XOR2": ("A B", "A ^ B"), "XNOR2": ("A B", "~(A ^ B)"),
    "MUX2": ("A B S", "S ? B : A"), "DFF": ("D CLK", None),
    "DFFR": ("D CLK RESET_B", None), "DLATCH": ("D GATE", None),
    "TIEHI": ("", "1'b1"), "TIELO": ("", "1'b0"),
    "TAP": ("", None), "FILL": ("", None),
}


def pins(part):
    inputs = FUNCTIONS[part][0].split()
    outputs = [] if part in ("TAP", "FILL") else ["Q" if part.startswith("D") else "Y"]
    return inputs, outputs


def ports(part):
    ins, outs = pins(part)
    return ins + outs + ["VDD", "VSS"]


def verilog(part):
    ins, outs = pins(part)
    header = ["input " + p for p in ins] + ["output " + ("reg " if part.startswith("D") else "") + p for p in outs]
    header += ["inout VDD", "inout VSS"]
    body = {"DFF": "always @(posedge CLK) Q <= D;",
            "DFFR": "always @(posedge CLK or negedge RESET_B) Q <= !RESET_B ? 1'b0 : D;",
            "DLATCH": "always @* if (GATE) Q <= D;"}.get(part)
    if body is None and outs:
        body = "assign Y = " + FUNCTIONS[part][1] + ";"
    return "module " + part + "(" + ", ".join(header) + ");\n" + (("  " + body + "\n") if body else "") + "endmodule\n"


def symbols(dest, node, *, include_example=True, native=None):
    pkg = "logic-" + node.lower()
    lines = ['@RNL(type="header") {', '  @VERSION("0.4");', f'  @PACKAGE(name="{pkg}", version="1.0");']
    body = []
    example = ["* Logic package smoke drawing",
               f'* @RNL(type="header") {{ @VERSION("0.4"); @USE-PACKAGE(name="{pkg}", version="1.0", path="symbols.rnl"); }}']
    positions = []
    for i, part in enumerate(native or FUNCTIONS):
        if native:
            entry = native[part]
            ins, outs, order = entry["inputs"], entry["outputs"], entry["ports"]
        else:
            ins, outs = pins(part)
            order = ports(part)
        lines.append(f'  @DEVICE(name="*", model="{part}", terminals={json.dumps(order)});')
        body.append(f"  ${part} = @DEFINE-SYMBOL {{")
        for j, key in enumerate(ins):
            y = len(ins) - 1 - 2*j
            body.extend([f'    %{key} = (-6, {y}) @PIN(terminal="{key}", direction="left");',
                         f'    @LINE {{(-6, {y}) (-4, {y})}};'])
        for j, key in enumerate(outs):
            y = len(outs) - 1 - 2*j
            body.extend([f'    %{key} = (6, {y}) @PIN(terminal="{key}", direction="right");',
                         f'    @LINE {{(4, {y}) (6, {y})}};'])
        h = max(3, len(ins), len(outs))
        body += [f'    %VDD = (0, {h+2}) @PIN(terminal="VDD", direction="up");',
                 f'    %VSS = (0, {-h-2}) @PIN(terminal="VSS", direction="down");',
                 f'    @LINE {{(0, {h+2}) (0, {h})}};', f'    @LINE {{(0, {-h-2}) (0, {-h})}};',
                 f'    @LINE {{(-4, {h}) (4, {h}) (4, {-h}) (-4, {-h}) (-4, {h})}};',
                 f'    ? @TEXT("{part}", key="function", halign="middle") => @PLACE(0, 0);',
                 '  };',
                 f'  # @SELECT-INSTANCE(model="{part}", recursive=true) => @SET-SYMBOL ${part};']
        example.append(f"X{i} " + " ".join(f"{x}{i}" for x in order) + " " + part)
        positions.append(f"*   #X{i} @PLACE({i % 5 * 32}, {-(i // 5) * 24});")
    write(dest/"symbols.rnl", "\n".join(lines+["}", "@RNL {"]+body+["}"]))
    if include_example:
        write(dest/"example.sp", "\n".join(example+["* @RNL {"]+positions+["* }", ".end"]))
    if not native:
        write(dest/"cells.v", "// Technology-independent functional models. No delays.\n"+"\n".join(map(verilog, FUNCTIONS)))
    return pkg
