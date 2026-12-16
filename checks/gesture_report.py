# Отчет за пробата с истински пръст: къде е сцената на екрана във всеки кадър на видеото и какво казва страницата.
#   python3 checks/gesture_report.py out/<номер>/gesture-top
import sys, json, subprocess, numpy as np, pathlib
import cv2
d = pathlib.Path(sys.argv[1]); d = next(p.parent for p in d.rglob("log.jsonl"))
rows, marks, off = [], [], None
for l in open(d / "log.jsonl"):
    j = json.loads(l)
    if j["rows"]:
        if rows and j["rows"][0][0] < rows[-1][0] - 5: rows, marks = [], []      # ново зареждане
        rows += j["rows"]
    else: marks.append((j["at"], j["path"][8:]))
for m in marks:
    if m[1].startswith("units"): print(m[1][:120])
R = np.array([r[:16] for r in rows], float); dt = np.diff(R[:, 0])
print(f"кадри {len(R)}  медиана {np.median(dt):.0f} ms  p95 {np.percentile(dt,95):.0f} ms  най-дълъг {dt.max():.0f} ms")
for n, c in [("сцената.top", 2), ("сцената.h", 3), ("кадърът.top", 4), ("кадърът.h", 5), ("innerHeight", 6), ("vv.height", 7), ("vv.offsetTop", 8), ("canvas.w", 10), ("canvas.h", 11), ("fx.w", 12), ("fx.h", 13), ("scrollHeight", 15)]:
    v = R[:, c]; print(f"{n:14s} {v.min():9.2f} … {v.max():9.2f}  стойности {len(np.unique(v))}  смени {(np.abs(np.diff(v))>0.01).sum()}")
s = R[:, 9]; ds = np.diff(s); sg = np.sign(ds[np.abs(ds) > 5e-4]); print("филмът: обръщания на посоката", int((np.diff(sg) != 0).sum()))
# видеото: белезите (розово = в сцената, зелено = в кадъра, жълто = fixed)
cap = cv2.VideoCapture(str(d / "rec.mov")); Y = []
COL = {"сцена": ((255, 0, 255), 0), "кадър": ((0, 255, 0), 1), "fixed": ((0, 255, 255), 2)}  # BGR
k = None
while True:
    ok, f = cap.read()
    if not ok: break
    t = cap.get(cv2.CAP_PROP_POS_MSEC); k = k or f.shape[1] / 402
    strip = f[:, : int(50 * k)].astype(int); row = [t]
    for n, (c, i) in COL.items():
        x0, x1 = int((16 * i + 3) * k), int((16 * i + 11) * k); p = strip[:, x0:x1].mean(1)
        hit = np.where(np.abs(p - np.array(c)).sum(1) < 150)[0]; row.append(hit.mean() / k if len(hit) > 5 * k else np.nan)
    Y.append(row)
Y = np.array(Y); np.save(d / "y.npy", Y); print("видео кадри", len(Y), "сек", round(Y[-1, 0] / 1000, 1))
for i, n in enumerate(COL, 1):
    v = Y[:, i]; g = ~np.isnan(v)
    if g.sum() < 5: print(n, "няма белег"); continue
    e = np.abs(np.diff(v[g])); print(f"{n:6s} на екрана: {np.nanmin(v):.1f} … {np.nanmax(v):.1f} pt, скокове >1pt: {(e>1).sum()}, >4pt: {(e>4).sum()}, най-голям {e.max():.1f}")
# подписът на треперенето: белегът отскача за 1–3 кадъра и се връща на същото място
def shake(v):
    out = []
    for i in range(1, len(v) - 4):
        if np.isnan(v[i - 1]) or np.isnan(v[i]) or abs(v[i] - v[i - 1]) < 1.2: continue
        for k in (1, 2, 3):
            if not np.isnan(v[i + k]) and abs(v[i + k] - v[i - 1]) < 0.7: out.append((i, v[i] - v[i - 1])); break
    return out
for i, n in enumerate(COL, 1):
    q = shake(Y[:, i]); print(f"{n:6s} ТРЕПЕРЕНЕ (отскок и връщане): {len(q)}", " най-голям", round(max([abs(a) for _, a in q] or [0]), 1), "pt", [(round(Y[k, 0] / 1000, 1), round(float(a), 1)) for k, a in q[:12]])
