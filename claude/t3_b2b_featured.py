"""T3/B2b: the featured witnesses (explicit IS values, chosen from the cached searches), written to
t3_data/b2b/featured.json for the notebook. [Added by Claude]
Each entry: id, sem, tau, att, sup, points, notes (+ paper_ref). The notebook re-certifies all of them.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t3_b2b_helpers as H  # noqa: E402

A5 = [["x", "a"], ["a", "t"], ["x", "b"], ["b", "t'"]]
FEAT = {
    # EB attack-only multitree: n5 core (tau order a, t, b, t')
    "EB_AOMT_n5_nice": {"tau": [0.15, 0.37, 0.72, 0.45], "points": [0.0, 0.42, 1.0]},
    "EB_AOMT_n5_raw": {"tau": [0.6998341807047681, 0.49974157628262295, 0.15918017582380367,
                               0.4249615766320898], "points": [0.0, 0.4318, 1.0]},
}


def add(fid, rid, sem, tau, att, points, notes, sup=None, paper_ref=""):
    FEAT[fid] = {"id": rid, "sem": sem, "tau": tau, "att": att, "sup": sup or [], "points": points,
                 "notes": notes, "paper_ref": paper_ref}


def from_selected(source_prefix, kind=None):
    sel = H.load_json(os.path.join(HERE, "t3_data", "b2b", "selected.json"))
    c = [r for r in sel if r["source"].startswith(source_prefix) and (kind is None or r["kind"] == kind)]
    if not c:
        raise KeyError(source_prefix)
    return max(c, key=lambda r: r["margin_mp"])


def add_sel(fid, rid, source_prefix, notes, kind=None, sem=None):
    r = from_selected(source_prefix, kind)
    add(fid, rid, sem or r["sem"], r["tau"], r["att"], r["points"], notes, sup=r["sup"])
    return r


if __name__ == "__main__":
    # EBT: the same 5-argument graph (each argument has <= 1 attacker: Top = Sum)
    add("EBT_AOMT_n5_nice", "T3B2b-EBT-AOMT-strong-n5-nice", "EulerBasedTop",
        {"x": 0.5, "a": 0.15, "t": 0.37, "b": 0.72, "t'": 0.45}, A5, [0.0, 0.42, 1.0],
        "same graph as T3B2b-EB-AOMT-strong-n5-nice; every argument has at most one attacker, so EBT = EB here; "
        "n=5 is minimal for EBT attack-only multitrees (Theorem b2b-min(a)). Margin < 1e-3.")
    # QE support-only multitree, 5 arguments: 1-decimal and best 2-decimal (exhaustive)
    add("QE_SOMT_n5_1dec", "T3B2b-QE-SOMT-strong-n5-1dec", "QuadraticEnergy",
        {"x": 0.5, "a": 0.5, "t": 0.1, "b": 0.0, "t'": 0.3}, [], [0.0, 0.5, 1.0],
        "1-decimal IS and points; all FS rational at these points (Delta = -1/50, 0.0113122, -2/125)",
        sup=A5)
    add("QE_SOMT_n5_best", "T3B2b-QE-SOMT-strong-n5-best", "QuadraticEnergy",
        {"x": 0.5, "a": 0.0, "t": 0.23, "b": 0.52, "t'": 0.0}, [], [0.0, 0.53, 1.0],
        "best 2-decimal IS of the 5-argument support-only two-chain core (exhaustive, 76,923 of 52,025,100 "
        "pairs positive)", sup=A5)
    extra = json.load(open(os.path.join(HERE, "t3_data", "b2b", "featured_extra.json"))) \
        if os.path.exists(os.path.join(HERE, "t3_data", "b2b", "featured_extra.json")) else {}
    for fid, spec in extra.items():
        if "tau" in spec:
            add(fid, spec["id"], spec["sem"], spec["tau"], spec["att"], spec["points"], spec["notes"],
                sup=spec.get("sup"))
        else:
            add_sel(fid, spec["id"], spec["source"], spec["notes"], kind=spec.get("kind"), sem=spec.get("sem"))
    # EB best (largest margin found) is filled from the chain model / shapes by the caller via featured_extra
    with open(os.path.join(HERE, "t3_data", "b2b", "featured.json"), "w") as f:
        json.dump(FEAT, f, indent=1)
    print("featured:", list(FEAT))
