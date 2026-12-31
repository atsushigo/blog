#!/usr/bin/env python3
"""為 static/img/cars/models/*.jpg 產生列表用縮圖與模糊預覽（LQIP）。

輸出：
  static/img/cars/thumbs/<slug>.webp   480x288（5:3 置中裁切），給車款卡片用
  data/cars/imgmeta.yaml               <slug>: 極小的模糊預覽圖（base64 data URI）

新增或更換車款照片後，重跑一次：  python3 tools/make_thumbs.py
沒有縮圖的車款，版面會自動退回載入原圖，不會壞掉。
"""
import base64, io, sys
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent.parent
src, out = root / "static/img/cars/models", root / "static/img/cars/thumbs"
out.mkdir(parents=True, exist_ok=True)
W, H = 480, 288
meta = {}
for f in sorted(src.glob("*.jpg")):
    im = Image.open(f).convert("RGB")
    w, h = im.size
    # 5:3 置中裁切（和網頁上 object-fit: cover 的結果一致）
    if w * H >= h * W: th, tw = h, round(h * W / H)
    else: tw, th = w, round(w * H / W)
    box = ((w - tw) // 2, (h - th) // 2, (w - tw) // 2 + tw, (h - th) // 2 + th)
    c = im.crop(box)
    c.resize((W, H), Image.LANCZOS).save(out / f"{f.stem}.webp", "WEBP", quality=68, method=6)
    buf = io.BytesIO()
    c.resize((24, 14), Image.LANCZOS).save(buf, "WEBP", quality=45, method=6)
    meta[f.stem] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
with open(root / "data/cars/imgmeta.yaml", "w", encoding="utf-8") as fh:
    fh.write("# 由 tools/make_thumbs.py 產生，請勿手改。車款照片的模糊預覽圖。\n")
    for k, v in meta.items():
        fh.write(f"{k}: '{v}'\n")
print(len(meta), "thumbs")
