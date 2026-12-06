# tests

验收用的输入生成和核对脚本（Python 3，只用标准库）。在 ZBrush 里运行和导出靠测试版插件的自检按钮完成。

| 文件 | 作用 |
|---|---|
| `make_inputs.py <输出文件夹>` | 生成 10 个不对称测试分件和 40 件场景的 OBJ（带 UV、多边形组、顶点色） |
| `objtool.py` | 读 OBJ、比较点位置、判断是否按某轴镜像 |
| `check_accept.py <导出文件夹>` | 核对用例 C1–C7 |
| `check_btn.py <导出文件夹>` | 核对鼠标操作（开关 + 点两次「批量镜像Y」） |
| `check_reload.py <验收导出文件夹> <重开导出文件夹>` | 核对另存 ZTL、重开后的结果 |

## 准备

1. `python generate_plugin.py --test` 生成测试版，在 `build/test/{zh,en}/{2022,2025}/`。
2. `python tests/make_inputs.py C:/BMTest/in`，再把 ZBrush 自带的 `PolySphere.ZTL` 复制到 `C:/BMTest/in`，并建好 `C:/BMTest/out` 和 `C:/BMKeep`（C1 的结果另存成 `C:/BMKeep/bm_c1.ZTL`，供另存重开测试用）。自检按钮的路径写死在 `zscript/bm_test.txt` 里。
3. 关闭 ZBrush。先用 `install.bat` 装一次正式版，再用测试版的 `BatchMirror.txt` 覆盖插件目录里的 `zz_BatchMirror.txt`，并把它的修改时间设成现在（`zz_BatchMirror.zsc` 必须比它旧，ZBrush 才会重新编译）。打开 ZBrush，Z插件 菜单里会多出 BMTest。

## 自动用例

在 Z插件 → BMTest 里按 Accept（或 Ctrl+Shift+9）。日志和每个用例导出的 OBJ 写到 `C:/BMTest/out`，跑完后：

```
python tests/check_accept.py C:/BMTest/out
```

最后一行是 `RESULT … PASS` 即通过。

## 鼠标操作

1. 按 Setup（Ctrl+Shift+8）搭场景，开关是关的。
2. 用鼠标点开「批量镜像只处理可见」，点「批量镜像Y」，关掉结果提示后按 Check（Ctrl+Shift+7）。
3. 再点一次「批量镜像Y」，关掉提示后再按一次 Check。
4. `python tests/check_btn.py C:/BMTest/out`

## 另存重开

自动用例跑完后关掉 ZBrush（`C:/BMKeep` 留着），把 `C:/BMTest/out` 里的结果另存一份，重新打开 ZBrush，按 Reload（Ctrl+Shift+6），然后：

```
python tests/check_reload.py <自动用例的导出文件夹> C:/BMTest/out
```

一次只能开一个版本的 ZBrush：同时开两个版本时，后开的那个可能启动即退出。
