[简体中文](README.md) | **English** | [日本語](README.ja.md)

# BatchMirror · ZBrush Plugin

Flips the whole set of parts in the current Tool across the world-origin X=0 / Y=0 / Z=0 plane in one go, giving a mirrored copy of the Tool. All parts share the same mirror plane, so their assembly positions relative to each other stay the same; the original Tool is not changed.
Handy when you have finished one side of a figure or model kit and need the whole kit for the other side. ZBrush's own Mirror flips one SubTool at a time; this plugin flips the whole set.

- Tested on **ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**, both Chinese and English builds
- v1.0.1 adds a Japanese build: only the UI text differs, the code is the same as the Chinese and English builds
- The buttons sit at the bottom of ZBrush's own **SubTool Master** panel; without SubTool Master they get their own palette
- Names, order, folders, visibility, polygroups, UVs, textures and polypaint are kept; faces keep the correct orientation (they do not turn inside out)
- No Python needed, no manual plugin loading

<img src="docs/panel.png" width="300" alt="BatchMirror buttons at the bottom of the SubTool Master panel">

> If you find it useful, please give it a ⭐ Star!

## Installation

1. Download the zip from [Releases](../../releases) and extract all of it.
2. Close ZBrush, double-click `install.bat` and press **1 = Chinese**, **2 = English** or **3 = Japanese**.
   If ZBrush is not found, drag the ZBrush installation folder onto `install.bat`. If it says it cannot write, right-click and choose "Run as administrator".
3. Open ZBrush and use it at the bottom of the **ZPlugin → SubTool Master** panel. It compiles automatically on first start.

For 2026.1 the plugin is installed in the user plugin folder `%APPDATA%\Maxon\<install folder name>_<number>\ZStartup\ZPlugs64` (this exists only after that version has been started once; otherwise it is installed into `ZData\ZPlugs64` in the install folder, which works too).

Uninstall: close ZBrush and double-click `uninstall.bat`.

## Usage

1. Draw the Tool you want to mirror on the canvas and enter Edit mode (T).
2. Open **ZPlugin → SubTool Master** and choose the scope at the bottom of the panel:
   **Batch Mirror Visible Only** off (default) = process every SubTool, including hidden ones; on = only parts whose own eye is on and whose folder is shown.
3. Click **Batch X**, **Batch Y** or **Batch Z** (X is the most common).
4. The plugin first makes a full copy of the current Tool and changes only the copy. When it is done the new Tool is on the canvas; save it yourself if you want to keep it. At the end a result shows: which axis, what scope, how many parts were mirrored and how many were skipped.

Without SubTool Master the buttons are in a separate **ZPlugin → Batch Mirror** palette, named "Visible Only", "Mirror X / Y / Z" and "How To Use". See [使用说明.txt](使用说明.txt) (Chinese) for the full guide.

| Situation | What the plugin does |
|---|---|
| A part has several subdivision levels | ZBrush's own Mirror doesn't support this, so the plugin stops the whole batch, changes nothing and tells you which part it is. Use Del Lower / Del Higher to keep one level, or turn off its eye and enable "Visible Only" to exclude it |
| A part has a mask or partly hidden polygons | It asks first. OK: in the copy, clear the mask and show everything, then mirror the whole part (the original Tool is unchanged); Cancel: nothing is changed |
| A part ends up in the wrong place after flipping | It stops immediately and reports which part; the original Tool is unchanged |

## Limitations

- The mirror plane is always the world-origin X=0 / Y=0 / Z=0 plane, not the model centre, and you cannot choose an arbitrary plane.
- Parts with several subdivision levels cannot be mirrored (see the table above).
- Mirrored parts in the copy do not keep masks or partial hiding (ZBrush's Mirror itself cannot do this).
- Testing used test meshes of about 100 points per part and a 40-part scene; timing for million-polygon parts was not measured.
- ZBrush 2026.0.x and 2027 have not been tested.

## How it works

1. First it checks each part of the original Tool for subdivision levels, masks and partial hiding. The check temporarily changes the display state; afterwards the undo count is rolled back and the original Tool is unchanged point for point.
2. Copy Tool + Paste Tool gives a complete copy. ZBrush renames the SubTool selected during copying to "name_1"; the plugin renames it back with ZBrush's own `ZFileUtils64.dll`.
3. In the copy, each part is flipped with Tool → Deformation → Mirror.
4. After each part is flipped, its bounding box is compared to confirm it really flipped across the origin plane; if not, it stops.

ZBrush behaviours discovered while making this plugin:
- Mirror in Deformation flips points across the world-origin plane and reverses face winding at the same time, so faces stay correctly oriented; UVs, polypaint and polygroups are kept.
- With several subdivision levels Mirror shows a message and refuses. Freezing subdivision first and then mirroring loses UVs and flips normals, so don't do that.
- Mirror only flips visible faces; fully masked points do not move.
- Copy Tool + Paste Tool copies the entire Tool completely (including folders and textures); the only side effect is the "name_1" mentioned above.
- "Radio switches" that pop each other up with IUnPress test fine with ISet in scripts, but a real mouse click reverts them to the default. So the panel uses one switch plus one button per axis; always click this kind of UI with a real mouse before accepting it.
- Every press of a plugin button makes ZBrush re-run the script's top level, resetting global variables, so switch states have to be read at run time with IGet.
- A plugin can put buttons into another plugin's panel: first use IExists to check whether that panel exists, then make your file load after it by name (here with the `zz_` prefix).

## Acceptance

Every version and language ran the same automated cases (all SubTools / visible only / three axes / flip again back to the original / stop on several subdivision levels / OK and Cancel for masks and hiding / 40-part scene), exporting OBJ and checking point by point; all passed. The Chinese build was additionally tested in all four versions by clicking the switch and buttons in the SubTool Master panel with the mouse, saving the ZTL, reopening ZBrush and testing again. See [验收记录.md](验收记录.md) (Chinese).

## Modifying / building

```
python generate_plugin.py
```

The source is `zscript/bm_body.txt`, UI text lives in `generate_plugin.py`, and output goes to `build/{zh,en,ja}/{2022,2025}/`. The 2022 build is for 2022 and 2024; the 2025 build is for 2025 and 2026. Generation runs static checks (string length, brackets, StrMerge segment counts, etc.).
`build/{zh,en,ja}/seed.zsc` is not produced by the generator; it is a "seed" compiled by ZBrush 2022. At install time its timestamp is set older than the `.txt`, so ZBrush recompiles the plugin with its own version at start-up. Don't delete it; the seed must be compiled by the oldest supported version (2022).
Add `--test` to also generate a test build with self-check buttons; test mesh generation and checking scripts are in `tests/` (see [tests/README.md](tests/README.md)).

## License

[AGPL-3.0](LICENSE)
