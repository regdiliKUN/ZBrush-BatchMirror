**简体中文** | [English](README.en.md) | [日本語](README.ja.md)

# 批量镜像 BatchMirror · ZBrush 插件

把当前 Tool 的一整套分件，沿世界原点的 X=0 / Y=0 / Z=0 平面一起翻到另一侧，得到一个镜像的 Tool 副本。所有分件共用同一个镜面，彼此的装配位置不变；原 Tool 不变。
适合手办、模型分件做好一侧后，要整套出另一侧的版本。ZBrush 自带的「镜像」一次只能翻一个子工具，这个插件一次翻整套。

- 实测通过：**ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**，中文版和英文版都测过
- v1.0.1 新增日文版（日本語）：只换界面文字，功能代码与中英文版相同
- 按钮直接放在 ZBrush 自带的 **子工具大师（SubTool Master）** 面板最下面；没有子工具大师时单独一栏
- 名称、顺序、文件夹、可见状态、多边形组、UV、贴图、顶点色都保留；面的朝向正确（不会翻成反面）
- 不需要 Python，不用手动载入插件

<img src="docs/panel.png" width="300" alt="子工具大师面板最下面的批量镜像按钮">

<!-- GIF 占位 / GIF placeholder：录好后放到 docs/demo.gif，删掉下一行首尾的注释符号即可显示 -->
<!-- <p align="center"><img src="docs/demo.gif" width="720" alt="demo"></p> -->

> 觉得好用的话，点个 ⭐ Star 支持一下 · If you find it useful, please give it a ⭐ Star!

## 安装

1. 在 [Releases](../../releases) 里下载 zip，完整解压。
2. 关闭 ZBrush，双击 `install.bat`，按 **1 = 中文**、**2 = English** 或 **3 = 日本語**。
   没找到 ZBrush 时，把 ZBrush 的安装文件夹拖到 `install.bat` 上。提示写不进去时，右键选「以管理员身份运行」。
3. 打开 ZBrush，在 **Z插件 → 子工具大师** 面板最下面使用。第一次启动会自动编译。

2026.1 的插件装在用户插件目录 `%APPDATA%\Maxon\<安装文件夹名>_<编号>\ZStartup\ZPlugs64`（这个版本启动过一次才有；没有时装到安装目录的 `ZData\ZPlugs64`，同样能用）。

卸载：关闭 ZBrush，双击 `uninstall.bat`。

## 用法

1. 把要镜像的 Tool 画到画布上，进入编辑模式（T）。
2. 打开 **Z插件 → 子工具大师**，在面板最下面选范围：
   **批量镜像只处理可见** 关着（默认）= 处理全部子工具，包括隐藏的；打开 = 只处理自己的眼睛开着、所在文件夹也显示的分件。
3. 点 **批量镜像X**、**批量镜像Y** 或 **批量镜像Z**（最常用 X）。
4. 插件先完整复制当前 Tool，只改副本。完成后画布上是新的 Tool，需要保留请自己另存。结束时弹出结果：沿哪个轴、什么范围、镜像了几件、跳过几件。

没有子工具大师时，按钮在单独的 **Z插件 → 批量镜像** 栏里，叫「只处理可见子工具」「沿 X / Y / Z 镜像」「说明」。完整说明见 [使用说明.txt](使用说明.txt)。

| 情况 | 插件怎么做 |
|---|---|
| 有分件带多个细分级别 | ZBrush 自带的镜像不支持，插件整批停止、什么都不改，并告诉你是第几件。可以先 Del Lower / Del Higher 只留一级，或关掉它的眼睛、打开「只处理可见」排除它 |
| 有分件带遮罩或局部隐藏 | 先问你。确定：在副本里清除遮罩、显示全部后整件镜像（原 Tool 不变）；取消：什么都不改 |
| 某一件翻完位置不对 | 立即停止并报出第几件；原 Tool 不变 |

## 限制

- 镜面固定是世界原点的 X=0 / Y=0 / Z=0 平面，不按模型中心，也不能选任意平面。
- 带多个细分级别的分件不能镜像（见上表）。
- 副本里被镜像的分件不保留遮罩和局部隐藏（ZBrush 的镜像本身做不到）。
- 实测的是每件约 100 点的测试网格和 40 件的场景，百万面级分件的耗时没有测。
- 没有测过 ZBrush 2026.0.x 和 2027。

## 原理

1. 先在原 Tool 上逐件检查细分级别、遮罩和局部隐藏。检查会临时改显示状态，查完把撤销计数退回去，原 Tool 逐点不变。
2. 用 复制工具 + 粘贴工具 得到完整副本。ZBrush 会把复制时选中的子工具改名为「名字_1」，插件用 ZBrush 自带的 `ZFileUtils64.dll` 改回原名。
3. 在副本里逐件用 Tool → Deformation → Mirror 翻转。
4. 每件翻完都对比包围盒，确认真的按原点平面翻过去了，不对就停止。

