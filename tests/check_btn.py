"""核对鼠标操作测试：Setup（开关为关）→ 鼠标点开「批量镜像只处理可见」→ 点「批量镜像Y」→ Check → 再点一次「批量镜像Y」→ Check。
用法: python check_btn.py <验收目录> [说明]
第一次结果：前 8 件沿 Y 镜像、文件夹眼睛关的 FoldB1 和自己眼睛关的 EyeOff 不动；第二次：与 Setup 时逐点相同。"""
import glob, os, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from objtool import Obj, maxdiff, mirrored

D = sys.argv[1]
checks = sorted(int(re.search(r"log_check(\d+)\.txt", p).group(1)) for p in glob.glob(os.path.join(D, "log_check*.txt")))
L = lambda p, i: Obj(os.path.join(D, "%s_s%d.obj" % (p, i)))
fails = []
setup_log = open(os.path.join(D, "log_setup.txt"), "rb").read().replace(b"\0", b"").decode("utf-8", "replace")
tools0 = int(re.search(r"R0 dump tool=\d+ tools=(\d+)", setup_log).group(1))
runs = [n for n in checks if n > tools0]
print("setup tools=%d, check dumps %s" % (tools0, runs))
if len(runs) < 2:
    fails.append("need two runs")
else:
    first, second = runs[-2], runs[-1]
    for i in range(10):
        a, b, c = L("R0", i), L("R%d" % first, i), L("R%d" % second, i)
        want = mirrored(a.v, 1) if i < 8 else a.v
        d1, d2 = maxdiff(want, b.v), maxdiff(a.v, c.v)
        good = d1 < 1e-4 and d2 < 1e-6
        print("  %s s%d first click %s %.1e, second click back %.1e" % ("OK  " if good else "FAIL", i, "mirrored Y" if i < 8 else "untouched", d1, d2))
        if not good:
            fails.append(i)
print("RESULT button %s: %s" % (sys.argv[2] if len(sys.argv) > 2 else D, "PASS" if not fails else "FAIL %s" % fails))
