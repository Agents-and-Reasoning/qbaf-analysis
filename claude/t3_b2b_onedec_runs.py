"""T3/B2b: 1-decimal exhaustive searches (all IS in {0,0.1,...,1}) for the shapes of the featured witnesses.
Writes t3_data/b2b/onedec.json. [Added by Claude]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
import t3_b2b_helpers as H  # noqa: E402
from t3_b2b_onedec import onedec  # noqa: E402

A2 = [("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'")]
SHAPES = [  # (label, sem, att, sup)
    ("EB AOMT n5 core", "EulerBased", A2, []),
    ("EB SOMT n5 core", "EulerBased", [], A2),
    ("QE SOMT n5 core", "QuadraticEnergy", [], A2),
    ("QE SOMT n4", "QuadraticEnergy", [], [("x", "t"), ("x", "t'"), ("z1", "t")]),
    ("QE SOMT n5 (1,2)+z", "QuadraticEnergy", [], [("x", "c1"), ("x", "t"), ("c1", "t'"), ("z1", "c1")]),
    ("SD AOMT n6", "SquaredDFQuAD", A2 + [("z1", "a")], []),
    ("EBT AOMT n6", "EulerBasedTop", A2 + [("z1", "a"), ("z1", "t'")], []),
    ("SD SOMT n5", "SquaredDFQuAD", [], [("x", "c1"), ("x", "t"), ("c1", "t'"), ("z1", "t")]),
    ("EBT AO n4", "EulerBasedTop", [("x", "c1"), ("x", "t"), ("c1", "t"), ("t", "t'")], []),
    ("SD AO n4", "SquaredDFQuAD", [("x", "c1"), ("x", "t"), ("c1", "t"), ("t", "t'")], []),
    ("EB AO n4", "EulerBased", [("x", "t"), ("x", "t'"), ("t", "t'"), ("z1", "t")], []),
    ("QE SO n3", "QuadraticEnergy", [], [("x", "t"), ("x", "t'"), ("t", "t'")]),
    ("SD SO n3", "SquaredDFQuAD", [], [("x", "t"), ("x", "t'"), ("t", "t'")]),
    ("QE SO n4", "QuadraticEnergy", [], [("x", "t"), ("x", "c2"), ("t", "c2"), ("t", "t'"), ("c2", "t'")]),
    ("SD SO n4", "SquaredDFQuAD", [], [("x", "c1"), ("x", "t"), ("x", "t'"), ("c1", "t")]),
    ("EB SO n4", "EulerBased", [], [("x", "c1"), ("x", "t"), ("x", "t'"), ("c1", "t"), ("t", "t'")]),
    ("DFQuAD MT n4", "DFQuAD", [("z1", "t")], [("x", "t"), ("x", "t'")]),
    ("DFQuAD MT n5", "DFQuAD", [("x", "c1"), ("x", "t")], [("c1", "t'"), ("z1", "c1")]),
]

if __name__ == "__main__":
    out = []
    for label, sem, att, sup in SHAPES:
        names = sorted({a for e in att + sup for a in e})
        G = L.QBAG({a: 0.5 for a in names}, att=att, sup=sup)
        free = [a for a in names if a != "x"]
        r = onedec(G, sem, free)
        rec = {"label": label, "sem": sem, "att": att, "sup": sup, "free": free,
               "n_assignments": r["n_assignments"],
               "best_g1": r["g1"][0] if r["g1"][0][0] > H.NOISE else None,
               "best_g01": r["g01"][0] if r["g01"][0][0] > H.NOISE else None}
        out.append(rec)
        print(label, rec["n_assignments"], rec["best_g1"], rec["best_g01"], flush=True)
    H.save_json(out, os.path.join(HERE, "t3_data", "b2b", "onedec.json"))
