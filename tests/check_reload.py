"""核对“另存 ZTL → 关闭 ZBrush → 重开载入”：用法 python check_reload.py <验收目录> <重开目录> [说明]
载入后的每一件应与另存前的 C1 结果逐点相同（含 UV、顶点色、分组），名称/状态/文件夹/贴图相同；
第 1 件会被 ZBrush 按文件名改名（ZBrush 自身行为，单独标出）。"""
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from objtool import Obj, maxdiff
from check_accept import log_table, partition, uv_diff

A, R = sys.argv[1], sys.argv[2]
la = open(os.path.join(A, "log.txt"), "rb").read().replace(b"\0", b"").decode("utf-8", "replace")
lr = open(os.path.join(R, "log_reload.txt"), "rb").read().replace(b"\0", b"").decode("utf-8", "replace")
before, after = log_table(la, "C1r"), log_table(lr, "L")
fails = []
for i in range(10):
    a, b = Obj(os.path.join(A, "C1r_s%d.obj" % i)), Obj(os.path.join(R, "L_s%d.obj" % i))
    geo = len(a.v) == len(b.v) and maxdiff(a.v, b.v) < 1e-6 and a.f == b.f and a.mrgb == b.mrgb and partition(a) == partition(b) and uv_diff(a, b) < 1e-6
    meta_b = list(after.get(i, []))
    meta_a = list(before.get(i, []))
    renamed = i == 0 and meta_b[:1] == ["bm_c1"]
    if renamed:
        meta_b[0] = meta_a[0]
    good = geo and meta_a == meta_b
    print("  %s s%d %s geometry/uv/color/groups %s, name/status/folder/texture %s%s" % (
        "OK  " if good else "FAIL", i, meta_a[0] if meta_a else "?", geo, meta_a == meta_b, " (ZBrush renamed it to the file name on load)" if renamed else ""))
    if not good:
        fails.append(i)
print("RESULT reload %s: %s" % (sys.argv[3] if len(sys.argv) > 3 else R, "PASS" if not fails else "FAIL %s" % fails))
