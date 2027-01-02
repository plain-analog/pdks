"""Shared RC schema and synthetic defaults for the teaching packs."""
from itertools import combinations


def stack(node, layers, cuts, overlaps, active, source):
    rows = []
    for name, pair, label, sheet, area, fringe, lateral, spacing, halo in layers:
        row = dict(name=name, gds=pair, r_sheet_ohm_sq=sheet, c_area_fF_um2=area,
                   c_fringe_fF_um=fringe, c_lateral_fF_um_at_min_s=lateral,
                   min_space_um=spacing, max_coupling_dist_um=halo)
        if label:
            row["label_gds"] = label
        rows.append(row)
    assert len(cuts) == len(rows) - 1
    return dict(schema="plain-analog-pex-stack/1", pdk_id=node, source=source,
                dbu_um=0.001, substrate_net="VSS", layers=rows,
                vias=[dict(name=name, gds=pair, lower=rows[i]["name"],
                           upper=rows[i+1]["name"], r_via_ohm=resistance)
                      for i, (name, pair, resistance) in enumerate(cuts)],
                overlaps=[dict(lower=lo, upper=hi, c_overlap_fF_um2=area)
                          for lo, hi, area in overlaps],
                exclude_device_regions=[dict(op="and", layers=[active, rows[0]["name"]],
                                             apply_to=[rows[0]["name"]])])


def synthetic(spec):
    node, gds = spec["id"], spec["layers"]
    scale = (180 / int(node[4:])) ** 0.5
    names = ["PO", "M1", "M2", "M3", "M4"]
    # OpenPDK sdk/connectivity.py and sdk/calibre.py. Only the poly and
    # contact extension retains PA's synthetic node scaling.
    spacing = spec["rules"]["PO.S"][-1]
    layers = [("PO", gds["PO"], gds["PO"], round(9*scale, 6), round(.102*scale, 6),
               .05, round(.055*scale**.5, 6), spacing, round(spacing*12, 6))]
    for name, sheet, area in zip(names[1:], (2, 1, .8, .4), (.5, .3, .25, .2)):
        spacing = spec["rules"][name + ".S"][-1]
        # pa-verify scales the lateral coefficient by min_space / gap.
        layers.append((name, gds[name], gds[name], sheet, area, 0,
                       round(.05/spacing, 10), spacing, 5))
    cuts = [(name, gds[name], round(8*scale, 6) if name == "CT" else 1)
            for name in ("CT", "V1", "V2", "V3")]
    overlaps = [(names[i], names[j], .1 if i else round(.049*scale/j, 6))
                for i, j in combinations(range(5), 2)]
    data = stack(node, layers, cuts, overlaps, gds["OD"], "synthetic-scaled")
    # Each MOM can use any contiguous metal range, including M1 alone.
    # RES interrupts the poly strip between the two contact heads.
    data["exclude_device_regions"].extend([
        dict(gds=gds["MOM"], apply_to=names[1:]),
        dict(gds=gds["RES"], apply_to=["PO"]),
    ])
    return data


def extra_views():
    return dict(
        pex=dict(status="ready", tool="pa-verify", runner="pa-verify-pex",
                 entries=["verification/pex/stack.json", "verification/pex/README.md"],
                 notes="2.5D interconnect only. No shared-diffusion resistance, junction capacitance or substrate network."),
        stdcells=dict(status="ready", tool="Laylark 0.2 / RNL 0.4 / SPICE", cell_count=21,
                      entries=["stdcells/" + f for f in (
                          "catalog.json", "README.md", "cells.sp", "cells.v", "symbols.rnl",
                          "example.sp", "cells.lyk", "eval-config.json")],
                      notes="21 portable names including two physical cells. See catalog.json for GDS and pin order."))
