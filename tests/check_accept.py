"""逐点核对一次验收的导出（测试版自检按钮写出的文件夹，默认 C:/BMTest/out）。用法: python check_accept.py <目录> [版本说明]

每一项打印 OK / FAIL，最后给出结论。核对口径：
  - 镜像件：每个点都等于原件对应点沿轴取反（误差 < 1e-4），面绕向反转且体积为正（面朝外），
    逐角 UV、顶点色、多边形组分法不变；不在范围内的件与原件逐点相同。
  - 名称、顺序、状态位（眼睛 / 文件夹眼睛 / 文件夹开合）、所属文件夹、贴图与原 Tool 相同。
  - 原 Tool 在每次运行后都与运行前逐点相同（含遮罩值、局部隐藏）。
"""
import os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from objtool import Obj, maxdiff, mirrored

fails = []


def ok(name, cond, note=""):
    print("  %s %s %s" % ("OK  " if cond else "FAIL", name, note))
    if not cond:
        fails.append(name)
    return cond


def load(prefix, i):
    p = os.path.join(CUR[0], "%s_s%d.obj" % (prefix, i))
    return Obj(p) if os.path.exists(p) else None


def corner_uv(o):
    return [{v: o.vt[t] for v, t in zip(fv, ft) if t >= 0 and t < len(o.vt)} for fv, ft in zip(o.f, o.ft)]


def uv_diff(a, b):
    ca, cb = corner_uv(a), corner_uv(b)
    worst = 0.0
    for x, y in zip(ca, cb):
        for v in x:
            if v not in y:
                return 9.0
            worst = max(worst, abs(x[v][0] - y[v][0]) + abs(x[v][1] - y[v][1]))
    return worst


def partition(o):
    seen, out = {}, []
    for g in o.fg:
        seen.setdefault(g, len(seen))
        out.append(seen[g])
    return out


def same_part(a, b):
    """b 与 a 逐点相同（包括遮罩值）。"""
    return a and b and len(a.v) == len(b.v) and maxdiff(a.v, b.v) < 1e-6 and a.f == b.f and a.mrgb == b.mrgb


def mirror_part(a, b, axis, mask_cleared=False):
    """b 是 a 沿 axis 关于原点的镜像，返回 (是否通过, 说明)。"""
    if not a or not b:
        return False, "missing export"
    if len(a.v) != len(b.v) or len(a.f) != len(b.f):
        return False, "counts %d/%d -> %d/%d" % (len(a.v), len(a.f), len(b.v), len(b.f))
    d = maxdiff(mirrored(a.v, axis), b.v)
    rev = all(fb == fa[::-1] or fb == [fa[0]] + fa[1:][::-1] for fa, fb in zip(a.f, b.f))
    vol = b.volume()
    uvd = uv_diff(a, b)
    if mask_cleared:
        col = [x[2:] for x in a.mrgb] == [x[2:] for x in b.mrgb] and all(x[:2].lower() == "ff" for x in b.mrgb)
    else:
        col = a.mrgb == b.mrgb
    grp = partition(a) == partition(b)
    good = d < 1e-4 and rev and vol > 0 and uvd < 1e-5 and col and grp
    return good, "pos %.1e rev %s vol %.3f uv %.1e color %s groups %s" % (d, rev, vol, uvd, col, grp)


def log_table(log, prefix):
    """日志里 <prefix> sN name=.. st=.. fi=.. / fn=.. sd=.. tex=.. -> {N: (name, st, fi, fn, sd, tex)}"""
    rows, cur = {}, None
    for line in log.splitlines():
        m = re.match(r"%s s(\d+) name=(.*) st=(\d+) fi=(-?\d+)$" % re.escape(prefix), line)
        if m:
            cur = int(m.group(1))
            rows[cur] = [m.group(2), m.group(3), m.group(4)]
            continue
        m = re.match(r"\s+fn=(.*) sd=(\S+) tex=(.*)$", line)
        if m and cur is not None and len(rows[cur]) == 3:
            rows[cur] += [m.group(1), m.group(2), m.group(3)]
    return rows


def run_line(log, tag):
    m = re.search(r"^%s run err=(-?\d+) done=(\d+) skip=(\d+) targets=(\d+)" % re.escape(tag), log, re.M)
    t = re.search(r"^%s run .*?\n.*?\n\s+tools (\d+)->(\d+) act (-?\d+)->(-?\d+)" % re.escape(tag), log, re.M)
    return (tuple(int(x) for x in m.groups()) if m else None), (tuple(int(x) for x in t.groups()) if t else None)


CUR = ['']


