"""生成批量镜像验收用的输入分件（OBJ，带 UV、分组、#MRGB 顶点色）。

每件是同一个“不对称块”：4x4 细分的盒子，顶部往 +X 弯，+X 面上有一个鼓包，
所以镜像后形状和原来不重合，能看出是不是真的翻了，而不是只平移。
用法: python make_inputs.py <输出目录>
"""
import math, os, sys

N = 4  # 每条边细分数


def box(sx=0.4, sy=0.5, sz=0.3):
    """返回 (verts, faces[(vi..), (ti..), group])，共享顶点的闭合四边形盒子，UV 按面平铺到 3x2 图集。"""
    verts, index = [], {}

    def vid(p):
        k = tuple(round(c, 6) for c in p)
        if k not in index:
            index[k] = len(verts)
            verts.append(k)
        return index[k]

    faces, uvs = [], []
    # (法向轴, 符号, u 轴, v 轴, 图集格)
    sides = [(0, 1, 2, 1, (0, 0)), (0, -1, 2, 1, (1, 0)), (1, 1, 0, 2, (2, 0)),
             (1, -1, 0, 2, (0, 1)), (2, 1, 0, 1, (1, 1)), (2, -1, 0, 1, (2, 1))]
    half = (sx, sy, sz)
    for g, (ax, sg, ua, va, (cx, cy)) in enumerate(sides):
        def P(i, j):
            p = [0.0, 0.0, 0.0]
            p[ax] = sg * half[ax]
            p[ua] = -half[ua] + 2 * half[ua] * i / N
            p[va] = -half[va] + 2 * half[va] * j / N
            return p
        for i in range(N):
            for j in range(N):
                quad = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                vi = [vid(p) for p in quad]
                # 让法线朝外：按右手定则检查，必要时反转
                a, b, c = (verts[x] for x in vi[:3])
                n = [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
                     (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
                     (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])]
                corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if n[ax] * sg < 0:
                    vi = vi[::-1]
                    corners = corners[::-1]
                ti = []
                for (ci, cj) in corners:
                    uvs.append(((cx + 0.05 + 0.9 * ci / N) / 3.0, (cy + 0.05 + 0.9 * cj / N) / 2.0))
                    ti.append(len(uvs) - 1)
                faces.append((vi, ti, g))
    return verts, faces, uvs


def shape(p):
    """不对称形变：顶部往 +X 弯，+X 面上半部鼓包，-Z 面前倾一点。"""
    x, y, z = p
    x += 0.18 * (y + 0.5) ** 2
    if x > 0.3:
        x += 0.12 * math.exp(-((y - 0.2) ** 2 + z ** 2) / 0.03)
    z += 0.06 * y if z < 0 else 0.0
    return (x, y, z)


def color(p, lo, hi):
    """颜色随位置渐变（不对称），MM=ff 表示没有遮罩。"""
    t = [(p[k] - lo[k]) / (hi[k] - lo[k] or 1) for k in range(3)]
    r, g, b = (int(40 + 200 * t[0]), int(40 + 200 * t[1]), int(40 + 200 * (1 - t[2])))
    return "ff%02x%02x%02x" % (r, g, b)


def write(path, offset, name_hint=""):
    verts, faces, uvs = box()
    vs = [tuple(c + o for c, o in zip(shape(v), offset)) for v in verts]
    lo = [min(v[k] for v in vs) for k in range(3)]
    hi = [max(v[k] for v in vs) for k in range(3)]
    with open(path, "w", newline="\n") as f:
        f.write("# batchmirror test part %s offset %s\n" % (name_hint, offset))
        for v in vs:
            f.write("v %.6f %.6f %.6f\n" % v)
        cols = [color(v, lo, hi) for v in vs]
        for i in range(0, len(cols), 64):
            f.write("#MRGB " + "".join(cols[i:i + 64]) + "\n")
        for t in uvs:
            f.write("vt %.6f %.6f\n" % t)
        last = None
        for vi, ti, g in faces:
            if g != last:
                f.write("g side%d\n" % g)
                last = g
            f.write("f " + " ".join("%d/%d" % (a + 1, b + 1) for a, b in zip(vi, ti)) + "\n")
    return len(vs), len(faces)


PARTS = {  # 名字: 偏移
    "p0": (0.0, 0.0, 0.0),
    "p1": (0.8, 0.3, -0.2),
    "p2": (0.5, -0.4, 0.1),
    "p3": (-0.7, 0.2, 0.3),
    "p4": (1.2, 0.5, -0.4),
    "p5": (-1.3, -0.3, 0.0),
}

# 验收主场景：中线件、偏置件、远件、左侧件、两个同名件（不同目录同名文件）、文件夹件、自己眼睛关的件
MAIN = {
    "Mid": (0.0, 0.0, 0.0),
    "OffR": (0.8, 0.3, -0.2),
    "Far": (1.6, -0.4, 0.1),
    "OffL": (-0.9, 0.2, 0.3),
    "a/Same": (0.35, 0.65, 0.0),
    "b/Same": (-0.4, -0.6, 0.2),
    "FoldA1": (1.1, 0.9, -0.3),
    "FoldA2": (-1.2, 0.8, 0.1),
    "FoldB1": (0.6, -1.0, 0.4),
    "EyeOff": (-0.5, -1.1, -0.4),
}


def big_offset(i):
    return (round(-2.1 + (i % 8) * 0.6, 3), round(-1.0 + (i // 8) * 0.5, 3), round((i % 3) * 0.2 - 0.2, 3))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, off in PARTS.items():
        nv, nf = write(os.path.join(out, name + ".obj"), off, name)
        print(name, off, nv, "verts", nf, "faces")
    for name, off in MAIN.items():
        p = os.path.join(out, name + ".obj")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        write(p, off, name)
    os.makedirs(os.path.join(out, "big"), exist_ok=True)
    for i in range(40):
        write(os.path.join(out, "big", "big%02d.obj" % i), big_offset(i), "big%02d" % i)
    print("main", len(MAIN), "big 40")
