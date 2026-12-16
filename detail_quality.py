# detail_quality.py
# 실행 위치: C:\yoominju  →  python detail_quality.py
# public/img/PWWIBDetail 사진의 가로·세로 크기는 그대로 두고 화질만 낮춰요.
import shutil
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None   # 큰 사진 경고 끄기
ROOT = Path("public") / "img" / "PWWIBDetail"
BACKUP = Path.home() / "yoominju_img_backup"
QUALITY = 85                    # 화질 (85 권장, 80 이하는 화질 차이가 커질 수 있어요)
WEBP_LIMIT = 16383              # WebP는 한 변이 16383px까지만 가능해요

for p in sorted(ROOT.glob("*")):
    if not p.is_file() or p.suffix.lower() not in (".webp", ".jpg", ".jpeg", ".png"):
        continue

    backup = BACKUP / p
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        shutil.copy2(p, backup)     # 처음에만 원본을 백업해요

    with Image.open(backup) as im:  # 항상 원본(백업)에서 읽어서 여러 번 실행해도 안전해요
        im.load()
        img = im.convert("RGB")
    before = backup.stat().st_size

    if max(img.size) <= WEBP_LIMIT:
        img.save(p, "WEBP", quality=QUALITY, method=4)
        kind = "WebP"
    else:
        img.save(p, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        kind = "JPEG, 세로가 길어서"

    print(f"{p.name}: {before / 1048576:.1f} MB -> {p.stat().st_size / 1048576:.1f} MB ({img.size[0]}x{img.size[1]}, {kind})")

print("끝났어요.")