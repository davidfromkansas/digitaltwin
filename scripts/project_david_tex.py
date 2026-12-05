"""Project David's real iPhone front frame onto MetaHuman Head_Basecolor UV and match Body/Eyes."""
import os, cv2, numpy as np

ROOT = r"C:\Users\Administrator\repos\metahuman-twin"
MAPS_V4 = os.path.join(ROOT, "export", "David_DCC_v4", "David", "Maps")
OUT_MAPS = os.path.join(ROOT, "export", "David_Maps_Custom")
os.makedirs(OUT_MAPS, exist_ok=True)

# 1. Load UV triangles and rasterize 2048x2048 xyz + nrm maps
data = np.load(os.path.join(ROOT, "takes", "ref", "head_uv_tris.npz"))
pos = data["pos"]   # (N, 3, 3)
nrm = data["nrm"]   # (N, 3, 3)
uv  = data["uv"]    # (N, 3, 2)

S = 2048
xyz_map = np.zeros((S, S, 3), np.float32)
nrm_map = np.zeros((S, S, 3), np.float32)
valid   = np.zeros((S, S), np.bool_)

# UV (0,0) is bottom-left in Blender, image (0,0) is top-left
px = uv[:, :, 0] * (S - 1)
py = (1.0 - uv[:, :, 1]) * (S - 1)

x0 = np.clip(np.floor(px.min(axis=1)).astype(np.int32), 0, S - 1)
x1 = np.clip(np.ceil(px.max(axis=1)).astype(np.int32), 0, S - 1)
y0 = np.clip(np.floor(py.min(axis=1)).astype(np.int32), 0, S - 1)
y1 = np.clip(np.ceil(py.max(axis=1)).astype(np.int32), 0, S - 1)

for i in range(len(pos)):
    ax, ay = px[i, 0], py[i, 0]
    bx, by = px[i, 1], py[i, 1]
    cx, cy = px[i, 2], py[i, 2]
    denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(denom) < 1e-8:
        continue
    xs = np.arange(x0[i], x1[i] + 1, dtype=np.float32)
    ys = np.arange(y0[i], y1[i] + 1, dtype=np.float32)
    gx, gy = np.meshgrid(xs, ys)
    w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / denom
    w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / denom
    w2 = 1.0 - w0 - w1
    m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
    if not np.any(m):
        continue
    sub_y = slice(y0[i], y1[i] + 1)
    sub_x = slice(x0[i], x1[i] + 1)
    w = np.stack([w0[m], w1[m], w2[m]], axis=-1)  # (K, 3)
    xyz_map[sub_y, sub_x][m] = w @ pos[i]
    nrm_map[sub_y, sub_x][m] = w @ nrm[i]
    valid[sub_y, sub_x][m] = True

# Normalize normals
nl = np.linalg.norm(nrm_map, axis=-1, keepdims=True)
nrm_map = np.divide(nrm_map, np.maximum(nl, 1e-6))
print("Rasterized valid UV px:", int(valid.sum()))

# 2. Exact camera projection matching overlay_v4.jpg
# From measure_v4.py: EYE 3=(0.0340, -0.0987, 1.6117), EYE 4=(-0.0355, -0.0987, 1.6127)
mid = np.array([-0.00075, -0.0987, 1.6122], np.float32)
cam = np.array([mid[0], mid[1] - 0.52, mid[2] - 0.015], np.float32)
f_px = (44.4 / 36.0) * 720.0

# Similarity transform clay -> photo (from overlay_v4.jpg)
src_pts = np.float32([[300.6, 604.6], [422.0, 607.0]])
dst_pts = np.float32([[271.0, 616.7], [420.7, 615.5]])
v1 = src_pts[1] - src_pts[0]; v2 = dst_pts[1] - dst_pts[0]
scale = np.linalg.norm(v2) / np.linalg.norm(v1)
ang = np.arctan2(v2[1], v2[0]) - np.arctan2(v1[1], v1[0])
c, s = scale * np.cos(ang), scale * np.sin(ang)
M = np.array([[c, -s, dst_pts[0][0] - (c * src_pts[0][0] - s * src_pts[0][1])],
              [s,  c, dst_pts[0][1] - (s * src_pts[0][0] + c * src_pts[0][1])]], dtype=np.float32)

# Project UV xyz -> clay -> photo
dx = xyz_map[:, :, 0] - cam[0]
dy = np.maximum(xyz_map[:, :, 1] - cam[1], 0.05)
dz = xyz_map[:, :, 2] - cam[2]
u_clay = 360.0 + f_px * (dx / dy)
v_clay = 640.0 - f_px * (dz / dy)
u_photo = M[0, 0] * u_clay + M[0, 1] * v_clay + M[0, 2]
v_photo = M[1, 0] * u_clay + M[1, 1] * v_clay + M[1, 2]

photo = cv2.imread(os.path.join(ROOT, "takes", "ref", "f36.png"))  # BGR
H, W = photo.shape[:2]
proj_bgr = cv2.remap(photo, u_photo.astype(np.float32), v_photo.astype(np.float32),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# 3. Build clean face mask (front-facing skin only, excluding hair, green bg, ears, neck)
# Detect skin vs hair/green-bg in projected image
hsv = cv2.cvtColor(proj_bgr, cv2.COLOR_BGR2HSV)
# Exclude dark hair (V < 75) and green screen (H in 40..95, S > 40)
is_hair = hsv[:, :, 2] < 85
is_green = (hsv[:, :, 0] > 35) & (hsv[:, :, 0] < 100) & (hsv[:, :, 1] > 35)
# Also erode away from hair/green boundaries so hair fringe doesn't bleed onto forehead
bad_px = (is_hair | is_green).astype(np.uint8)
bad_px = cv2.dilate(bad_px, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))

