# DashCut の立体の絵を Blender で描き出す。共通の部品は同じフォルダの blendkit.py(絵柄を他のゲームとそろえる写し)。
# 使い方: blender --background --factory-startup --python tools/art/render.py -- <出力フォルダ> [game|promo|all]
# 出る物(PNG・背景は透明)。このあと python tools/art/pack.py <出力フォルダ> が assets/art/ と docs/ に置く。
#   still / chaser / shooter.png  敵 3 種(丸い玉・三角の錐・四角の箱)。半径 1 単位、絵の幅 2.6 単位(半径の 2.6 倍で描く)
#                                  三角は上(画面の上)を向いて描く。コードが自分の方へ回す
#   bullet.png                     弾(ひし形の宝石)。同じく半径 1 単位・幅 2.6 単位
#   player.png                     自分(白い玉)。向きの印はコードが重ねる
#   floor.png                      場の奥の石畳(800×1040。場 720×960 より一回り大きく、自分の動きに合わせて少しずらす)
#   promo-hero.png / promo-icon.png  README の見出しとアイコンの題材(hero.py が背景と字を敷く)
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import bpy  # noqa: E402
import blendkit as K  # noqa: E402

OUT = K.ARGS[0] if K.ARGS else "."
WHAT = K.ARGS[1] if len(K.ARGS) > 1 else "all"
os.makedirs(OUT, exist_ok=True)

# ui/kit.gd の場の意味の色(§9)と墨と朱(§11)
C_PLAYER = "#ffffff"
C_STILL = "#ff9f33"  # 画面の #ffb84d。照りで白へ寄るので、描いた後の平均がその色に近くなるよう濃いめに
C_CHASER = "#ff6b6b"
C_SHOOTER = "#4ea4ff"  # 画面の #6bb8ff(同じく濃いめ)
C_BULLET = "#ffe066"
C_SHU = "#d8432c"
SPAN = 2.6  # 絵の幅(半径の何倍か)


def still(mat_hex=C_STILL, loc=(0, 0, 0), s=1.0):
    m = K.material("still", mat_hex, rough=0.32, coat=0.6)
    K.bump(m, scale=5.0, strength=0.04)
    return K.ball("still", s, loc, (1, 0.85, 1), m)


def chaser(loc=(0, 0, 0), s=1.0, rot=(90, 0, 0)):
    """三角の錐(底の三角が半径 s の円に内接、先が手前)。頂点の 1 つが上(+Z)。rot は倒す向き(度)。"""
    m = K.material("chaser", C_CHASER, rough=0.3, coat=0.5)
    o = K.cone("chaser", s, 0.9 * s, (0, 0, 0), (0, 0, 0), m, verts=3)
    # 底の頂点の 1 つを +Y に(倒した後に上へ来る)
    v0 = min(o.data.vertices, key=lambda v: v.co.z).co
    o.rotation_euler = (0, 0, math.pi / 2 - math.atan2(v0.y, v0.x))
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    K.soften(o, 0.07 * s, 3, 30)
    o.rotation_euler = [math.radians(a) for a in rot]
    o.location = loc
    return o


def shooter(loc=(0, 0, 0), s=1.0):
    m = K.material("shooter", C_SHOOTER, rough=0.35, coat=0.45)
    dark = K.material("muzzle", "#1e3f66", rough=0.4, coat=0.3)
    o = K.rbox("shooter", 2.0 * s, 2.0 * s, 0.9 * s, 0.22 * s, loc, m, seg=5)
    K.cyl("ring", 0.46 * s, 0.2 * s, (loc[0], loc[1] - 0.45 * s, loc[2]), (90, 0, 0), m, bevel=0.05 * s)
    K.cyl("muzzle", 0.3 * s, 0.24 * s, (loc[0], loc[1] - 0.47 * s, loc[2]), (90, 0, 0), dark)
    return o


def bullet(loc=(0, 0, 0), s=1.0):
    m = K.material("bullet", C_BULLET, rough=0.15, coat=0.8, emit=0.35)
    for side, a in ((-1, 90), (1, -90)):  # 手前と奥の 2 つの四角錐(ひし形の宝石)
        K.cone(f"gem{side}", s, 0.55 * s, (loc[0], loc[1] + side * 0.275 * s, loc[2]), (a, 0, 0), m, verts=4)
    return m


def player(loc=(0, 0, 0), s=1.0):
    m = K.material("player", "#f6f4ef", rough=0.28, coat=0.7, sss=0.15)
    return K.ball("player", s, loc, (1, 0.85, 1), m)


def piece(name, build):
    sc = K.reset(96)
    K.world(sc, "#5a554c", "#0c0a08", 0.6)
    K.studio(1.0, 1.25, "#fff0dc")  # 縁の光は暖かい白(青い縁の光だと橙が黄に寄った)
    build()
    K.ortho_cam(sc, SPAN, (256, 256), (0, 0))
    K.render(sc, f"{OUT}/{name}.png")


