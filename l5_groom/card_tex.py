"""Strand-clump atlas for the hair cards (painted procedurally, not scanned). 8 tiles side by side, root at the bottom (v = 0), tip at the top.
tiles 0-3 dense clumps (base layer), 4-5 medium (breakup), 6 wisps (flyaways), 7 short fine stubble (hairline / fade transition).
Writes l5_groom/card_atlas.png, RGBA: R = strand brightness, G = root-to-tip gradient, B = strand id, A = coverage. usage: card_tex.py [seed=1]"""
import numpy as np, cv2, sys
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1); TW, TH, SS = 256, 1024, 3; NT = 8
SPEC = [(170, 1.0, 3), (170, 1.0, 2), (150, 0.95, 4), (190, 1.0, 3), (70, 0.9, 2), (55, 0.85, 3), (16, 0.9, 5), (120, 0.45, 12)]      # strands, max length (tile heights), tips they gather into
at = np.zeros((TH, TW * NT, 4), np.float32)
for t, (ns, lmax, ntip) in enumerate(SPEC):
    w, h = TW * SS, TH * SS; A = np.zeros((h, w), np.float32); R = np.zeros((h, w), np.float32); B = np.zeros((h, w), np.float32)
    tips = rng.uniform(0.2, 0.8, ntip); order = rng.permutation(ns)
    for k in order:
        x0 = rng.uniform(0.10, 0.90); tp = tips[rng.integers(ntip)]; ln = lmax * (rng.uniform(0.55, 1.0) if t < 7 else rng.uniform(0.3, 1.0)); x1 = (tp + (x0 - tp) * rng.uniform(0.15, 0.5) + rng.normal(0, 0.03)) if t < 7 else x0 + rng.normal(0, 0.04); bow = rng.normal(0, 0.03); u = np.linspace(0, 1, 24)
        x = x0 + (x1 - x0) * u ** 1.3 + bow * np.sin(np.pi * u); y = u * ln * 0.97 + 0.0; val = rng.uniform(0.35, 1.0); sid = rng.random(); th0 = rng.uniform(2.2, 3.4) * SS * (0.75 if t >= 6 else 1.0)
        for i in range(23):
            p0 = (int(x[i] * w), int(h - 1 - y[i] * h)); p1 = (int(x[i + 1] * w), int(h - 1 - y[i + 1] * h)); th = max(1, int(round(th0 * (1 - 0.75 * u[i] ** 1.5))))
            cv2.line(A, p0, p1, 1.0, th, cv2.LINE_AA); cv2.line(R, p0, p1, val, th, cv2.LINE_AA); cv2.line(B, p0, p1, sid, th, cv2.LINE_AA)
    A, R, B = [cv2.resize(m, (TW, TH), interpolation=cv2.INTER_AREA) for m in (A, R, B)]
    if t < 6:      # solid body near the root so dense cards have no pinholes at the base
        v = 1 - (np.arange(TH)[:, None] + 0.5) / TH; xx = (np.arange(TW)[None] + 0.5) / TW; body = np.clip((0.42 - v) / 0.3, 0, 1) * np.clip((0.42 - np.abs(xx - 0.5)) / 0.25, 0, 1) * (0.6 if t < 4 else 0.25); R = np.where(A > 0.05, R, 0.45); A = np.maximum(A, body)
    R = np.where(A > 0.02, R / np.maximum(A, 0.02) * np.minimum(A, 1) if False else R, 0.5)
    sl = np.s_[:, t * TW:(t + 1) * TW]; at[sl + (0,)] = R; at[sl + (2,)] = B; at[sl + (3,)] = A
at[..., 1] = (1 - (np.arange(TH)[:, None] + 0.5) / TH); at[..., 3] *= np.clip(at[..., 1:2][..., 0] / 0.05, 0, 1)      # roots fade in, no hard card edge
# bleed colour into the transparent texels (no dark fringes when filtered)
for c in (0, 2):
    m = at[..., 3] > 0.3; num = cv2.GaussianBlur(at[..., c] * m, (0, 0), 6); den = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6); at[..., c] = np.where(m, at[..., c], num / np.maximum(den, 1e-3))
cv2.imwrite('l5_groom/card_atlas.png', np.clip(at[..., [2, 1, 0, 3]] * 255, 0, 255).astype(np.uint8)); print(dict(size=[TW * NT, TH], coverage_per_tile=[round(float(at[:, t * TW:(t + 1) * TW, 3].mean()), 2) for t in range(NT)]))
