"""
SCAPS-1D study package: Cu2O/NiOx bilayer HTL in FTO/SnO2/FAPbI3/HTL/Metal (low work-function back contact).

ONE script (CN_study.script) runs every study of the thesis (objectives 1-7, Amin's numbering) plus validation
and diagnostics. Parameters: scaps-thesis/references/params_FAPbI3_Cu2O_NiOx.md (every value sourced there).

.def format copied from thesis_MAGeI3/scaps/make_def.py (proven on SCAPS 3.3.06 in the MAGeI3 thesis and the
13-11-2026 FAPbI3 feasibility test): CRLF, TAB 7-column rows, SI units.
SCAPS orientation: left = back contact (metal), right = front contact (FTO), light from the right.
Only script commands that already ran on Amin's SCAPS are used, except the optional last block (energy bands).

usage:  python make_study.py            -> writes package/ (def files, script, bats, manifest)
"""
import csv
import math
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.join(HERE, "package")
DEF_DIR = os.path.join(PKG, "def")
PREFIX = "CN_"                       # every output file starts with this (COLLECT bat filter)
CM3, CM2 = 1e6, 1e4


# ----------------------------------------------------------------------------------------------- materials
class Layer:
    def __init__(self, name, d_nm, Eg, chi, eps, Nc, Nv, mun, mup, ND, NA, defects, vth=1e7, A_abs=1e5):
        self.name, self.d = name, d_nm * 1e-7          # cm
        self.Eg, self.chi, self.eps, self.Nc, self.Nv = Eg, chi, eps, Nc, Nv
        self.mun, self.mup, self.ND, self.NA = mun, mup, ND, NA
        self.defects, self.vth, self.A_abs = defects, vth, A_abs


def dft(Nt, Et, dist="single", Echar=0.1, s=1e-15):
    """neutral bulk defect; Et in eV above EV; s capture cross-section cm2 (sn = sp)"""
    return dict(kind="neutral", Nt=Nt, Et=Et, dist=dist, Echar=Echar, sn=s, sp=s)


# Bulk defect of non-absorber layers: neutral, single, Et 0.6 eV above EV, 1e-15 cm2 [S7 p.11 T3]
def FTO(d=300):
    return Layer("FTO", d, 3.5, 4.0, 9, 2e18, 1.8e19, 20, 10, 1e19, 0, [dft(1e15, 0.6)])          # [S1 p.4 T1]


def SnO2(d=70):
    return Layer("SnO2", d, 3.6, 4.0, 9, 2.2e18, 1.8e19, 100, 25, 1e17, 0, [dft(1e15, 0.6)])       # [S4 p.43211 T1]


def FAPI(d=550, Nt=1e14, NA=1.9e15):     # [S1 p.4 T1; S2 p.1893 T1]; Gaussian mid-gap [S1 p.10; S2 p.1898]
    return Layer("FAPbI3", d, 1.51, 4.0, 6.6, 1.2e19, 2.9e18, 2.7, 1.8, 0, NA,
                 [dft(Nt, 1.51 / 2, "gauss", 0.1, 1e-15)])


def Cu2O(d=50, Nc=2e19):                 # [S3 p.17133 T2]; Nc [S4 p.43212 T2]
    return Layer("Cu2O", d, 2.17, 3.2, 7.11, Nc, 1.1e19, 200, 80, 0, 1e18, [dft(1e15, 0.6)])


NIOX = {"A": (3.8, 1.46),     # sourced [S4 p.43212 T2]; VBM 5.26 eV = UPS [S6]
        "B": (3.49, 1.77)}    # convergence fallback: same VBM 5.26 eV, lowest measured Eg 3.49 (Islam 2025 T1 p.136)


def NiOx(d=50, s="A", mup=2.8):          # [S4 p.43212 T2]
    Eg, chi = NIOX[s]
    return Layer("NiOx", d, Eg, chi, 10.7, 2.8e19, 1e19, 12, mup, 0, 1e18, [dft(1e15, 0.6)])


# validation cell of S1 (Stanic 2022, Materials 15, 7310, Table 1 p.4), all values from that table
def V_spiro():
    return Layer("Spiro", 500, 2.9, 2.2, 3, 2.2e18, 1.8e18, 1e-4, 1e-4, 0, 1e18, [dft(1e15, 0.6)])


def V_FAPI():
    return Layer("FAPbI3", 550, 1.51, 4.0, 6.6, 1.2e19, 2.9e18, 2.7, 1.8, 0, 1.9e15,
                 [dft(1.9e16, 1.51 / 2, "gauss", 0.1, 1e-15)])


def V_BTO():
    return Layer("BaTiO3", 300, 3.2, 3.8, 2500, 2.2e18, 1.8e18, 20, 10, 5e16, 0, [dft(1e15, 0.6)])


def V_TiO2():
    return Layer("TiO2", 100, 3.26, 4.2, 9, 2.2e18, 1.8e18, 20, 10, 5e16, 0, [dft(1e15, 0.6)])


def V_FTO():
    return Layer("FTO", 300, 3.5, 4.0, 9, 2e18, 1.8e19, 20, 10, 1e19, 0, [dft(1e15, 0.6)])