# ---- 場の奥の石畳(1 単位 = 100 px。8 × 10.4 単位) ----
def floor():
    sc = K.reset(64)
    K.world(sc, "#6a6256", "#0c0a08", 0.45)
    K.sun_light(2.6, (35, 0, -30), "#fff4e0")
    rnd = random.Random(19)
    K.rbox("back", 8.4, 10.8, 0.2, 0.0, (4.0, 0.3, -5.2), K.material("joint", "#15120f", rough=0.95))
    looks = []
    for i, c in enumerate(("#5b544a", "#544d44", "#625a4f", "#4d473f")):
        m = K.material(f"slate{i}", c, rough=0.78, coat=0.05)
        K.bump(m, scale=2.2, strength=0.35, detail=6.0)
        looks.append(m)
    # 敷石: 1.3 単位の四角を、段ごとに半分ずらして敷く
    tile = 1.3
    rows = int(10.4 / tile) + 2
    for row in range(rows):
        z = -tile / 2 - row * tile + 0.3
        x = -tile / 2 if row % 2 else 0.0
        while x < 8.0 + tile:
            o = K.rbox(f"t{row}_{x:.2f}", tile - 0.07, tile - 0.07, 0.4, 0.08, (x + tile / 2, rnd.uniform(-0.03, 0.03), z),
                       rnd.choice(looks), seg=3)
            o.rotation_euler = (math.radians(rnd.uniform(-0.8, 0.8)), math.radians(rnd.uniform(-1.0, 1.0)), 0)
            x += tile
    K.ortho_cam(sc, 8.0, (800, 1040), (4.0, -5.2))
    K.render(sc, f"{OUT}/floor.png")


# ---- README とアイコンの題材(blendkit の hero_scene。床 z = 0 の上、原点のまわり) ----
def halves(name, r, loc, normal, gap, mat, cut_mat):
    """玉を normal の面で 2 つに割り、gap だけ離す(斬った後の形)。"""
    out = []
    for sign in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0), segments=64, ring_count=32)
        o = bpy.context.active_object
        o.name = f"{name}{sign}"
        bm = bmesh.new()
        bm.from_mesh(o.data)
        n = [c * sign for c in normal]
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=n, clear_inner=True)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        made = bmesh.ops.edgeloop_fill(bm, edges=cut)
        for f in made["faces"]:
            f.material_index = 1
        bm.to_mesh(o.data)
        bm.free()
        o.data.materials.append(mat)
        o.data.materials.append(cut_mat)
        bpy.ops.object.shade_smooth()
        o.location = tuple(loc[i] + n[i] * gap for i in range(3))
        out.append(o)
    return out


def slash(a, b, w=0.05):
    glow = K.material("slash", "#fffaf0", emit=6.0)
    mid = [(a[i] + b[i]) / 2 for i in range(3)]
    K.tube("slash", [a, mid, b], [w * 0.2, w, w * 0.2], glow, res=4)


def cut_mats():
    return K.material("still", C_STILL, rough=0.32, coat=0.6, sss=0.1), K.material("inner", "#ffe3b8", rough=0.6, sss=0.3)


def promo_scene(kind):
    sc = K.hero_scene(kind, accent=C_SHU)
    for li in bpy.data.lights:  # hero_scene の光は明るい色の題材だと白く飛ぶので抑える
        li.energy *= 0.5
    return sc


def promo():
    # 見出し: 斜めに上がる一本の線の上で、割れた玉・三角の錐・四角の箱が斬られ、白い玉(自分)が線の先へ抜けた所
    sc = promo_scene("hero")
    still_m, inner = cut_mats()
    a, b = (-1.3, -0.3, 0.12), (1.9, -0.3, 1.36)  # 一太刀(左下 → 右上)
    u = (b[0] - a[0], b[2] - a[2])
    ln = math.hypot(*u)
    nrm = (-u[1] / ln, 0.0, u[0] / ln)  # 線に沿って割る
    halves("st", 0.42, (-0.55, 0.0, 0.46), nrm, 0.1, still_m, inner)
    chaser((0.45, 0.15, 0.5), 0.5, (70, 0, -15))
    shooter((1.35, 0.35, 0.48), 0.42)
    player((1.9, -0.3, 1.36), 0.28)
    for x, z in ((0.0, 1.35), (0.95, 1.6)):
        bullet((x, 0.5, z), 0.13)
    slash(a, b, 0.045)
    K.render(sc, f"{OUT}/promo-hero.png")
    # アイコン: 真っ二つに割れた玉と、抜けた一太刀(左下 → 右上)
    sc = promo_scene("icon")
    still_m, inner = cut_mats()
    halves("ic", 0.95, (0.0, 0.0, 1.05), (-0.6, 0.0, 0.8), 0.2, still_m, inner)
    slash((-1.55, -0.7, 0.0), (1.6, -0.7, 2.4), 0.07)
    K.render(sc, f"{OUT}/promo-icon.png")


if WHAT in ("game", "all"):
    piece("still", still)
    piece("chaser", chaser)
    piece("shooter", shooter)
    piece("bullet", bullet)
    piece("player", player)
    floor()
if WHAT in ("promo", "all"):
    promo()