def main(D):
    CUR[0] = D
    fails.clear()
    log = open(os.path.join(D, "log.txt"), "rb").read().replace(b"\0", b"").decode("utf-8", "replace")
    print("== %s  %s" % (D, log.splitlines()[0] if log else "NO LOG"))
    ok("log complete (DONE)", "DONE" in log)
    ok("panel and help button exist", "panel=1 help=1" in log)
    ok("ZFileUtils64.dll found", re.search(r"^dll .* exists=1", log, re.M) is not None, re.search(r"^dll (.*)$", log, re.M).group(1) if re.search(r"^dll (.*)$", log, re.M) else "")
    N = 10
    M0 = log_table(log, "M0")
    ok("scene built: 10 SubTools with folders", len(M0) == 10 and M0[6][3] == "FoldA" and M0[8][3] == "FoldB", str({k: v[:3] for k, v in M0.items()}))

    AX = {"X": 0, "Y": 1, "Z": 2}
    for tag, axis, targets, note in (("C1", "X", range(10), "all, X"), ("C2", "Y", range(8), "visible only, Y"), ("C3", "Z", range(10), "all, Z")):
        print("-- %s (%s)" % (tag, note))
        r, t = run_line(log, tag)
        ok("%s run reported success with %d done" % (tag, len(targets)), r is not None and r[0] == 0 and r[1] == len(targets), str(r))
        ok("%s reported %d skipped" % (tag, N - len(targets)), r is not None and r[2] == N - len(targets), str(r))
        ok("%s made exactly one new Tool and shows it" % tag, t is not None and t[1] == t[0] + 1 and t[3] != t[2], str(t))
        rows = log_table(log, tag + "r")
        ok("%s names / order / status / folders / textures kept" % tag, rows == M0, "" if rows == M0 else str([(k, M0.get(k), rows.get(k)) for k in M0 if M0.get(k) != rows.get(k)]))
        for i in range(N):
            a, b = load("M0", i), load(tag + "r", i)
            if i in targets:
                good, why = mirror_part(a, b, AX[axis])
                ok("%s s%d %s mirrored across %s=0" % (tag, i, M0[i][0], axis), good, why)
            else:
                ok("%s s%d %s out of range, unchanged" % (tag, i, M0[i][0]), same_part(a, b))

    print("-- C1o original after C1")
    ok("original Tool unchanged after C1", all(same_part(load("M0", i), load("C1o", i)) for i in range(N)))
    print("-- C4 mirror the C1 result back")
    r, t = run_line(log, "C4")
    ok("C4 run success", r is not None and r[0] == 0 and r[1] == 10, str(r))
    ok("C4 result equals the original exactly", all(same_part(load("M0", i), load("C4r", i)) for i in range(N)))
    ok("C4 names / status kept", log_table(log, "C4r") == M0)
    ok("C1 result saved as ZTL", "saved C1 result: 1" in log)

    print("-- C5 part with subdivision levels")
    r, t = run_line(log, "C5")
    ok("C5 refused (err 1), nothing done", r is not None and r[0] == 1 and r[1] == 0, str(r))
    ok("C5 no new Tool, original stays active", t is not None and t[1] == t[0] and t[3] == t[2], str(t))
    ok("C5 message names the part", re.search(r"(第 6 件「Same」|SubTool 6 \(Same\)|6 番目「Same」)", log) is not None)

    print("-- C6 mask on OffR, hidden polygons on OffL")
    r, t = run_line(log, "C6a")
    ok("C6a cancel: err 2, 2 flagged, nothing done", r is not None and r[0] == 2 and r[1] == 0 and "flagged=2" in log, str(r))
    ok("C6a no new Tool", t is not None and t[1] == t[0], str(t))
    ok("C6a original unchanged incl. mask values and hidden polygons", all(same_part(load("C6o0", i), load("C6o1", i)) for i in range(N)))
    o1, o3 = load("C6o0", 1), load("C6o0", 3)
    ok("C6 test setup: OffR has a mask, OffL is partly hidden", o1 is not None and any(x[:2].lower() != "ff" for x in o1.mrgb) and o3 is not None and len(o3.v) < len(load("M0", 3).v))
    r, t = run_line(log, "C6b")
    ok("C6b OK: success, 10 done", r is not None and r[0] == 0 and r[1] == 10, str(r))
    for i in range(N):
        # 基准是 C6 运行前的原 Tool（C5 的“细分再删高级”会把第 6 件底层平滑一点）；
        # 被隐藏的 OffL 在 C6o0 里只导出了可见部分，遮罩不改几何，所以这两件用最初的 M0
        base = load("M0", i) if i in (1, 3) else load("C6o0", i)
        good, why = mirror_part(base, load("C6r", i), 0, mask_cleared=(i == 1))
        ok("C6b s%d %s mirrored whole%s" % (i, M0[i][0], " (mask cleared)" if i == 1 else (" (shown again)" if i == 3 else "")), good, why)
    ok("C6b original still has its mask and hidden polygons", all(same_part(load("C6o0", i), load("C6o2", i)) for i in range(N)))

    print("-- C7 40 parts")
    r, t = run_line(log, "C7a")
    ok("C7a refused because of big25 (subdivision levels)", r is not None and r[0] == 1 and r[3] == 40 and re.search(r"(第 26 件「big25」|SubTool 26 \(big25\)|26 番目「big25」)", log) is not None, str(r))
    ok("C7a no new Tool", t is not None and t[1] == t[0], str(t))
    r, t = run_line(log, "C7b")
    ok("C7b all 40 done", r is not None and r[0] == 0 and r[1] == 40, str(r))
    bad = [i for i in range(40) if not mirror_part(load("C7o", i), load("C7r", i), 0)[0]]
    ok("C7b every one of 40 parts mirrored across X=0", not bad, str(bad))
    ok("C7b names / order kept", [v[0] for k, v in sorted(log_table(log, "C7o").items())] == [v[0] for k, v in sorted(log_table(log, "C7r").items())])

    for extra in ("log_setup.txt", "log_reload.txt"):
        if os.path.exists(os.path.join(D, extra)):
            print("   (%s present)" % extra)
    print("RESULT %s: %s" % (sys.argv[2] if len(sys.argv) > 2 else D, "PASS" if not fails else "FAIL (%d): %s" % (len(fails), "; ".join(fails[:8]))))

    return not fails


if __name__ == '__main__':
    main(sys.argv[1])