# ----------------------------------------------------------------------------------------------- .def writer
def row(name, v, fmt, unit, last="2"):
    f = lambda x: format(x, fmt)
    cols = [f(v), f(v), f(v), f(1.0), f(1.0), f(v), f(v)]
    return f"{name} :\t" + "\t".join(cols) + f"\t 0\t {last}\t[{unit}]"


def row_fixed(name, cols, unit, last="0"):
    return f"{name} :\t" + "\t".join(cols) + f"\t 0\t {last}\t[{unit}]"


def defect_block(d):
    Nt, Ek = d["Nt"] * CM3, d["Echar"]
    if d["dist"] == "gauss":
        dist, Npk, unitN = "gauss", Nt / (Ek * math.sqrt(math.pi)), "/m^3 eV"
    else:
        dist, Npk, unitN = "single", Nt, "/m^3"
    return ["srhrecombination", "",
            "type : neutral ( 1 level(s) )",
            f"energy distribution : {dist}",
            "Reference for defect energy :  0 ; 0 = above EV (SCAPS<2.7); 1 = above Ei; 2 = below EC",
            f"Ekar : {Ek:7.4f} [eV]",
            row("Nt(uniform)", Nt, " .6e", "/m^3"),
            "profile : homogenous",
            "Lkar : 1.000e+00 [m]",
            f"Nleft : {Npk:.3e} [{unitN}]",
            f"Nright : {Npk:.3e} [{unitN}]",
            "leveltype : neutral\t",
            f"sigma_n : {d['sn'] * 1e-4:.3e}\t[m^2]",
            f"sigma_p : {d['sp'] * 1e-4:.3e}\t[m^2]",
            f"Et : {d['Et']:7.3f}\t[eV]"]


def layer_block(L):
    lines = ["layer", "",
             f"name : {L.name}",
             f"d : {L.d * 1e-2:.3e} [m]",
             row_fixed("composition grading", ["  0.00000", "  1.00000"] + ["  0.00000"] * 5, "-", last="1"),
             row("v_th_n", L.vth * 1e-2, " .3e", "m/s"),
             row("v_th_p", L.vth * 1e-2, " .3e", "m/s"),
             row("eps", L.eps, "13.6f", "-"),
             row("chi", L.chi, "10.6f", "eV"),
             row("Eg", L.Eg, "10.6f", "eV"),
             row("Nc", L.Nc * CM3, " .6e", "/m^3"),
             row("Nv", L.Nv * CM3, " .6e", "/m^3"),
             row("mu_n", L.mun * 1e-4, " .6e", "m^2/Vs"),
             row("mu_p", L.mup * 1e-4, " .6e", "m^2/Vs"),
             "Tunneling in layer: 0 (0: no tunneling, 1: with tunneling)",
             row_fixed("Relative electron mass", [" 1.000000e+00"] * 7, "-"),
             row_fixed("Relative hole mass", [" 1.000000e+00"] * 7, "-"),
             row_fixed("K_rad", [" 0.000000e+00", " 0.000000e+00", " 1.000000e+01", " 1.000000e+01",
                                 " 1.000000e+01", " 0.000000e+00", " 0.000000e+00"], "m^3/s"),
             row_fixed("c_n_auger", [" 0.000000e+00", " 0.000000e+00", " 1.000000e+01", " 1.000000e+01",
                                     " 1.000000e+01", " 0.000000e+00", " 0.000000e+00"], "m^6/s"),
             row_fixed("c_p_auger", [" 0.000000e+00", " 0.000000e+00", " 1.000000e+01", " 1.000000e+01",
                                     " 1.000000e+01", " 0.000000e+00", " 0.000000e+00"], "m^6/s"),
             row("Na(uniform)", L.NA * CM3, " .6e", "/m^3"),
             row("Nd(uniform)", L.ND * CM3, " .6e", "/m^3")]
    lam_c = 1239.84 / L.Eg
    lines.append(row_fixed("absorption grading", [f"{lam_c:8.2f}", f"{lam_c:8.2f}", "  250.00", "  250.00",
                                                  "    0.00", "    1.20", "    1.20"], "nm"))
    A = L.A_abs * 1e2       # 1e5 /(cm sqrt eV) [S7] -> /(m sqrt eV)
    lines += ["absorptionmodel pure A material (y=0) : coefficients A and B",
              f"A : {A:.3e} [/(m*sqrt(eV))]",
              "B : 0.000e+00 [sqrt(eV)/m]",
              "absorption pure B material (y=1), model : coefficients A and B",
              f"pure B material (y=1), A : {A:.3e} [/(m*sqrt(eV))]",
              "pure B material (y=1), B : 0.000e+00 [sqrt(eV)/m]"]
    for d in L.defects:
        lines += [""] + defect_block(d)
    return lines


