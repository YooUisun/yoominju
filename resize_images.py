# resize_images.py
# 실행 위치: C:\yoominju  →  python resize_images.py
# public/img 안의 큰 사진을 웹용 크기로 줄여요. 원본은 백업 폴더에 보관돼요.
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path("public") / "img"
BACKUP = Path.home() / "yoominju_img_backup"
MAX_SIDE = 1600              # 가장 긴 변 최대 길이 (화면에는 660px 정도로 보여서 충분해요)
QUALITY = 82                 # 화질 (80~85 권장)
SKIP_UNDER = 400 * 1024      # 이 용량보다 작고 크기도 작으면 건너뜀
EXTS = {".webp", ".jpg", ".jpeg", ".png"}


def main():
    if not ROOT.exists():
        print("public\\img 폴더를 찾을 수 없어요. C:\\yoominju 에서 실행해 주세요.")
        return

    files = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in EXTS]
    before_total = after_total = 0

    for p in files:
        backup = BACKUP / p
        if backup.exists():          # 이미 처리한 파일은 건너뜀 (여러 번 실행해도 안전)
            continue

        size_before = p.stat().st_size
        with Image.open(p) as im:
            w, h = im.size
            if max(w, h) <= MAX_SIDE and size_before < SKIP_UNDER:
                continue
            if h > 4 * w or w > 4 * h:
                print(f"[확인 필요] 비율이 너무 길어서 건너뜀: {p} ({w}x{h})")
                continue
            im.load()
            img = im.copy()

        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, backup)

        img.thumbnail((MAX_SIDE, MAX_SIDE))
        ext = p.suffix.lower()
        if ext == ".webp":
            img.save(p, "WEBP", quality=QUALITY, method=6)
        elif ext in (".jpg", ".jpeg"):
            img.convert("RGB").save(p, "JPEG", quality=QUALITY, optimize=True)
        else:
            img.save(p, "PNG", optimize=True)

        size_after = p.stat().st_size
        before_total += size_before
        after_total += size_after
        print(f"{p}: {size_before / 1048576:.2f} MB -> {size_after / 1024:.0f} KB ({img.size[0]}x{img.size[1]})")

    print(f"\n총 {before_total / 1048576:.1f} MB -> {after_total / 1048576:.1f} MB")
    print(f"원본 백업 위치: {BACKUP}")


if __name__ == "__main__":
    main()