做这个插件时测出来的几条 ZBrush 规律：
- Deformation 里的 Mirror 按世界原点平面逐点翻转，同时反转面的绕向，所以面朝向正确；UV、顶点色、多边形组都保留。
- 有多个细分级别时 Mirror 会弹提示拒绝执行。先冻结细分再镜像会丢 UV、法线反向，不能这么做。
- Mirror 只翻看得见的面，完全遮住的点不会动。
- 复制工具 + 粘贴工具能完整复制整个 Tool（包括文件夹和贴图），唯一的副作用是上面说的「名字_1」。
- 用 IUnPress 互相弹起的「单选开关」，脚本里用 ISet 测都正常，鼠标一点却会退回默认值。所以面板改成一个开关加每个轴一个按钮；这类界面一定要用鼠标真点一次再验收。
- 每按一次插件按钮，ZBrush 会重新执行一遍脚本顶层，全局变量会被重置，所以开关状态要在运行时用 IGet 读取。
- 插件可以把按钮放进别的插件的面板：先用 IExists 判断那个面板在不在，再让自己的文件名排在它后面加载（这里用 `zz_` 前缀）。

## 验收

每个版本、每种语言都跑了同一套自动用例（全部子工具 / 只处理可见 / 三个轴 / 再翻一次回到原样 / 多细分级别停止 / 遮罩和隐藏的确定与取消 / 40 件场景），导出 OBJ 逐点核对，全部通过。中文版另外在四个版本里用鼠标点子工具大师面板里的开关和按钮，并另存 ZTL、重开 ZBrush 后复测。详见 [验收记录.md](验收记录.md)。

## 修改 / 构建

```
python generate_plugin.py
```

源文件是 `zscript/bm_body.txt`，界面文字在 `generate_plugin.py` 里，结果写到 `build/{zh,en,ja}/{2022,2025}/`。2022 版给 2022 和 2024 用，2025 版给 2025 和 2026 用。生成时会做静态检查（字符串长度、括号、StrMerge 段数等）。
`build/{zh,en,ja}/seed.zsc` 不是生成器产生的，是让 ZBrush 2022 编译出来的“种子”：安装时把它的时间设得比 `.txt` 旧，ZBrush 启动时就会用自己的版本重新编译插件。不要删掉它，种子必须由支持的最老版本（2022）编译。
加 `--test` 会另外生成带自检按钮的测试版，测试网格生成和核对脚本在 `tests/`（用法见 [tests/README.md](tests/README.md)）。

---

## English

**BatchMirror** flips every SubTool of the current Tool across the world-origin X=0, Y=0 or Z=0 plane in one go and puts the result in a copy of the Tool. All parts share the same mirror plane, so they still fit together. The original Tool is not changed. ZBrush's own Mirror flips one SubTool at a time; this flips the whole kit.

- Tested on ZBrush 2022.0.5, 2024.0.4, 2025.0.1 and 2026.1, English and Chinese builds (Japanese build added in v1.0.1)
- The buttons sit at the bottom of ZBrush's own **SubTool Master** panel (or in their own palette if SubTool Master is missing)
- Names, order, folders, visibility, polygroups, UVs, textures and polypaint are kept; faces stay facing outward
- No Python, no manual loading

**Install:** download the zip from [Releases](../../releases), extract it, close ZBrush, run `install.bat` and press **2 = English**. If ZBrush is not found, drag its folder onto `install.bat`. Then open **ZPlugin > SubTool Master** and scroll to the bottom of the panel.

**Use:** draw the Tool and enter Edit mode. Leave **Batch Mirror Visible Only** off to mirror every SubTool (hidden ones included), or turn it on for shown SubTools only. Click **Batch X**, **Batch Y** or **Batch Z**. The whole Tool is copied first and only the copy is changed; save it yourself if you want to keep it. Without SubTool Master the controls are in **ZPlugin > Batch Mirror** (Visible Only, Mirror X / Y / Z, How To Use).

**Stops and questions:** SubTools with several subdivision levels stop the whole batch (ZBrush's Mirror refuses them) and nothing is changed. For masked or partly hidden SubTools you are asked first; OK clears the mask and shows everything in the copy before mirroring.

**Limits:** the mirror plane is always through the world origin. Masks and hidden polygons are not kept in the mirrored copy. Tested with small test meshes and a 40-part scene; million-polygon parts were not timed. ZBrush 2026.0.x and 2027 are untested.

## License

[AGPL-3.0](LICENSE)