def interface_block(name, rec=None):
    """rec = (Nit_cm2, Et_eV, ref, sigma_n_cm2, sigma_p_cm2) or None"""
    lines = ["interface properties", "",
             f"interfacename : {name[:20]}",
             "Intraband tunneling : 0 (0: no tunneling, 1: with tunneling)",
             "Relative electron mass :  1.00e+00",
             "Relative hole mass :  1.00e+00"]
    if rec is not None and rec[0] > 0:
        Nit, Et, ref, sn, sp = rec
        lines += ["", "interface recombination", "",
                  "type : neutral",
                  f"sigma_nleft : {sn * 1e-4:.3e} [m^2]",
                  f"sigma_nright : {sn * 1e-4:.3e} [m^2]",
                  f"sigma_pleft : {sp * 1e-4:.3e} [m^2]",
                  f"sigma_pright : {sp * 1e-4:.3e} [m^2]",
                  "Tunneling to trap: 0 (0: no tunneling, 1: with tunneling)",
                  "Relative electron mass :  1.00e+00",
                  "Relative hole mass :  1.00e+00",
                  "energy distribution : single",
                  f"Reference for defect energy :  {ref} ; 3 = above highest EV; 4 = below lowest EC; "
                  "5 = above Ei left; 6 = above Ei right; 7 = above EV left (= SCAPS%<2.7 reference); "
                  "8 = above EV right; 9 = above middle of interface gap",
                  f"Et : {Et:5.2f} [eV]",
                  "Ekar :  0.10 [eV]",
                  f"N : {Nit * CM2:.3e} [/m^2]"]
    return lines


# interface defect defaults [S4 p.43214 T3; Et S7 p.11 T4]; Cu2O/NiOx ASSUMED (same as HTL/absorber)
NIT0 = 1e10
SIG_ETL = (1e-17, 1e-18)
SIG_HTL = (1e-18, 1e-19)


def make_def(title, layers_lr, wf, nit=None, sn_back=1e7, light=1.0, front_wf=4.4):
    """layers_lr: list left(back)->right(front). nit: dict {'abs_htl','htl_htl','etl_abs'} -> Nit cm-2."""
    nit = dict(dict(abs_htl=NIT0, htl_htl=NIT0, etl_abs=NIT0), **(nit or {}))
    names = [L.name for L in layers_lr]
    i_abs = names.index("FAPbI3")
    out = ["> SCAPS 3.3.06 ELIS-UGent: Version scaps3306.exe, dated 17-10-2017, 18:41:00 Problem definition file",
           "> last saved by SCAPS: \t06-12-2026 at 12:00:00", "> ", f"> {title}",
           "> MSc thesis: Cu2O/NiOx bilayer HTL, FAPbI3, low work-function back contact (cu2o_niox/make_study.py)",
           "> left = back contact (metal), right = front contact (FTO), illuminated from the right", "> ",
           "convergence", "",
           "recalculate mesh :  0 (0: fixed mesh, 1: adaptive mesh)",
           "Mott-Schottky analysis epsilon of sheet # :  0",
           "Mott-Schottky analysis epsilon of sheet side :  1\t(left side = -1; right side = +1)", "", "",
           "back contact", "",
           "flatband : 0 (1: flatband contact imposed; 0: fixed Phi_m value)",
           "recalculate : 0 (1 = do or 0 = do not recalculate phi_m to set flatband in each batch step)",
           f"Fi_m :   {wf:.4f} [eV]",
           f"Sn :  {sn_back * 1e-2:.3e} [m/s]",
           "Sp :  1.000e+05 [m/s]",
           "Tunneling to contact: 0 (0: no tunneling, 1: with tunneling)",
           "Relative electron mass :  1.00e+00", "Relative hole mass :  1.00e+00", "",
           "optical filter : reflection", "wavelength independent: 1", "filter value: 0.00000000e+00", ""]
    for k, L in enumerate(layers_lr):
        out += layer_block(L)
        if k < len(layers_lr) - 1:
            R = layers_lr[k + 1]
            rec = None
            if k + 1 == i_abs:                       # HTL / FAPbI3 : 0.6 eV above EV right (absorber)
                rec = (nit["abs_htl"], 0.60, 8) + SIG_HTL
            elif k == i_abs:                         # FAPbI3 / SnO2 : 0.6 eV above EV left (absorber)
                rec = (nit["etl_abs"], 0.60, 7) + SIG_ETL
            elif k + 1 < i_abs:                      # HTL / HTL : middle of interface gap, ASSUMED
                rec = (nit["htl_htl"], 0.00, 9) + SIG_HTL
            out += [""] + interface_block(f"{L.name} / {R.name}", rec) + ["", ""]
    out += ["", "", "front contact", "",
            "flatband : 0 (1: flatband contact imposed; 0: fixed Phi_m value)",
            "recalculate : 0 (1 = do or 0 = do not recalculate phi_m to set flatband in each batch step)",
            f"Fi_m :  {front_wf:.2f} [eV]",
            "Sn : 1.000e+05 [m/s]", "Sp : 1.000e+05 [m/s]",
            "Tunneling to contact: 0 (0: no tunneling, 1: with tunneling)",
            "Relative electron mass :  1.00e+00", "Relative hole mass :  1.00e+00", "",
            "optical filter : transmission", "wavelength independent: 1", f"filter value: {light:.8e}", "",
            "working point", "", "illuminated from : right",
            "internal Rfront :   0.00000000", "internal Tfront :  1.0000e+00",
            "voltage V applied to : -1 (+1: right contact; -1: left contact)",
            "cell reference system :  1 (1: as a consumer (consumed power = +VJ; 0: as a generator (generated power = +VJ) )"]
    return "\r\n".join(out) + "\r\n"


