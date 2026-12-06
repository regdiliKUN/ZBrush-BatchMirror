"""读 ZBrush 导出的 OBJ（v / vt / f v/vt / g / #MRGB），做镜像核对用的小工具。"""
import math


class Obj:
    def __init__(self, path):
        self.path = path
        self.v, self.vt, self.f, self.ft, self.fg, self.mrgb = [], [], [], [], [], []
        g = None
        for line in open(path, errors="replace"):
            if line.startswith("v "):
                self.v.append(tuple(float(x) for x in line.split()[1:4]))
            elif line.startswith("vt "):
                self.vt.append(tuple(float(x) for x in line.split()[1:3]))
            elif line.startswith("#MRGB "):
                d = line[6:].strip()
                self.mrgb += [d[i:i + 8] for i in range(0, len(d), 8)]
            elif line.startswith("g "):
                g = line[2:].strip()
            elif line.startswith("f "):
                vi, ti = [], []
                for tok in line.split()[1:]:
                    p = tok.split("/")
                    vi.append(int(p[0]) - 1)
                    ti.append(int(p[1]) - 1 if len(p) > 1 and p[1] else -1)
                self.f.append(vi)
                self.ft.append(ti)
                self.fg.append(g)

    def bbox(self):
        return [min(p[k] for p in self.v) for k in range(3)], [max(p[k] for p in self.v) for k in range(3)]

    def volume(self):
        vol = 0.0
        for fc in self.f:
            a = self.v[fc[0]]
            for i in range(1, len(fc) - 1):
                b, c = self.v[fc[i]], self.v[fc[i + 1]]
                vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
        return vol

    def area(self):
        s = 0.0
        for fc in self.f:
            a = self.v[fc[0]]
            for i in range(1, len(fc) - 1):
                b, c = self.v[fc[i]], self.v[fc[i + 1]]
                u = [b[k] - a[k] for k in range(3)]
                w = [c[k] - a[k] for k in range(3)]
                n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                s += math.sqrt(sum(x * x for x in n)) / 2
        return s


def maxdiff(a, b):
    return max((abs(x - y) for p, q in zip(a, b) for x, y in zip(p, q)), default=0.0)


def mirrored(pts, axis):
    return [tuple(-c if k == axis else c for k, c in enumerate(p)) for p in pts]


def compare(a, b, axis=None):
    """b 应该是 a 沿 axis(0/1/2) 关于原点镜像（axis=None 表示应该完全相同）。返回 (结论, 细节)。"""
    d = {}
    d["nv"] = (len(a.v), len(b.v))
    d["nf"] = (len(a.f), len(b.f))
    if len(a.v) != len(b.v) or len(a.f) != len(b.f):
        return False, d
    want = a.v if axis is None else mirrored(a.v, axis)
    d["pos"] = maxdiff(want, b.v)                       # 同序号逐点
    d["faces_same"] = a.f == b.f
    d["faces_reversed"] = all(fb == fa[::-1] or fb == [fa[0]] + fa[1:][::-1] for fa, fb in zip(a.f, b.f))
    d["uv"] = maxdiff(a.vt, b.vt) if len(a.vt) == len(b.vt) else ("count", len(a.vt), len(b.vt))
    d["groups_same"] = a.fg == b.fg
    d["mrgb_same"] = a.mrgb == b.mrgb
    d["vol"] = (round(a.volume(), 5), round(b.volume(), 5))
    ok = d["pos"] < 1e-4 and isinstance(d["uv"], float) and d["uv"] < 1e-5 and d["groups_same"] and d["mrgb_same"]
    if axis is not None:
        ok = ok and d["vol"][1] > 0          # 面朝外（体积为正）
    return ok, d
