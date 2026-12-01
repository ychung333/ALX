from pathlib import Path
from PIL import Image
import struct
import math

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "mp3"
OUTPUT_DIR = ROOT / "music_png"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# MKVファイルのみを変換対象にする
files = sorted(
    f for f in SOURCE_DIR.iterdir()
    if f.is_file() and f.suffix.lower() == ".mkv"
)

success = 0
failed = 0
skipped = 0

for source in files:
    output = OUTPUT_DIR / f"{source.stem}.png"

    # 変換済みのファイルはスキップ
    if output.exists():
        skipped += 1
        print(f"[スキップ] {source.name}")
        continue

    try:
        # 音源データを読み込む
        data = source.read_bytes()

        # 先頭4バイトに音源サイズを格納
        header = struct.pack(">I", len(data))
        payload = header + data

        # 画像サイズを計算
        width = 1024
        height = math.ceil(len(payload) / (width * 3))

        # 不足分をゼロで埋める
        capacity = width * height * 3
        payload += bytes(capacity - len(payload))

        # PNGを生成
        image = Image.frombytes(
            "RGB", (width, height), payload
        )
        image.save(output, format="PNG")

        # 復元データを検証
        with Image.open(output) as image:
            raw = image.convert("RGB").tobytes()

        audio_size = struct.unpack(">I", raw[:4])[0]
        restored = raw[4:4 + audio_size]

        assert restored == data, "復元データ不一致"

        success += 1
        print(f"[成功] {source.name} → {output.name}")
        print(f"       {output.stat().st_size:,} bytes")

    except Exception as error:
        failed += 1
        if output.exists():
            output.unlink()
        print(f"[失敗] {source.name}: {error}")

print()
print("=" * 40)
print(f"対象曲数: {len(files)}")
print(f"変換成功: {success}")
print(f"変換失敗: {failed}")
print(f"スキップ: {skipped}")
print(f"出力先: {OUTPUT_DIR}")
print("=" * 40)