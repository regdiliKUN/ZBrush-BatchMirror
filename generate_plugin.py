"""由 zscript/bm_body.txt 生成 ZBrush 批量镜像插件。

  python generate_plugin.py          -> build/{zh,en,ja}/{2022,2025}/BatchMirror.txt
  python generate_plugin.py --test   -> 另外生成 build/test/{zh,en}/{2022,2025}/（多一组自检按钮 Z插件 > BMTest，只在测试时用）

2022 版（[IConfig,2022]）给 2022/2024 用，2025 版（[IConfig,2025]）给 2025/2026 用。
源文件纯 ASCII；中文在加载时用 StrFromAsc 拼出来（直接写中文会乱码）。
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "1.0.1"

TEXT = {
    "zh": {
        "pal": "批量镜像",
        "b_vis": "只处理可见子工具", "h_vis": "关（默认）：处理当前 Tool 的全部子工具，包括隐藏的分件。开：只处理自己的眼睛开着、所在文件夹也显示的分件。Solo 不影响范围。",
        "b_runx": "沿 X 镜像", "h_runx": "先完整复制当前 Tool，再把副本里的分件沿 X 轴翻转：X 坐标取反，以 X=0 平面为镜面（常用）。原 Tool 不变。",
        "b_runy": "沿 Y 镜像", "h_runy": "先完整复制当前 Tool，再把副本里的分件沿 Y 轴翻转：Y 坐标取反，以 Y=0 平面为镜面。原 Tool 不变。",
        "b_runz": "沿 Z 镜像", "h_runz": "先完整复制当前 Tool，再把副本里的分件沿 Z 轴翻转：Z 坐标取反，以 Z=0 平面为镜面。原 Tool 不变。",
        "b_help": "说明", "h_help": "显示使用说明。",
        "hb_vis": "批量镜像只处理可见", "hb_runx": "批量镜像X", "hb_runy": "批量镜像Y", "hb_runz": "批量镜像Z", "hb_help": "批量镜像说明",
        "s_all": "全部子工具", "s_vis": "仅可见子工具",
        "m_done1": "批量镜像完成：沿 ", "m_done2": " 轴翻转（以 ", "m_done3": "=0 平面为镜面），范围：", "m_done4": "。",
        "m_done5": "已镜像 ", "m_done6": " 件，跳过 ",
        "m_done7": " 件（不在范围内）。结果是新的 Tool，已显示在画布上；原 Tool 没有改动，要保留结果请自己保存。",
        "m_flag1": "其中 ", "m_flag2": " 件原来有遮罩或局部隐藏，已在副本里清除遮罩、显示全部后整件镜像（原 Tool 里的遮罩和隐藏还在）。",
        "m_ren1": "注意：副本里第 ", "m_ren2": " 件被 ZBrush 自动改名为「", "m_ren3": "」，找不到 ZFileUtils64.dll，没能改回原名，请手动改名。",
        "m_solo": "Solo 开着：范围仍按眼睛和文件夹的显示状态计算，Solo 只是临时显示，不影响范围。",
        "m_sd1": "没有镜像，也没有改动任何东西：有 ", "m_sd2": " 件带多个细分级别，ZBrush 的镜像对这种分件会拒绝执行。例如第 ",
        "m_sd3": " 件「", "m_sd4": "」。",
        "m_sd5": "可以先在这些分件上用 Tool > Geometry 的 Del Lower 或 Del Higher 只留一级；或者打开「只处理可见」开关并关掉它们的眼睛，把它们排除在外。",
        "m_cancel": "已取消，没有改动任何东西。",
        "m_copyfail": "完整复制 Tool 失败（复制工具 / 粘贴工具没有得到完整副本），没有改动任何东西。",
        "m_fail1": "批量镜像没有完成：处理到第 ", "m_fail2": " 件「", "m_fail3": "」时出错。",
        "m_r4": "这一件的名字和开始时记录的不一样（分件顺序对不上），已停止。",
        "m_r5": "这一件有多个细分级别，已停止。",
        "m_r6": "这一件不能用变形里的镜像，已停止。",
        "m_r8": "镜像后它的位置不对（包围盒没有按原点平面翻转），已停止。",
        "m_fail4": "副本里已经翻过去 ", "m_fail5": " 件，后面的没有动。",
        "m_fail6": "原 Tool 没有改动，已经切回原 Tool。没做完的副本还在工具列表里，可以删掉。",
        "m_scan1": "检查第 ", "m_scan2": " 件「", "m_scan3": "」的遮罩和隐藏时没能还原（ZBrush 可能为了省内存删了撤销历史），已停止，没有做镜像。",
        "m_scan4": "请看一下这一件的遮罩和隐藏是否和原来一样，必要时用 Ctrl+Z 退回。",
        "m_nomesh": "当前 Tool 不是可以编辑的多边形网格。请先把要镜像的 Tool 画到画布上并进入编辑模式（T）。",
        "m_many": "子工具超过 1000 个，暂不支持，没有改动任何东西。",
        "m_none": "选定的范围里没有分件（是不是都隐藏了？），没有改动任何东西。",
        "m_us1": "没有镜像，也没有改动任何东西：有 ", "m_us2": " 件不能用变形里的镜像（可能不是多边形网格）。例如第 ",
        "m_us3": " 件「", "m_us4": "」。",
        "m_ask1": "有 ", "m_ask2": " 件带遮罩或局部隐藏，ZBrush 的镜像只会翻没遮住、看得见的部分。确定：在副本里清除遮罩、显示全部后整件镜像（原 Tool 不变）；取消：不改动任何东西。",
        "m_help1": "1. 默认处理全部子工具（含隐藏的）；打开「只处理可见」开关则只处理眼睛开着、所在文件夹也显示的分件。然后点 X / Y / Z 镜像按钮。",
        "m_help2": "2. 插件先完整复制 Tool，只改副本，原 Tool 不变。所有分件按同一个原点平面翻转，装配位置不变；名称、文件夹、可见状态、多边形组、UV、贴图、顶点色都保留。",
        "m_help3": "3. 带多个细分级别的分件 ZBrush 镜像不了，会整批停止、不做任何改动；带遮罩或局部隐藏的分件会先问你。",
    },
    "en": {
        "pal": "Batch Mirror",
        "b_vis": "Visible Only", "h_vis": "Off (default): every SubTool of the current Tool, hidden ones included. On: only SubTools whose eye is on and whose folder is shown. Solo does not change the range.",
        "b_runx": "Mirror X", "h_runx": "Copies the whole Tool, then flips the SubTools of the copy along X (X becomes -X, mirror plane X=0). The original Tool is not changed.",
        "b_runy": "Mirror Y", "h_runy": "Copies the whole Tool, then flips the SubTools of the copy along Y (Y becomes -Y, mirror plane Y=0). The original Tool is not changed.",
        "b_runz": "Mirror Z", "h_runz": "Copies the whole Tool, then flips the SubTools of the copy along Z (Z becomes -Z, mirror plane Z=0). The original Tool is not changed.",
        "b_help": "How To Use", "h_help": "Shows the instructions.",
        "hb_vis": "Batch Mirror Visible Only", "hb_runx": "Batch X", "hb_runy": "Batch Y", "hb_runz": "Batch Z", "hb_help": "Batch Mirror Help",
        "s_all": "all SubTools", "s_vis": "visible SubTools only",
        "m_done1": "Batch mirror done: flipped along ", "m_done2": " (mirror plane ", "m_done3": "=0), range: ", "m_done4": ".",
        "m_done5": "Mirrored ", "m_done6": " SubTools, skipped ",
        "m_done7": " (out of range). The result is a new Tool, shown on the canvas; the original Tool is unchanged. Save the result yourself if you want to keep it.",
        "m_flag1": "", "m_flag2": " of them had a mask or hidden polygons: in the copy the mask was cleared and everything shown before mirroring (the original still has them).",
        "m_ren1": "Note: ZBrush renamed SubTool ", "m_ren2": " of the copy to ", "m_ren3": " and ZFileUtils64.dll was not found to rename it back. Please rename it by hand.",
        "m_solo": "Solo is on: the range still follows the eyes and folder eyes; Solo is only a temporary view.",
        "m_sd1": "Nothing mirrored, nothing changed: ", "m_sd2": " SubTools have several subdivision levels and ZBrush refuses to mirror them. For example SubTool ",
        "m_sd3": " (", "m_sd4": ").",
        "m_sd5": "Keep one level on them first (Tool > Geometry > Del Lower or Del Higher), or use Visible Only and turn their eyes off to leave them out.",
        "m_cancel": "Cancelled. Nothing was changed.",
        "m_copyfail": "Copying the whole Tool failed (Copy Tool / Paste Tool gave no complete copy). Nothing was changed.",
        "m_fail1": "Batch mirror stopped at SubTool ", "m_fail2": " (", "m_fail3": ").",
        "m_r4": "Its name is not the one recorded at the start (the order changed). Stopped.",
        "m_r5": "It has several subdivision levels. Stopped.",
        "m_r6": "Deformation > Mirror is not available for it. Stopped.",
        "m_r8": "After mirroring it is not where it should be (its bounding box was not flipped across the origin plane). Stopped.",
        "m_fail4": "In the copy ", "m_fail5": " SubTools were flipped, the rest is untouched.",
        "m_fail6": "The original Tool is unchanged and active again. The unfinished copy is still in the Tool list; you can delete it.",
        "m_scan1": "Checking SubTool ", "m_scan2": " (", "m_scan3": ") for a mask or hidden polygons could not be undone (ZBrush may have dropped undo history to save memory). Stopped, nothing mirrored.",
        "m_scan4": "Please check its mask and hidden polygons and use Ctrl+Z if needed.",
        "m_nomesh": "The current Tool is not an editable PolyMesh. Draw the Tool on the canvas and enter Edit mode (T) first.",
        "m_many": "More than 1000 SubTools are not supported. Nothing was changed.",
        "m_none": "No SubTool is in the chosen range (all hidden?). Nothing was changed.",
        "m_us1": "Nothing mirrored, nothing changed: ", "m_us2": " SubTools cannot use Deformation > Mirror (not a PolyMesh?). For example SubTool ",
        "m_us3": " (", "m_us4": ").",
        "m_ask1": "", "m_ask2": " SubTools have a mask or hidden polygons, and ZBrush mirrors only their unmasked, visible part. OK: clear the mask and show all in the copy, then mirror them whole (the original stays as it is). Cancel: change nothing.",
        "m_help1": "1. By default every SubTool is mirrored, hidden ones included; turn on the Visible Only switch for shown SubTools only. Then click the X, Y or Z button.",
        "m_help2": "2. The whole Tool is copied first and only the copy is changed. All SubTools flip across the same origin plane, so they still fit together; names, folders, visibility, polygroups, UV, textures and vertex colors are kept.",
        "m_help3": "3. SubTools with several subdivision levels cannot be mirrored by ZBrush: the whole batch stops. For masks or hidden polygons you are asked first.",
    },
    "ja": {
        "pal": "一括ミラー",
        "b_vis": "表示中のみ処理", "h_vis": "オフ（既定）：現在のツールの全サブツール（非表示含む）。オン：目のアイコンがオンで、フォルダも表示中のものだけ。Solo は範囲に影響しません。",
        "b_runx": "X でミラー", "h_runx": "ツール全体をコピーし、コピーのサブツールを X 軸で反転（X を反転、X=0 平面が鏡面。よく使う）。元のツールは変わりません。",
        "b_runy": "Y でミラー", "h_runy": "ツール全体をコピーし、コピーのサブツールを Y 軸で反転（Y を反転、Y=0 平面が鏡面）。元のツールは変わりません。",
        "b_runz": "Z でミラー", "h_runz": "ツール全体をコピーし、コピーのサブツールを Z 軸で反転（Z を反転、Z=0 平面が鏡面）。元のツールは変わりません。",
        "b_help": "使い方", "h_help": "使い方を表示します。",
        "hb_vis": "一括ミラー表示中のみ", "hb_runx": "一括ミラーX", "hb_runy": "一括ミラーY", "hb_runz": "一括ミラーZ", "hb_help": "一括ミラー使い方",
        "s_all": "全サブツール", "s_vis": "表示中のサブツールのみ",
        "m_done1": "一括ミラー完了：", "m_done2": " 軸で反転（", "m_done3": "=0 平面が鏡面）、範囲：", "m_done4": "。",
        "m_done5": "ミラー ", "m_done6": " 個、スキップ ",
        "m_done7": " 個（範囲外）。結果は新しいツールでキャンバスに表示中。元のツールは不変。残すなら自分で保存してください。",
        "m_flag1": "うち ", "m_flag2": " 個はマスクか部分非表示があり、コピー側でマスク解除・全表示してから丸ごとミラー（元のツールはそのまま）。",
        "m_ren1": "注意：コピーの ", "m_ren2": " 番目が ZBrush により「", "m_ren3": "」に改名され、ZFileUtils64.dll がなく戻せません。手動で改名して。",
        "m_solo": "Solo がオン：範囲は目のアイコンとフォルダの表示で決まります。Solo は一時表示なので範囲に影響しません。",
        "m_sd1": "ミラーせず、何も変更していません：", "m_sd2": " 個に複数のサブディビジョンレベルがあり、ZBrush がミラーを拒否します。例：",
        "m_sd3": " 番目「", "m_sd4": "」。",
        "m_sd5": "先に Tool > Geometry の Del Lower / Del Higher で 1 レベルにするか、「表示中のみ」をオンにして目をオフにし除外してください。",
        "m_cancel": "キャンセルしました。何も変更していません。",
        "m_copyfail": "ツール全体のコピーに失敗（Copy Tool / Paste Tool で完全なコピーが得られません）。何も変更していません。",
        "m_fail1": "一括ミラー未完了：", "m_fail2": " 番目「", "m_fail3": "」でエラー。",
        "m_r4": "名前が開始時の記録と違います（順序が合わない）。停止しました。",
        "m_r5": "複数のサブディビジョンレベルがあります。停止しました。",
        "m_r6": "Deformation の Mirror が使えません。停止しました。",
        "m_r8": "ミラー後の位置が不正（バウンディングボックスが原点平面で反転していない）。停止しました。",
        "m_fail4": "コピーでは ", "m_fail5": " 個を反転済み、残りは未変更です。",
        "m_fail6": "元のツールは不変で、元のツールに戻しました。未完成のコピーはツール一覧に残っているので削除できます。",
        "m_scan1": "", "m_scan2": " 番目「", "m_scan3": "」のマスク・非表示を調べた後に戻せません（アンドゥ履歴が削除された可能性）。停止、ミラーなし。",
        "m_scan4": "このサブツールのマスクと非表示が元通りか確認し、必要なら Ctrl+Z で戻してください。",
        "m_nomesh": "現在のツールは編集可能なポリメッシュではありません。キャンバスに描いて編集モード（T）にしてください。",
        "m_many": "サブツールが 1000 個を超える場合は未対応です。何も変更していません。",
        "m_none": "選んだ範囲にサブツールがありません（全部非表示？）。何も変更していません。",
        "m_us1": "ミラーせず、何も変更していません：", "m_us2": " 個は Deformation の Mirror が使えません（ポリメッシュでない？）。例：",
        "m_us3": " 番目「", "m_us4": "」。",
        "m_ask1": "", "m_ask2": " 個にマスクか部分非表示があり、ZBrush はマスクされていない表示部分だけ反転します。OK：コピー側でマスク解除・全表示して丸ごとミラー（元は不変）。キャンセル：何もしない。",
        "m_help1": "1. 既定は全サブツール（非表示含む）。「表示中のみ」をオンにすると表示中のものだけ。X / Y / Z ボタンを押します。",
        "m_help2": "2. まずツール全体をコピーし、コピーだけ変更します。全パーツ同じ原点平面で反転するので組み位置は不変。名前・フォルダ・表示・ポリグループ・UV・テクスチャ・頂点色を保持。",
        "m_help3": "3. 複数サブディビジョンのパーツは ZBrush がミラーできず一括で停止（変更なし）。マスクや部分非表示があれば先に確認します。",
    },
}


def strmerge_chain(var, text):
    """把中文拆成 UTF-8 字节用 StrFromAsc 拼出来，每个 StrMerge 不超过 10 段。"""
    bs = list(text.encode("utf-8"))
    assert len(bs) < 250, (var, len(bs), text)
    lines = ["[VarSet,%s,[StrMerge,%s]]" % (var, ",".join("[StrFromAsc,%d]" % c for c in bs[:10]))]
    for i in range(10, len(bs), 9):
        lines.append("[VarSet,%s,[StrMerge,#%s,%s]]" % (var, var, ",".join("[StrFromAsc,%d]" % c for c in bs[i:i + 9])))
    return lines


def set_text(var, text):
    if text == "":
        return []
    if text.isascii():
        assert len(text) < 250 and '"' not in text and "[" not in text and "]" not in text, var
        return ['[VarSet,%s,"%s"]' % (var, text)]
    return strmerge_chain(var, text)


def build(lang, ver, test=False):
    read = lambda n: open(os.path.join(HERE, "zscript", n), encoding="ascii").read().replace("\r\n", "\n")
    t = read("bm_body.txt").replace("__TEST__", read("bm_test.txt") if test else "")
    t = t.replace("__VERSION__", VERSION).replace("__LANG__", lang)
    t = t.replace('"ZPlugin:__pal__"', "#MXP_PAL")
    paths = sorted(set(re.findall(r'"ZPlugin:__pal__:__(\w+?)__"', t)))
    t = re.sub(r'"ZPlugin:__pal__:__(\w+?)__"', lambda m: "#MXP_" + m.group(1).upper(), t)
    t = re.sub(r'"__(\w+?)__"', lambda m: "#MXT_" + m.group(1).upper(), t)
    head = ["// GENERATED from zscript/bm_body.txt by generate_plugin.py (pure ASCII; Chinese text is built with StrFromAsc at load time)", "[IConfig,%s]" % ver]
    T = TEXT[lang]
    assert set(T) == set(TEXT["zh"]), set(T) ^ set(TEXT["zh"])
    for k in T:      # 按钮名里有半角冒号会被当成路径分隔符（2026 会崩溃）
        assert k[:2] not in ("b_", "pa") or ":" not in T[k], "colon in button name: " + T[k]
    for k, v in T.items():
        head.append('[VarDef,MXT_%s,""]' % k.upper())
        head += set_text("MXT_" + k.upper(), v)
    head += ['[VarDef,MXP_PAL,""]', '[VarSet,MXP_PAL,[StrMerge,"ZPlugin:",#MXT_PAL]]']
    for k in paths:
        head.append('[VarDef,MXP_%s,""]' % k.upper())
        head.append('[VarSet,MXP_%s,[StrMerge,"ZPlugin:",#MXT_PAL,":",#MXT_%s]]' % (k.upper(), k.upper()))
    # 有子工具大师（SubTool Master）时，按钮挂进它的面板，用带“批量镜像”字样的名字
    head.append('[VarDef,MXHOST,0]')
    head.append('[If,[IExists,"ZPlugin:SubTool Master"],[VarSet,MXHOST,1]]')
    host = ['[If,MXHOST,', '  [VarSet,MXP_PAL,"ZPlugin:SubTool Master"]']
    for k in paths:
        if "h" + k in T:
            host.append('  [VarSet,MXP_%s,[StrMerge,"ZPlugin:SubTool Master:",#MXT_H%s]]' % (k.upper(), k.upper()))
    host.append(']')
    head += host
    t = "\n".join(head) + "\n" + t
    for v in set(re.findall(r"#(MX[TP]_\w+)", t)):
        assert "[VarDef,%s," % v in t, "no text for " + v
    t.encode("ascii")
    check(t)
    # 拼出来的消息不能超过 255 字节：按最长数字 4 位、名字 60 字节估算
    for a, b, c, d in (("m_sd1", "m_sd2", "m_sd3", "m_sd4"), ("m_us1", "m_us2", "m_us3", "m_us4"), ("m_scan1", "m_scan2", "m_scan3", "")):
        n = sum(len(T[k].encode()) for k in (a, b, c, d) if k) + 8 + 60
        assert n <= 255, (lang, a, n)
    extra = {("m_done1", "m_done2", "m_done3", "m_done4"): 2 + len(T["s_vis"].encode()),
             ("m_done5", "m_done6", "m_done7"): 8, ("m_flag1", "m_flag2"): 4, ("m_ask1", "m_ask2"): 4,
             ("m_fail1", "m_fail2", "m_fail3"): 4 + 60, ("m_fail4", "m_fail5"): 4, ("m_ren1", "m_ren2", "m_ren3"): 4 + 60}
    for keys, more in extra.items():
        n = sum(len(T[k].encode()) for k in keys) + more
        assert n <= 255, (lang, keys, n)
    return t


def check(t):
    """ZScript 静默编译失败的几个常见原因，生成时就拦住。"""
    code = "\n".join(l for l in t.split("\n") if not l.strip().startswith("//"))
    for s in re.findall(r'"([^"]*)"', code):
        assert len(s.encode("utf-8")) <= 250, "string too long: " + s
        assert "[" not in s and "]" not in s, "bracket in string: " + s
    assert not re.search(r"__\w+__", code), re.search(r"__\w+__", code).group()
    plain = re.sub(r'"[^"]*"', '""', code)
    assert plain.count("[") == plain.count("]"), "unbalanced brackets"
    assert plain.count("(") == plain.count(")"), "unbalanced parentheses"
    d = 0
    for i, c in enumerate(plain):
        d += (c == "[") - (c == "]")
        assert d >= 0, "closing bracket without opening near: " + plain[max(0, i - 80):i + 1]
    variables = {v.lower() for v in re.findall(r"\[VarDef,(\w+)", code)}
    routines = {r.lower() for r in re.findall(r"\[RoutineDef,(\w+)", code)}
    assert not variables & routines, "variable/routine name clash: %s" % (variables & routines)
    for r in re.findall(r"\[RoutineCall,(\w+)", code):
        assert r.lower() in routines, "unknown routine " + r
    for v in re.findall(r"\[Var(?:Set|Inc|Dec|Add|Sub),(\w+)", code):
        assert v.lower() in variables, "undefined variable " + v
    for v in re.findall(r"#(\w+)", code):
        assert v.lower() in variables, "undefined string variable #" + v
    assert "==" not in plain and "!=" not in plain and "&&" not in plain, "use = <> * like the tested plugins"
    for m in re.finditer(r"\[StrMerge,", plain):
        depth, n, i = 1, 1, m.end()
        while depth:
            c = plain[i]
            depth += (c == "[") - (c == "]")
            n += c == "," and depth == 1
            i += 1
        assert n <= 10, "StrMerge with %d parts near: %s" % (n, plain[m.start():m.start() + 140])


def write(name, text):
    d = os.path.join(HERE, "build", name)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "BatchMirror.txt")
    open(p, "w", encoding="ascii", newline="\r\n").write(text)
    print("build/%s/BatchMirror.txt  %d bytes" % (name, os.path.getsize(p)))


if __name__ == "__main__":
    for lang in ("zh", "en", "ja"):
        for ver in ("2022", "2025"):
            write("%s/%s" % (lang, ver), build(lang, ver))
            if "--test" in sys.argv:
                write("test/%s/%s" % (lang, ver), build(lang, ver, True))