# Geometric face mask: facing camera (-Y normal), within face X/Z bounds
ny = -nrm_map[:, :, 1]  # +1 facing directly toward camera
x_c = xyz_map[:, :, 0]
z_c = xyz_map[:, :, 2]
y_c = xyz_map[:, :, 1]

in_lip = (np.abs(xyz_map[:,:,0]) < 0.032) & (xyz_map[:,:,2] > 1.515) & (xyz_map[:,:,2] < 1.552)
w_nrm = np.where(in_lip, np.clip((ny - 0.05) / 0.25, 0.0, 1.0), np.clip((ny - 0.30) / 0.35, 0.0, 1.0))
w_x   = np.clip((0.088 - np.abs(x_c)) / 0.018, 0.0, 1.0)
w_zt  = np.clip((1.695 - z_c) / 0.025, 0.0, 1.0)
w_zb  = np.clip((z_c - 1.475) / 0.025, 0.0, 1.0)
w_y   = np.clip((-0.025 - y_c) / 0.025, 0.0, 1.0)
in_img = (u_photo >= 10) & (u_photo < W - 10) & (v_photo >= 10) & (v_photo < H - 10)

mask = valid.astype(np.float32) * in_img.astype(np.float32) * w_nrm * w_x * w_zt * w_zb * w_y * (1.0 - bad_px.astype(np.float32))
# Smooth feather the mask
mask = cv2.GaussianBlur(mask, (61, 61), 0)
mask = np.clip(mask, 0.0, 1.0)

# 4. Color-match MetaHuman Head_Basecolor & Body_Basecolor to David's real skin in LAB
mh_head = cv2.imread(os.path.join(MAPS_V4, "Head_Basecolor.png"))
mh_body = cv2.imread(os.path.join(MAPS_V4, "Body_Basecolor.png"))

# Sample skin region (cheeks + forehead, high mask weight, exclude lips/eyes)
skin_sample = (mask > 0.85) & ((z_c > 1.635) | ((z_c > 1.54) & (z_c < 1.59) & (np.abs(x_c) > 0.025)))
proj_lab = cv2.cvtColor(proj_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
mh_lab   = cv2.cvtColor(mh_head, cv2.COLOR_BGR2LAB).astype(np.float32)

p_mean = proj_lab[skin_sample].mean(axis=0)
p_std  = proj_lab[skin_sample].std(axis=0)
m_mean = mh_lab[skin_sample].mean(axis=0)
m_std  = mh_lab[skin_sample].std(axis=0)
print("LAB proj mean/std:", p_mean.round(1), p_std.round(1))
print("LAB mh   mean/std:", m_mean.round(1), m_std.round(1))

def match_lab(im_bgr):
    lab = cv2.cvtColor(im_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    # Match mean fully, blend std gently to preserve MetaHuman pore contrast
    for ch in range(3):
        ratio = np.clip(p_std[ch] / max(m_std[ch], 1.0), 0.7, 1.3)
        lab[:, :, ch] = (lab[:, :, ch] - m_mean[ch]) * (0.5 + 0.5 * ratio) + p_mean[ch]
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

mh_head_matched = match_lab(mh_head)
mh_body_matched = match_lab(mh_body)

# Blend projected face onto color-matched MetaHuman head
m3 = mask[:, :, None]
blended = (proj_bgr.astype(np.float32) * m3 + mh_head_matched.astype(np.float32) * (1.0 - m3)).astype(np.uint8)

# Slightly desaturate/reduce specular hotspot on nose bridge if any, keep natural
blended_pbr = np.clip(blended.astype(np.float32) * 0.80, 0, 255).astype(np.uint8)
body_pbr = np.clip(mh_body_matched.astype(np.float32) * 0.80, 0, 255).astype(np.uint8)
cv2.imwrite(os.path.join(OUT_MAPS, "Head_Basecolor.png"), blended_pbr)
cv2.imwrite(os.path.join(OUT_MAPS, "Body_Basecolor.png"), body_pbr)
cv2.imwrite(os.path.join(OUT_MAPS, "Head_Basecolor_preview.jpg"), cv2.resize(blended, (768, 768)))
cv2.imwrite(os.path.join(OUT_MAPS, "mask_preview.jpg"), cv2.resize((mask * 255).astype(np.uint8), (512, 512)))

# 5. Darken ONLY the iris in Eyes_Color.png to David's deep dark brown-black
eyes = cv2.imread(os.path.join(MAPS_V4, "Eyes_Color.png")).astype(np.float32) / 255.0
eh, ew = eyes.shape[:2]
yy, xx = np.mgrid[0:eh, 0:ew]
rr = np.sqrt(((xx - ew * 0.5) / ew) ** 2 + ((yy - eh * 0.5) / eh) ** 2)
iris_mask = np.clip((0.175 - rr) / 0.025, 0.0, 1.0)[:, :, None]
# Deep warm dark espresso brown-black (keep subtle iris texture)
dark_iris = np.power(np.clip(eyes, 1e-4, 1.0), 2.4) * np.array([0.42, 0.45, 0.50], np.float32)
eyes_out = eyes * (1.0 - iris_mask) + dark_iris * iris_mask
cv2.imwrite(os.path.join(OUT_MAPS, "Eyes_Color.png"), np.clip(eyes_out * 255.0, 0, 255).astype(np.uint8))
cv2.imwrite(os.path.join(OUT_MAPS, "Eyes_Color_preview.jpg"), cv2.resize(np.clip(eyes_out * 255.0, 0, 255).astype(np.uint8), (512, 512)))
print("DONE custom maps in", OUT_MAPS)