# ----------------------------------------------------------------------------------------------- structures
# HTL list is written from the ABSORBER side to the METAL side (as in the thesis text).
STRUCTS = {
    "0":   [],                   # HTL-free control
    "C":   ["Cu2O"],
    "N":   ["NiOx"],
    "CN":  ["Cu2O", "NiOx"],     # FAPbI3/Cu2O/NiOx/Metal (main structure)
    "NC":  ["NiOx", "Cu2O"],     # FAPbI3/NiOx/Cu2O/Metal (reverse)
}
D_SINGLE, D_BI = 100, 50         # nm: single layer = same total thickness as the bilayer


def htl_layers(struct, nset="A", dC=None, dN=None, cu_nc=2e19, ni_mup=2.8):
    single = len(STRUCTS[struct]) == 1
    out = []
    for m in STRUCTS[struct]:
        if m == "Cu2O":
            out.append(Cu2O(dC or (D_SINGLE if single else D_BI), Nc=cu_nc))
        else:
            out.append(NiOx(dN or (D_SINGLE if single else D_BI), nset, mup=ni_mup))
    return out


def stack(struct, nset="A", fapi_nt=1e14, **kw):
    h = htl_layers(struct, nset, **kw)
    return list(reversed(h)) + [FAPI(Nt=fapi_nt), SnO2(), FTO()]      # left (metal) -> right (FTO)


def layer_index(struct, material):
    """1-based SCAPS layer number of a material (left = 1)"""
    names = list(reversed(STRUCTS[struct])) + ["FAPbI3", "SnO2", "FTO"]
    return names.index(material) + 1


def skey(struct, nset):
    return struct if ("NiOx" not in STRUCTS[struct]) else f"{struct}{nset}"


# ----------------------------------------------------------------------------------------------- script builder
class Builder:
    def __init__(self):
        self.L = ["// Cu2O/NiOx bilayer HTL - FAPbI3 - low work-function back contact: complete SCAPS-1D study",
                  "// generated by cu2o_niox/make_study.py ; outputs " + PREFIX + "*",
                  "set errorhandling.overwritefile"]
        self.defs = {}
        self.runs = []

    def deffile(self, name, title, layers, **kw):
        fn = f"CNd_{name}.def"
        if fn not in self.defs:
            self.defs[fn] = make_def(title, layers, **kw)
        return fn

    def section(self, text):
        self.L.append(f"// ===== {text}")

    def run(self, tag, study, fn, kind="iv", sets=(), T=300, meta=None):
        L = self.L
        L += ["clear all", "set errorhandling.overwritefile", "clear actions"]
        if kind == "iv":
            L += ["action light", f"action workingpoint.temperature {T}", "action iv.doiv",
                  "action iv.startv 0", "action iv.stopv 1.4", "action iv.increment 0.01",
                  "action iv.stopaftervoc 1"]
        elif kind == "qe":
            L += ["action light", "action workingpoint.temperature 300", "action qe.doqe",
                  "action qe.startlambda 300", "action qe.stoplambda 900", "action qe.increment 10"]
        elif kind == "cv":
            L += ["action dark", "action workingpoint.temperature 300", "action workingpoint.frequency 1000",
                  "action cv.docv", "action cv.startv -0.5", "action cv.stopv 0.9", "action cv.increment 0.05"]
        elif kind == "eb":
            L += ["action light", "action workingpoint.temperature 300"]
        L.append(f"load definitionfile {fn}")
        L += list(sets)
        out = f"{PREFIX}{tag}.{kind}"
        L += ["calculate singleshot", f"save results.{kind} {out}"]
        if kind == "cv":
            L.append("action workingpoint.frequency 1000000")
        n = len(self.runs) + 1
        self.runs.append(dict(run=n, tag=tag, kind=kind, file=out, study=study, def_file=fn,
                              sets=" ; ".join(sets), T=T, **(meta or {})))


def wf_tag(wf):
    return f"WF{int(round(wf * 100)):03d}"


