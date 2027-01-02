"""Common pin order, digital views for the small logic library."""
import json
import re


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


LOGIC_PACKAGE = "rnl-std-logic"
SYMBOLS = {
    "INV": "INVERTER", "BUF": "BUFFER", "DLY": "DELAY_CELL",
    "MUX2": "MUX_2TO1", "DFF": "D_FLIP_FLOP_Q_ONLY",
    "DFFR": "D_FLIP_FLOP_Q_ONLY_RESET_N", "DLATCH": "D_LATCH_Q_ONLY",
    "TIEHI": "TIE_HIGH", "TIELO": "TIE_LOW",
}
BWP_FUNCTIONS = {
    "CKN": "INV", "CKB": "BUF", "BUFF": "BUF",
    "DLY1": "DLY", "DLY2": "DLY", "DLY4": "DLY",
    "DFQ": "DFF", "DFCNQ": "DFFR", "LHQ": "DLATCH", "TIEH": "TIEHI", "TIEL": "TIELO",
}
PIN_ROLES = {
    "I": "a", "A1": "a", "A2": "b", "A3": "c", "A4": "d", "Z": "y", "ZN": "y",
    "CLK": "ck", "CP": "ck", "RESET_B": "rst_n", "CDN": "rst_n", "GATE": "en",
    "E": "en", "VDD": "vp", "VSS": "vn",
}


def symbol_binding(part, order, package, *, native=False):
    """Resolve a portable or BWP12T cell in its actual SPICE node order."""
    function = re.sub(r"D\d+$" if native else r"_X\d+$", "", part)
    if native:
        function = BWP_FUNCTIONS.get(function, function)
    gate = re.fullmatch(r"(AN|AND|ND|NAND|NR|NOR|OR|XOR|XNOR)([234])", function)
    if gate:
        op = {"AN": "AND", "ND": "NAND", "NR": "NOR"}.get(gate[1], gate[1])
        symbol = f"{op}_{gate[2]}INPUT"
    elif function in SYMBOLS:
        symbol = SYMBOLS[function]
    else:
        # Physical cells and functions without an exact logic symbol keep their own pins.
        return dict(resolved_symbol=part, symbol_terminals=order, symbol_package=package)
    roles = PIN_ROLES
    if function == "MUX2":
        roles = dict(roles, A="i0", B="i1")
    return dict(resolved_symbol=symbol+"_SUPPLY",
                symbol_terminals=[roles.get(pin, pin.lower()) for pin in order],
                symbol_package=LOGIC_PACKAGE)


def local_symbol(part, ins, outs, package):
    """Keep the original block geometry for cells without a standard equivalent."""
    body = [f"  ${part} = @DEFINE-SYMBOL {{"]
    for j, key in enumerate(ins):
        y = len(ins) - 1 - 2*j
        body.extend([f'    %{key} = (-6, {y}) @PIN(terminal="{key}", direction="left");',
                     f'    @LINE {{(-6, {y}) (-4, {y})}};'])
    for j, key in enumerate(outs):
        y = len(outs) - 1 - 2*j
        body.extend([f'    %{key} = (6, {y}) @PIN(terminal="{key}", direction="right");',
                     f'    @LINE {{(4, {y}) (6, {y})}};'])
    h = max(3, len(ins), len(outs))
    w, supply = (5, 6) if package == "logic-ihp-sg13g2" else (4, h+2)
    body += [f'    %VDD = (0, {supply}) @PIN(terminal="VDD", direction="up");',
             f'    %VSS = (0, {-supply}) @PIN(terminal="VSS", direction="down");',
             f'    @LINE {{(0, {supply}) (0, {h})}};', f'    @LINE {{(0, {-supply}) (0, {-h})}};',
             f'    @LINE {{({-w}, {h}) ({w}, {h}) ({w}, {-h}) ({-w}, {-h}) ({-w}, {h})}};',
             f'    ? @TEXT("{part}", key="function", halign="middle") => @PLACE(0, 0);',
             '  };']
    return body


def gallery(cells, native):
    """Keep drive variants together while preserving the catalog's instance order."""
    starts = ({"INVD1", "BUFFD1", "CKLNQD1", "ND2D1", "AN2D1", "IND2D1", "XOR2D1", "DFQD1", "DFCSNQD1"}
              if native else {"NAND2", "AND2", "MUX2", "TIEHI"})
    rows = [[]]
    for i, part in enumerate(cells):
        if part in starts and rows[-1]:
            rows.append([])
        rows[-1].append(f"#X{i}")
    for row, group in enumerate(rows):
        yield "*   {" + " ".join(group) + "} @GROUP;"
        for column, instance in enumerate(group):
            yield f"*   {instance} @PLACE({column * 16}, {-row * (16 if native else 12)});"


def write_rnl(dest, package, cells, *, native=False, include_example=True):
    """Write the package and add each resolved drawing to the corresponding catalog entry."""
    lines = ['@RNL(type="header") {', '  @VERSION("0.4");', f'  @PACKAGE(name="{package}", version="1.0");',
             f'  @USE-PACKAGE(name="{LOGIC_PACKAGE}", version="0.4");']
    body = []
    example = ["* Standard-cell symbol gallery in catalog order",
               f'* @RNL(type="header") {{ @VERSION("0.4"); @USE-PACKAGE(name="{package}", version="1.0", path="symbols.rnl"); }}']
    for i, (part, cell) in enumerate(cells.items()):
        order = cell["ports"]
        cell.update(symbol_binding(part, order, package, native=native))
        lines.append(f'  @DEVICE(name="*", model="{part}", terminals={json.dumps(order)});')
        select = f'  # @SELECT-INSTANCE(model="{part}", recursive=true) => @SET-SYMBOL'
        symbol = cell["resolved_symbol"]
        if cell["symbol_package"] == LOGIC_PACKAGE:
            # Use the standard name anchor, including its rotation and mirror transform.
            # Extend away from the vertical supply lead on the appropriate side.
            align = "end" if symbol.startswith(("MUX_", "D_FLIP_FLOP_Q_ONLY_RESET_", "D_LATCH_", "TIE_")) else "start"
            body.append(f'{select}(terminals={json.dumps(cell["symbol_terminals"])}) ${symbol}')
            body.append(f'    => @TEXT("${{name}}  ${{model}}", key="name", halign="{align}", size=0.9);')
        else:
            body.extend(local_symbol(part, cell["inputs"], cell["outputs"], package))
            body.append(f"{select} ${symbol};")
        example.append(f"X{i} " + " ".join(f"{x}{i}" for x in order) + " " + part)
    write(dest/"symbols.rnl", "\n".join(lines+["}", "@RNL {"]+body+["}"]))
    if include_example:
        write(dest/"example.sp", "\n".join([*example, "* @RNL {", *gallery(cells, native), "* }", ".end"]))


def symbols(dest, node, *, include_example=True, native=None, portable=None):
    pkg = "logic-" + node.lower()
    cells = native if native is not None else portable
    if cells is None:
        cells = {part: dict(ports=ports(part), inputs=pins(part)[0], outputs=pins(part)[1]) for part in FUNCTIONS}
    write_rnl(dest, pkg, cells, native=native is not None, include_example=include_example)
    if native is None:
        write(dest/"cells.v", "// Technology-independent functional models. No delays.\n"+"\n".join(map(verilog, FUNCTIONS)))
    return pkg
