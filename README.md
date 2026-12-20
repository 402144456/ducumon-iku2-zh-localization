# 《Ducumon Iku 2》3DS 汉化记录（宝可梦 X 改版）

把日文改版 3DS 游戏 **Ducumon Iku 2 v1d1f**（基于《宝可梦 X》）的中文文本装上，
使用「起航汉化组」的宝可梦 X 汉化版文本与字体，配合 Xzonn 的 `PCTRGen6Tools` 导出/导入。

- 最终 ROM：`Ducumon Iku 2 v1d1f-zh.3ds`（1,945,534,464 字节，解密态）
- SHA256：`E69F153082EA771B58AECB04484BE96F0B78513F14AF3648035497C31662593C`
- 在 Citra 上验证通过（语言选择界面、开场 CG、取名界面、室内场景均正常显示中文）

> 本仓库**不含游戏本体**，只放修改记录与工具脚本。相关版权归各自权利人所有。

## 需要的材料

| 材料 | 用途 |
|---|---|
| `Ducumon Iku 2 v1d1f.3ds`（加密原 ROM） | 需要先解密（如用 `3DSFormat` 等工具） |
| 起航汉化组《宝可梦 X》汉化版 `X_1.5_ver_21_9_6.cci` | 中文文本 + 字体 |
| [Xzonn/PCTRGen6](https://github.com/Xzonn/PCTRGen6) + [PCTRGen6Tools](https://github.com/Xzonn/PCTRGen6Tools) | 文本导出/导入 |
| [3dstool](https://github.com/dnasdw/3dstool) | 3DS 拆包/打包 |

> 起航的 X/Y 汉化版文本可以从 `X_1.5_ver_21_9_6.cci` 用同一套工具导出。

## 流程

### 1. 解密 3DS

加密的 `.3ds` 用 `3DSFormat`（或其它解密工具）解密，得到 ExHeader 明文的 `*-dec.3ds`。
本仓库产物就是基于解密态重建的。

### 2. 解包 romfs

```powershell
ctrtool --intype=ncsd -n 0 --romfsdir=romfs <dec.3ds>
```

### 3. 导出文本（PCTRGen6Tools）

```powershell
# 先解 garc 成 *.bin
PCTRGen6Tools.exe export -p romfs -o exp_all
# 再逐目录把 *.bin 文本导成 JSON（注意：export-text 只扫当前目录的 *.bin，不递归）
PCTRGen6Tools.exe export-text -p <dir> -o <textdir> -r <dir>
```

- `-r` 必须填同一个目录：不传的话所有行都会被标记为 `trash`，导不出任何 JSON。
- 这样导出的是全部文本：`4,018` 个 JSON、`278,724` 行。

### 4. 导出起航中文文本

对 `X_1.5_ver_21_9_6.cci` 做同样的事（`ctrtool` 解出 romfs → export → export-text），
得到 `4,054` 个 JSON。

### 5. 对齐 & 合并

Iku 2 的 4,018 个文本文件在起航那边**全部能按同路径找到**：
`4,002` 个行数一致，另 `16` 个的行数差 1（起航自己在末尾多了一行 `Ver. 1.5 21/9/6`，忽略掉即可对齐）。

```powershell
python scripts/merge_text.py
```

合并规则：`iku2_json[i].translation = qx_text[i].translation`（`i` 取 iku2 的行号）。
合并后的 JSON 里把所有行 `trash` 设为 `false`，保证所有行都会被写入。

### 6. 写回 garc

```powershell
# 逐目录 import-text
PCTRGen6Tools.exe import-text -p <exp_all目录> -r <text_cn目录> -o <bins_cn目录>
# 重新打包 garc
PCTRGen6Tools.exe import -p romfs -r bins_cn -o romfs_cn
```

得到 34 个中文文本 garc。

### 7. 字体（关键！）

把起航版的这些文件覆盖到 romfs：

- `a/1/6/5`（主字体，114MB）
- `a/1/8/5`（第二字体）
- `a/1/4/0`（字体相关）

**只换 `a/1/6/5` 是不够的**——那样会出现「缺字」（部分汉字显示成 `?`）。
`a/1/8/5` 没换是之前缺字的真正原因。

### 8. 重建 ROM

ExeFS / ExHeader / logo / plain 全部沿用 Iku 2 原样（**不要**换起航的 exefs，见下）。

```powershell
3dstool -c -t romfs -f romfs.bin --romfs-dir romfs_test
3dstool -c -t cxi  -f part0.cxi --header ncchheader.bin --exh exh.bin --logo logo.bin `
        --plain plain.bin --exefs exefs.bin --romfs romfs.bin --not-encrypt
3dstool -c -t cci  -f out.3ds -0 part0.cxi --header ncsdheader.bin --not-pad
```

## 坑与注意

- **缺字**：只换 `a/1/6/5` 没用，`a/1/8/5` 也要换。
- **起航的 `code.bin` 不能直接拿来用**：起航是 v1.5 + 汉化改动重编译的，和 Iku 2（v1.0）的
  ExeFS 代码差异 4.56MB/5.16MB（~90%）。换上去会**黑屏**（0 FPS）。本方案用 Iku 2 自己的 ExeFS 即可。
- `PCTRGen6Tools export-text` 不带 `-r` 会把所有行标 `trash`，导不出东西。
- `PCTRGen6Tools import-text` 遇到以 `\` 结尾的行会 `IndexOutOfRangeException`（10 行，`[VAR BDFF]\` 这类），
  手动把行尾 `\` 转义成 `\\` 即可。
- `ctrtool` 读起航那个 CIA 会报 `Input stream too small`，用 `3dstool` 或读 cci 版本。
- 改字体后第一次启动，语言选择界面即可验证是否还有缺字。

## 已知限制 / 说明

- 中文文本用的是**起航按原版 X 翻译**的文本。Iku 2 改版如果改过剧情文本，那部分会被原版台词顶掉。
  就对比来看两边文本行数/顺序一致（4002/4018 完全相同行数），大概率改版没有动文本。
- 图片类（菜单插画等）还是原文。