def build():
    B = Builder()
    WF_ALL = [round(4.0 + 0.1 * i, 2) for i in range(17)]          # 4.0 .. 5.6
    WF_LOW, WF_HIGH = 4.5, 5.1                                       # representative low / Au
    WF_6 = [4.2, 4.4, 4.6, 4.8, 5.0, 5.2]
    NSETS = ["A", "B"]

    def base_def(struct, nset, wf, extra="", nit=None, sn_back=1e7, light=1.0, **kw):
        name = f"{skey(struct, nset)}_{wf_tag(wf)}{extra}"
        title = f"{name}: HTL (absorber->metal) = {'/'.join(STRUCTS[struct]) or 'none'}, NiOx set {nset}, WF {wf} eV"
        return B.deffile(name, title, stack(struct, nset, **kw), wf=wf, nit=nit, sn_back=sn_back, light=light)

    def variants():
        """(struct, nset) pairs: NiOx-containing structures run with both NiOx sets"""
        out = []
        for s in STRUCTS:
            out += [(s, n) for n in NSETS] if "NiOx" in STRUCTS[s] else [(s, "A")]
        return out

    # ---------------- V: validation (S1, Stanic 2022)
    B.section("V  validation: Stanic et al. 2022 experimental FAPbI3 cell (target Voc 0.93 V, FF 57.62 %)")
    vfn = B.deffile("VAL_Stanic2022", "Validation: Au/spiro 500/FAPbI3 550/BaTiO3 300/TiO2 100/FTO 300 (S1 Table 1)",
                    [V_spiro(), V_FAPI(), V_BTO(), V_TiO2(), V_FTO()], wf=5.1, nit={"abs_htl": 0, "etl_abs": 0})
    B.run("V_Stanic2022", "V", vfn, meta=dict(struct="VAL"))
    B.run("V_Stanic2022", "V", vfn, kind="qe", meta=dict(struct="VAL"))

    # ---------------- 1,2,3,7: core work-function sweep for every structure
    B.section("WF  objectives 1, 2, 3, 7: all structures x back-contact WF 4.0-5.6 eV (step 0.1)")
    for s, n in variants():
        for wf in WF_ALL:
            fn = base_def(s, n, wf)
            B.run(f"WF_{skey(s, n)}_{wf_tag(wf)}", "WF", fn, meta=dict(struct=s, nset=n, wf=wf))

    # ---------------- 4: thickness
    B.section("T  objective 4: Cu2O x NiOx thickness map (main structure CN and reverse NC) at WF 4.5 and 5.1")
    DS = [10, 20, 30, 50, 75, 100, 150, 200]
    for s, n in [("CN", "A"), ("NC", "A"), ("NC", "B")]:
        for wf in (WF_LOW, WF_HIGH):
            fn = base_def(s, n, wf)
            iC, iN = layer_index(s, "Cu2O"), layer_index(s, "NiOx")
            for dC in DS:
                for dN in DS:
                    if s != "CN" and n == "B" and (dC not in (10, 50, 200) and dN not in (10, 50, 200)):
                        continue                    # fallback set: reduced map (rows/columns 10, 50, 200 nm)
                    B.run(f"T_{skey(s, n)}_{wf_tag(wf)}_C{dC:03d}_N{dN:03d}", "T", fn,
                          sets=[f"set layer{iC}.thickness {dC / 1000}", f"set layer{iN}.thickness {dN / 1000}"],
                          meta=dict(struct=s, nset=n, wf=wf, dC=dC, dN=dN))
    B.section("TR thickness ratio at fixed total 100 nm x WF (innovation 3: ratio vs low WF)")
    for s, n in [("CN", "A"), ("NC", "A"), ("NC", "B")]:
        iC, iN = layer_index(s, "Cu2O"), layer_index(s, "NiOx")
        for wf in WF_6:
            fn = base_def(s, n, wf)
            for dC in (10, 25, 50, 75, 90):
                dN = 100 - dC
                B.run(f"TR_{skey(s, n)}_{wf_tag(wf)}_C{dC:03d}", "TR", fn,
                      sets=[f"set layer{iC}.thickness {dC / 1000}", f"set layer{iN}.thickness {dN / 1000}"],
                      meta=dict(struct=s, nset=n, wf=wf, dC=dC, dN=dN))
    B.section("TS single-layer thickness (C, N) at WF 4.5 and 5.1")
    for s, n in [("C", "A"), ("N", "A"), ("N", "B")]:
        m = STRUCTS[s][0]
        for wf in (WF_LOW, WF_HIGH):
            fn = base_def(s, n, wf)
            for d in DS:
                B.run(f"TS_{skey(s, n)}_{wf_tag(wf)}_d{d:03d}", "TS", fn,
                      sets=[f"set layer1.thickness {d / 1000}"],
                      meta=dict(struct=s, nset=n, wf=wf, **({"dC": d} if m == "Cu2O" else {"dN": d})))

    # ---------------- 5: acceptor density
    NA = [1e14, 1e15, 1e16, 1e17, 1e18, 1e19, 1e20]
    B.section("NA objective 5: NA(Cu2O) x NA(NiOx) map for CN and NC at WF 4.5 and 5.1")
    for s, n in [("CN", "A"), ("NC", "A"), ("NC", "B")]:
        iC, iN = layer_index(s, "Cu2O"), layer_index(s, "NiOx")
        for wf in (WF_LOW, WF_HIGH):
            fn = base_def(s, n, wf)
            for a in NA:
                for b in NA:
                    if n == "B" and (a not in (1e16, 1e18, 1e20) and b not in (1e16, 1e18, 1e20)):
                        continue
                    B.run(f"NA_{skey(s, n)}_{wf_tag(wf)}_C{int(math.log10(a))}_N{int(math.log10(b))}", "NA", fn,
                          sets=[f"set layer{iC}.na {a:.0E}", f"set layer{iN}.na {b:.0E}"],
                          meta=dict(struct=s, nset=n, wf=wf, NA_C=a, NA_N=b))
    B.section("NW objectives 5+7: NA of the metal-side layer x WF (4.0-5.6) -> low-WF tolerance vs doping")
    for s, n in variants():
        if s == "0":
            continue
        metal_side = STRUCTS[s][-1]
        il = layer_index(s, metal_side)
        for wf in WF_ALL:
            fn = base_def(s, n, wf)
            for a in (1e16, 1e17, 1e19, 1e20):          # 1e18 = baseline, already in WF sweep
                B.run(f"NW_{skey(s, n)}_{wf_tag(wf)}_NA{int(math.log10(a))}", "NW", fn,
                      sets=[f"set layer{il}.na {a:.0E}"],
                      meta=dict(struct=s, nset=n, wf=wf, NA_metal_side=a, metal_side=metal_side))

    # ---------------- 6: interface defects
    NIT = [1e9, 1e10, 1e11, 1e12, 1e13, 1e14]
    SN = [1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7]
    B.section("IF objective 6: Nit at FAPbI3/HTL1, HTL1/HTL2 ; back-contact Sn (HTL/metal) ; WF 4.5 and 5.1")
    for s, n in [("CN", "A"), ("NC", "A"), ("NC", "B"), ("C", "A"), ("N", "A"), ("N", "B")]:
        for wf in (WF_LOW, WF_HIGH):
            places = ["abs_htl"] + (["htl_htl"] if len(STRUCTS[s]) == 2 else [])
            for p in places:
                for v in NIT:
                    if v == NIT0:
                        continue                    # baseline exists in WF sweep
                    fn = base_def(s, n, wf, extra=f"_{p}{int(math.log10(v))}", nit={p: v})
                    B.run(f"IF_{skey(s, n)}_{wf_tag(wf)}_{p}_{int(math.log10(v))}", "IF", fn,
                          meta=dict(struct=s, nset=n, wf=wf, interface=p, Nit=v))
            for v in SN:
                if v == 1e7:
                    continue
                fn = base_def(s, n, wf, extra=f"_Sn{int(math.log10(v))}", sn_back=v)
                B.run(f"IF_{skey(s, n)}_{wf_tag(wf)}_Snback_{int(math.log10(v))}", "IF", fn,
                      meta=dict(struct=s, nset=n, wf=wf, interface="back_Sn", Sn=v))
    B.section("IFW Nit(FAPbI3/HTL) x WF for CN (does a defective interface narrow the WF window?)")
    for v in (1e12, 1e14):
        for wf in WF_ALL:
            fn = base_def("CN", "A", wf, extra=f"_abs_htl{int(math.log10(v))}", nit={"abs_htl": v})
            B.run(f"IFW_CNA_{wf_tag(wf)}_abs_htl_{int(math.log10(v))}", "IFW", fn,
                  meta=dict(struct="CN", nset="A", wf=wf, interface="abs_htl", Nit=v))
    B.section("IFE SnO2/FAPbI3 Nit (front-interface reference) for CN at WF 5.1")
    for v in NIT:
        if v == NIT0:
            continue
        fn = base_def("CN", "A", WF_HIGH, extra=f"_etl_abs{int(math.log10(v))}", nit={"etl_abs": v})
        B.run(f"IFE_CNA_{wf_tag(WF_HIGH)}_etl_abs_{int(math.log10(v))}", "IFE", fn,
              meta=dict(struct="CN", nset="A", wf=WF_HIGH, interface="etl_abs", Nit=v))

    # ---------------- diagnostics
    DIAG = [("0", "A"), ("C", "A"), ("N", "A"), ("N", "B"), ("CN", "A"), ("NC", "A"), ("NC", "B")]
    B.section("LI diagnostics: light intensity 0.05-1 sun (ideality factor from Voc vs ln I)")
    for s, n in DIAG:
        for wf in (WF_LOW, WF_HIGH):
            for I in (0.05, 0.1, 0.2, 0.5, 1.0):
                fn = base_def(s, n, wf, extra=f"_L{int(round(I * 100)):03d}", light=I)
                B.run(f"LI_{skey(s, n)}_{wf_tag(wf)}_L{int(round(I * 100)):03d}", "LI", fn,
                      meta=dict(struct=s, nset=n, wf=wf, light=I))
    B.section("TT diagnostics: temperature 280-360 K (activation energy from Voc(T))")
    for s, n in DIAG:
        for wf in (WF_LOW, WF_HIGH):
            fn = base_def(s, n, wf)
            for T in (280, 300, 320, 340, 360):
                B.run(f"TT_{skey(s, n)}_{wf_tag(wf)}_T{T}", "TT", fn, T=T, meta=dict(struct=s, nset=n, wf=wf))
    B.section("NT absorber bulk Nt 1e13-1e16 (CN, C, N) at WF 4.5 and 5.1")
    for s, n in [("CN", "A"), ("C", "A"), ("N", "A")]:
        ia = layer_index(s, "FAPbI3")
        for wf in (WF_LOW, WF_HIGH):
            fn = base_def(s, n, wf)
            for e in (13, 15, 16):
                B.run(f"NT_{skey(s, n)}_{wf_tag(wf)}_Nt{e}", "NT", fn, sets=[f"set layer{ia}.defect1.ntotal 1E{e}"],
                      meta=dict(struct=s, nset=n, wf=wf, Nt_abs=10.0 ** e))
    B.section("CHI NiOx electron affinity 1.46-2.10 (N, NC) at WF 4.5 and 5.1 (spike height / convergence)")
    for s in ("N", "NC"):
        iN = layer_index(s, "NiOx")
        for wf in (WF_LOW, WF_HIGH):
            fn = base_def(s, "A", wf)
            for chi in (1.46, 1.6, 1.77, 1.9, 2.1):
                B.run(f"CHI_{s}A_{wf_tag(wf)}_chi{int(round(chi * 100)):03d}", "CHI", fn,
                      sets=[f"set layer{iN}.chi {chi}"], meta=dict(struct=s, nset="A", wf=wf, chi_NiOx=chi))
    B.section("SEN sensitivity: Cu2O Nc 2e17 (as printed in S3) and NiOx hole mobility 1e-2 (measured, S6)")
    for wf in (WF_LOW, WF_HIGH):
        for s in ("CN", "C"):
            fn = base_def(s, "A", wf, extra="_CuNc2e17", cu_nc=2e17)
            B.run(f"SEN_{s}_{wf_tag(wf)}_CuNc2e17", "SEN", fn, meta=dict(struct=s, nset="A", wf=wf, case="Cu2O Nc 2e17"))
        for s in ("CN", "N"):
            fn = base_def(s, "A", wf, extra="_NimuP1e-2", ni_mup=1e-2)
            B.run(f"SEN_{s}A_{wf_tag(wf)}_NimuP", "SEN", fn, meta=dict(struct=s, nset="A", wf=wf, case="NiOx mup 1e-2"))
    B.section("QE external quantum efficiency (all structures, WF 4.5 and 5.1)")
    for s, n in DIAG:
        for wf in (WF_LOW, WF_HIGH):
            B.run(f"QE_{skey(s, n)}_{wf_tag(wf)}", "QE", base_def(s, n, wf), kind="qe",
                  meta=dict(struct=s, nset=n, wf=wf))
    B.section("CV dark C-V at 1 kHz (Mott-Schottky / built-in voltage), WF 4.5 and 5.1")
    for s, n in DIAG:
        for wf in (WF_LOW, WF_HIGH):
            B.run(f"CV_{skey(s, n)}_{wf_tag(wf)}", "CV", base_def(s, n, wf), kind="cv",
                  meta=dict(struct=s, nset=n, wf=wf))
    B.section("EB OPTIONAL LAST BLOCK: energy bands at 0 V (if SCAPS rejects 'save results.eb', all data above is already saved)")
    for s, n in [("C", "A"), ("N", "A"), ("CN", "A"), ("NC", "A"), ("NC", "B")]:
        for wf in (WF_LOW, WF_HIGH):
            B.run(f"EB_{skey(s, n)}_{wf_tag(wf)}", "EB", base_def(s, n, wf), kind="eb",
                  meta=dict(struct=s, nset=n, wf=wf))
    B.section(f"finished: {len(B.runs)} runs")
    return B


