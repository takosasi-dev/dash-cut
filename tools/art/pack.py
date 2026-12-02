# tools/art/render.py が描き出した PNG を、ゲームで使う大きさにして assets/art/ に置く(README の見出しは docs/hero.png)。
# 使い方: python tools/art/pack.py <render.py の出力フォルダ> [hero.py のパス]
#   still・chaser・shooter・bullet・player → 画面での幅(半径の 2.6 倍)の 2 倍(96・84・104・40・76 px)
#   floor.png → deep.png、800×1040 のまま(場とタイトルの地の奥の石畳。.import で圧縮する)
#   hero.py(共通の見出しの合成。blendkit に入っている)を渡すと、docs/hero.png と assets/art/icon.png も作る
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1])
OUT = ROOT / "assets" / "art"
OUT.mkdir(parents=True, exist_ok=True)


def load(name):
    return Image.open(SRC / f"{name}.png").convert("RGBA")


def save(im, name):
    im.save(OUT / f"{name}.png", optimize=True)
    print(name, im.size, (OUT / f"{name}.png").stat().st_size)


def main():
    # 画面での幅(半径 × 2.6)の 2 倍(mipmap が無いので、大きすぎる絵を縮めて描くとちらつく)
    for n, px in (("still", 96), ("chaser", 84), ("shooter", 104), ("bullet", 40), ("player", 76)):
        save(load(n).resize((px, px), Image.LANCZOS), n)
    fl = load("floor").convert("RGB")
    save(fl, "deep")
    print("deep の平均の明るさ", round(sum(fl.convert("L").getdata()) / (fl.width * fl.height), 1))
    if len(sys.argv) > 2:
        hero = sys.argv[2]
        common = ["--accent", "#D8432C", "--bg", "#2a251f,#12100E"]
        subprocess.run([sys.executable, hero, "hero", str(SRC / "promo-hero.png"), str(ROOT / "docs" / "hero.png"), "--title", "DashCut",
                        "--tag", "突進の線で、まとめて斬る", "--sub", "ブラウザで遊べる 60 秒のスコアアタック", *common], check=True)
        subprocess.run([sys.executable, hero, "icon", str(SRC / "promo-icon.png"), str(OUT / "icon.png"), "--size", "256", *common], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
