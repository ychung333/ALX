from pathlib import Path
from PIL import Image
import struct
import math

ROOT = Path(__file__).resolve().parent
source = ROOT / "mp3" / "日常.mp3"
output = ROOT / "music_test.png"

# 音源データを読み込む
data = source.read_bytes()

# 先頭4バイトに元の音源サイズを格納
header = struct.pack(">I", len(data))
payload = header + data

# 画像サイズを計算
width = 1024
height = math.ceil(len(payload) / (width * 3))

# 不足分をゼロで埋める
capacity = width * height * 3
payload += bytes(capacity - len(payload))

# RGBピクセルとしてPNGを生成
image = Image.frombytes("RGB", (width, height), payload)
image.save(output, format="PNG")

# PNGから音源を復元して検証
with Image.open(output) as image:
    raw = image.convert("RGB").tobytes()

    audio_size = struct.unpack(">I", raw[:4])[0]
    restored = raw[4:4 + audio_size]

assert restored == data, "復元データが一致しません"

print("変換・復元テスト成功")
print(f"出力先: {output}")
print(f"画像サイズ: {width} x {height}")
print(f"元のサイズ: {len(data):,} bytes")
print(f"PNGサイズ: {output.stat().st_size:,} bytes")