def write(B):
    if os.path.isdir(PKG):
        shutil.rmtree(PKG)
    os.makedirs(DEF_DIR)
    for fn, txt in B.defs.items():
        with open(os.path.join(DEF_DIR, fn), "w", newline="", encoding="ascii") as fh:
            fh.write(txt)
    with open(os.path.join(DEF_DIR, "CN_study.script"), "w", newline="", encoding="ascii") as fh:
        fh.write("\r\n".join(B.L) + "\r\n")
    # backup: the same runs split into 4 shorter scripts (use only if SCAPS refuses the long script)
    secs, cur = [], []
    for line in B.L[3:]:
        if line.startswith("// =====") and cur:
            secs.append(cur)
            cur = []
        cur.append(line)
    secs.append(cur)
    total = sum(sum(l == "calculate singleshot" for l in sec) for sec in secs)
    parts, part, cnt = [], [], 0
    for sec in secs:
        part += sec
        cnt += sum(l == "calculate singleshot" for l in sec)
        if cnt >= total / 4 * (len(parts) + 1) and len(parts) < 3:
            parts.append(part)
            part = []
    parts.append(part)
    os.makedirs(os.path.join(DEF_DIR, "backup"))
    for i, part in enumerate(p for p in parts if p):
        hdr = [f"// backup part {i + 1} of CN_study.script", "set errorhandling.overwritefile"]
        with open(os.path.join(DEF_DIR, "backup", f"CN_part{i + 1}.script"), "w", newline="", encoding="ascii") as fh:
            fh.write("\r\n".join(hdr + part) + "\r\n")
    keys = []
    for r in B.runs:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(PKG, "run_manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(B.runs)
    n_iv = sum(r["kind"] == "iv" for r in B.runs)
    n_main = sum(r["kind"] != "eb" for r in B.runs)
    install = r"""@echo off
REM 1) Finds SCAPS, 2) copies the .def files and CN_study.script into the SCAPS folders
REM Program Files needs admin rights: the bat restarts itself as administrator
net session >nul 2>&1
if errorlevel 1 (
  echo Asking for administrator rights ... click Yes
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
cd /d "%~dp0"
echo Searching for SCAPS (1-3 minutes) ...
powershell -NoProfile -Command "$p='C:\Program Files (x86)\Scaps3306'; if(Test-Path (Join-Path $p 'scaps3306.exe')){$d=$p}else{$s=Get-ChildItem -Path C:\,D:\ -Filter 'scaps*.exe' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1; if(-not $s){Write-Host 'SCAPS NOT FOUND'; exit 1}; $d=$s.DirectoryName}; Set-Content -Path scaps_path.txt -Value $d; New-Item -ItemType Directory -Force -Path (Join-Path $d 'script') | Out-Null; New-Item -ItemType Directory -Force -Path (Join-Path $d 'def') | Out-Null; Copy-Item def\CNd_*.def (Join-Path $d 'def') -Force; Copy-Item def\CN_study.script (Join-Path $d 'script') -Force; Copy-Item def\backup\CN_part*.script (Join-Path $d 'script') -Force; $n=(Get-ChildItem (Join-Path $d 'def') -Filter 'CNd_*.def').Count; Write-Host ('Installed into: ' + $d + '   def files: ' + $n + ' (expected %NDEF%)'); if($n -lt %NDEF%){Write-Host 'NOT ALL FILES COPIED'; exit 1}"
if errorlevel 1 ( echo [ERROR] install failed - take a screenshot of this window & pause & exit /b 1 )
echo.
echo DONE. Open SCAPS with "Run as administrator" -^> Script set-up -^> CN_study.script -^> Execute script
echo Set Windows to never sleep before starting (about %HOURS% hours).
pause
""".replace("%NDEF%", str(len(B.defs))).replace("%HOURS%", f"{len(B.runs) * 5 / 3600:.0f}-{len(B.runs) * 8 / 3600:.0f}")
    collect = r"""@echo off
REM Collects all study outputs (CN_*) into 3 small zips next to this file (each < 10 MB)
cd /d "%~dp0"
powershell -NoProfile -Command "$d = Get-Content scaps_path.txt; $f = @(Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_*.iv','CN_*.qe','CN_*.cv','CN_*.eb' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Group-Object Name | ForEach-Object { $_.Group[0] }); Write-Host ('files found: ' + $f.Count + ' of %NMAIN% (+%NEB% optional band files)'); $g = @{ 'CN_results_1.zip' = '^CN_(V|WF|T|TR|TS)_'; 'CN_results_2.zip' = '^CN_(NA|NW)_'; 'CN_results_3.zip' = '^CN_(IF|IFW|IFE|LI|TT|NT|CHI|SEN|QE|CV|EB)_' }; foreach ($k in $g.Keys) { $s = @($f | Where-Object { $_.Name -match $g[$k] }); if ($s.Count -gt 0) { Compress-Archive -Path $s.FullName -DestinationPath (Join-Path (Get-Location) $k) -Force; $z = Get-Item $k; Write-Host ($k + ': ' + $s.Count + ' files, ' + [math]::Round($z.Length/1MB,1) + ' MB') } }"
echo.
echo Keep the 3 zip files (CN_results_1/2/3.zip) for the analysis.
pause
""".replace("%NMAIN%", str(n_main)).replace("%NEB%", str(len(B.runs) - n_main))
    progress = r"""@echo off
REM Shows how many of the %NRUN% SCAPS runs are finished and an estimate of the time left
cd /d "%~dp0"
powershell -NoProfile -Command "$d = 'C:\Program Files (x86)\Scaps3306'; if (Test-Path scaps_path.txt) { $d = Get-Content scaps_path.txt }; $f = @(Get-ChildItem -Path $d, (Join-Path $env:LOCALAPPDATA 'VirtualStore') -Recurse -Force -Include 'CN_*.iv','CN_*.qe','CN_*.cv','CN_*.eb' -ErrorAction SilentlyContinue | Group-Object Name | ForEach-Object { $_.Group[0] } | Sort-Object LastWriteTime); $n = $f.Count; $t = %NRUN%; Write-Host ('done: ' + $n + ' of ' + $t + '   left: ' + ($t - $n) + '   (' + [math]::Round(100*$n/$t,1) + ' %%)'); if ($n -gt 1) { $s = ($f[-1].LastWriteTime - $f[0].LastWriteTime).TotalSeconds / ($n - 1); $m = [math]::Round($s*($t-$n)/60); Write-Host ('last file: ' + $f[-1].Name + '  at ' + $f[-1].LastWriteTime.ToString('HH:mm')); Write-Host ('average ' + [math]::Round($s,1) + ' s per run  ->  about ' + [math]::Floor($m/60) + ' h ' + ($m %% 60) + ' min left') }"
pause
""".replace("%NRUN%", str(len(B.runs)))
    for name in ("resume.ps1", "4_RESUME.bat"):
        src = os.path.join(HERE, "resume_tools", name)
        with open(src, encoding="ascii") as fh:
            txt = fh.read()
        with open(os.path.join(PKG, name), "w", newline="", encoding="ascii") as fh:
            fh.write(txt.replace("\r\n", "\n").replace("\n", "\r\n"))
    for name, txt in (("1_INSTALL.bat", install), ("2_COLLECT.bat", collect), ("3_PROGRESS.bat", progress)):
        with open(os.path.join(PKG, name), "w", newline="", encoding="ascii") as fh:
            fh.write(txt.replace("\n", "\r\n"))
    print(f"{len(B.defs)} def files, {len(B.runs)} runs ({n_iv} J-V), script lines {len(B.L)}")
    from collections import Counter
    print(Counter(r["study"] for r in B.runs))


if __name__ == "__main__":
    write(build())
