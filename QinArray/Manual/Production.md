# 制作、换卷与复现

> Git 用户请先看[分包安装说明](../../Docs/Downloads.md)。文中的交付目录是 `Runtime\v1.2.0\QinForge`。运行游戏只需 Game，离线放映、验算和换卷使用 Gallery。

天枢有三种观察同一计算的方法。Windows 版运行旗阵和指令，可以写程序、改内存、干预旗手。网页的阵图独立实现九种八位直接运算。Blender 母版用几何节点重放一次实算留下的旗色和铜盘变化。三部原片、一部自选题演示和一支宣传片来自 UE5，机位册来自 Blender。

## Blender 母版

打开 `Blender\TS_Court.blend`。场景以米为单位。Blender 5.2.1 LTS 制作，贴图已打包，没有外链库或需要启用的自动运行脚本。母版起始视图在第 115 帧，默认输出 2560 × 1440，Cycles 采样上限 80。机位册单独以 3840 × 2160、采样上限 88 渲染。

1. 在大纲视图找到 `08 · 机位`。选中相机，按 `Ctrl + 小键盘 0` 设为活动相机。`F12` 渲染当前帧。
2. 第 368 帧看 C 机位。黑为 1。从左到右读八面铜盘，`00101010` 为 42。D 机位为正上方全阵，E 机位看中枢。
3. I、J 机位单独演示三人异或门。第 40、136、232、328 帧输出依次为 0、1、0、1。该示范独立循环，换卷时只改变大阵、接收盘和时间标记。
4. 时间范围 1 至 396，24 fps，合计 16.5 秒。每个百人组用 7 个整数字段保存 132 拍。每拍三帧。视口默认用 30 万个面看旗色，渲染时自动换成实例。不要对整阵执行实例实体化。检查脚本曾在两帧逐一核对 30 万个实例的实际状态。

[机位册](../../Docs/Downloads.md#cameras) 可直接查看原始 PNG。母版相机 A 王台、B 朝仪、C 铜盘、D 全阵、E 中枢、F 浑仪、G 宫阙、H 冕旒、I 异或门、J 输出兵。

## QTF 导出与换卷

最便捷的方法是打开[离线阵图](../../Demo/index.html)，选算式、输入 A 和 B、发令。可播放、拖动或直接点“收 Y”。点“导出 Blender 轨迹”，再把下载的 QTF 文件放在交付目录。以下命令在交付目录执行。第一行直接由 C++ 计算并另存一卷。第二行以网页算出的 `1 + 0` 为例。两个方法任选其一。

```powershell
.\Tools\MakeReel.ps1 -Op xor -A 169 -B 101
.\Tools\MakeReel.ps1 -Tape .\TS_1_ADDI_0.qtf
```

每次在 `User\Reels` 中创建带时间戳的新目录。可用 `-Folder` 指向其他磁盘，用 `-Blender` 指定 blender.exe 的完整路径。脚本先用 C++ 三千万旗位重新运算。若提供网页轨迹，两份文件的 SHA-256 必须相符。之后 Blender 后台打开母版、填入新轨迹、另存副本，再启动第二个进程重新打开并验证。母版与已存在的输出均保留。

不运行 PowerShell 脚本时，亦可在 PowerShell 里分别调用两款工具。将路径改为本机 Blender 的安装路径，输出须为新文件。

```powershell
.\Tools\TianShuCLI.exe blender .\new.qtf add 1 0
$Blender = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
& $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\retape.py -- .\Blender\TS_Court.blend .\new.qtf .\new.blend
& $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python .\Tools\retape.py -- .\new.blend .\new.qtf
```

下图用浏览器算出的 `1 + 0` 测试整个流程。C++ 复算后，Blender 写入新轨迹、重开并验证，再从 C 机位渲染第 368 帧。七白一黑，最低位是 1。交付目录的 `Blender\Tapes` 留有这次试验和 `226 − 173` 的原始 QTF，可直接用作 `-Tape` 参数。参看[加法核验](../Evidence/Blender/WebOne.txt)和[减法核验](../Evidence/Blender/WebTwo.txt)。

![1 加 0 换卷后的 C 机位，七白一黑](../Evidence/Blender/One_C368.png)

QTF1 是小端二进制。前 48 字节为 12 个无符号 32 位字，依次为签名、宽 600、高 500、拍数 132、每字 20 位、平面数 7、操作码、A、B、结果、进位和零标志。接下来 132 字节是每拍收到的字节。末尾 7 × 300,000 个字记录每个百人组的时间位。总计 8,400,180 字节。

从第 0 拍计时，第 10 拍发 A，双操作数时第 22 拍发 B，第 30 至 65 拍每五拍计算一位，第 70 拍写回并发 Y。第 60、72、120 拍分别收到三份数据。铜盘翻转有机械过渡，推荐在第 368 帧查看稳定结果。

## 六公里大阵

方阵横向 60 列，纵向 50 排，每个方阵占地 100 × 120 米。每阵 100 个百人组。引擎和 C++ 命令行里的 `Field` 为每一面旗分配一字节，合计 30,000,000 个可寻址旗位。部分旗位负责传令、同步、查表、参考线和待命。

| 区域 | 规模 | 职责 |
| --- | --- | --- |
| 中枢 | 56 列 × 17 排，共 952 阵 | 八个位通道，每位 119 阵，包含门、寄存器、选择器与总线。 |
| 外围 | 2,048 阵 | 每阵存 1 位，合计 256 字节可写指令和数据。 |
| 中央十字 | 借用阵内 2,196 个百人组 | 前 2,048 组存 256 字节只读查找表，余下作参考。 |
| 传令 | 复用每阵独立的传令通道 | 先在阵内票决，再按同一位的各列票决。移动五十排后在下一拍收取。 |

RAM 地址 `0xF0`、`0xF1` 和程序首地址在直接运算中分别用于两个操作数与操作码。运行程序时，代码、变量与堆放顺序由程序决定。`Computer/Directory.h` 负责阵位与地址的反向映射。第 6 至 8 排中间八列留给操作数和部分结果显示，接力票决跳过这些列。

**计算与画面的边界。** 普通模式由 C++ 门规则驱动旗位并回读票数。三人门及十五人实算另行检测近景骨骼。引擎先确认动作稳定、举旗方向和旗布根骨高度，再把读值送给下一级。指令、规则判断、时钟、相机和调度仍由软件执行。CSV 读数来自引擎组件空间，属于虚拟测量。

**规模与取舍。** 主阵通过 600 × 500 的状态纹理驱动材质。近中景有六组不同细节的实例组件，近处可以看清衣甲与旗手。远处和全阵俯瞰用百人组表示密度、变化和旗色。单兵故障会影响计票，远景无法保证单独显示每一名异议者。三千万是逻辑旗位数，独立骨骼只用于近景实算与示范。离线网页将一致的百人组视为一票，支持无干预八位运算。它会读取 Blender 的轨迹并用独立 JavaScript 实现逐字节重建，支持原格式导出。

## 让王台执行新算式

王台按 `Y` 演算 1 加 0，八位阵按 `Y` 使用当前操作数和运算。`QinRiver.cpp` 以独立会话运行，`Computer/Edict.h` 管理改令、读旗、阵纹和回读。正常离场或中断都会还原先前的会话。

| 演出时间 | 数据经过的位置 |
| --- | --- |
| 0 至 7.67 秒 | 第一名输入兵持 A 最低位的反值。第二人原定在锁定时举黑旗。按 `I` 可令他保持白旗，锁定前可撤销。 |
| 10.40 秒起 | 异或门输出兵举旗。旗布根骨稳定后，取实际读值写入 A 最低位。如果到 12.75 秒仍读不到，停止本轮。 |
| 30 至 38 秒 | 八位逐位执行，结果低八位写入和线。另算的参考值只用于校验。 |
| 约 43 至 61 秒 | 读八条结果线的票数，组出首排。镜像铺开五十排，逐排使用左右邻位异或的 90 号规则。 |
| 约 61 至 75 秒 | 发出结果，传过五十排。收到字节后再写十进制大字和八个二进制格。由阵中笔画与小格分别读回。 |

首排从零编号。中轴两格 29、30 固定，各位从低到高，位号 `i` 的两格在 `26 − 3i` 和 `33 + 3i`。边界以外按 0 处理。这个纹样和后面的传令是两次独立的展开。256 种字节都有唯一的首排。对于 1，完整图中有 616 个黑色方阵。对于 0，有 664 个。

从解压后的交付目录可直接运行自选题。下面是 226 减 173。`-QinOp` 取 0 至 8，依次为加、减、与、或、异或、与非、非、左移一位、右移一位。`-QinReverse` 预先改令。

```powershell
.\Windows\QinArray.exe -QinPlay -QinRiver -QinEdict -QinOp=1 -QinA=226 -QinB=173 -QinCap=60
```

**从画面反查。** 使用 Python、NumPy、Pillow 和 FFmpeg，在交付目录运行下列命令。解码器对固定俯拍机位取样，跳过基准线边缘和字幕遮挡部分。先从图像独立识别数字与二进制格，再与记录的答数比较。镜头、字号或色调改变后需要重新标定。

```powershell
python .\Tools\optical.py .\Evidence\Order --movies .\Film\Order
```

[19 次画面读数](../Evidence/Order/optical.json)覆盖 15 幅实机图及两个分辨率各两帧视频，共 51,956 个可读方格。[另外两轮](../Evidence/Order/probe.json)从网页生成 `73 XOR 167` 的原令和改令参数，在 1080p 的实机画面核对 11,224 格。比较[改令前的 238](../Evidence/Order/probe0_1820.png)和[改令后的 239](../Evidence/Order/probe1_1820.png)。这项测试检验最终画面，运行时的计算无需图像识别。

## 三日推演的算法

这是一台有限字长的离散演示机。RAM `0xE0–0xE5` 存三颗星的横纵坐标，`0xE6–0xEB` 存六个补码速度。初始中心是 (128, 128)。没有录好的坐标供程序查阅。

- 每对星体取相对位移，把两轴四舍五入到 16 的倍数。恰好在中间时向正方向取整。高低四位合成索引，读一张 256 项加速度表。横向分量取 `round(6400 × dx / (dx² + dy² + 28²)^(3/2))`。交换半字节再查同一张表得到纵向分量。
- 每对施加等量反向速度增量，之后用更新过的速度推进位置。每轮 105 条指令，第 104 条输出甲星横坐标。每次输出直接读六个位置与六个速度。天象页由位置驱动三日投影。
- 三组未扰动的十二个状态量依次在第 129、62、88 步回到初值。对照开关将甲星初始横坐标最低位翻转，用另一整台旗阵机同时执行原程序。第一组初值由 174 变为 175。
- 当任一对星体在某轴相差至少 120 格，下一步位置预测落在 6 至 249 之外，或任一速度分量绝对值超过 121，会暂停以避免数值混叠或溢出。三组扰动分别在第 28、73、88 步停止。离散化、软化、字长与边界共同决定结果，不可用于真实天体预报。

## 引擎与影片

独立工程 `QinArray.uproject` 的入口地图为 `/Game/Qin/Maps/L_Tianshu`。地图检查找到 45 个项目演员、23 种静态网格绑定材质、112 项内容资产，检查时没有空材质槽。运行中动态生成其他角色、相机和实例阵列。编辑器静态视口只显示基础布景，请进入 Play 或运行打包版本。

`QinFilm.cpp`、`QinEpoch.cpp`、`QinRiver.cpp` 控制三段实时演出。为使镜头可读到运算结果、暂停与返回可恢复现场，调度以运行时 C++ 时钟为准。工程中没有单独的 Sequencer 剪辑资产。`QinWitness.cpp` 只编入开发版本，用同一套交互命令录制一组对照实算。

- 《万旗》用异或门的一位实测值把 12 变成 13，与 29 相加。50 排邻格规则 90 写出 332 个黑色方阵，最后一次接力返回 42。全片单镜。
- 《天枢》沿旗路分三次发送 13、29 和 42，末排与铜盘读数为 42。
- 《一位之差》执行到扰动机第 28 次输出，收到甲星横坐标 135。此时两组最大坐标差为 41。
- 三段正片及 1 加 0 的发令演示均从原生 3840 × 2160 画面按 96 次每秒取样，按 1、2、2、1 权重合并为 24 fps，再编码为 H.264、BT.709、AAC 双声道 48 kHz。1080p 版从相同取样生成。两份对照实录单独以 1080p、30 fps 记录，并保留引擎混音与未裁剪界面。

## 宣传片与剪辑工程

《天枢 · 万旗》长 80 秒。[分享版](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Trailer-1080p.mp4)与 [4K 版](../../Docs/Downloads.md#trailer)使用同一版剪辑。新录的八条白昼轨迹在 `Source/QinArray/QinOverture.cpp` 里。三人异或门、王台举手、阵纹与 42 的回读来自《万旗》原片，逐位加法取自《天枢》。部分镜头加快了速度。三日同天的画面用原推演场景重新录制。

[剪辑表](../Evidence/Film/Trailer_EDL.json)以 24 帧为一秒，包含入点，排除出点。工程包 `Trailer` 保存日夜两条无字母片、配乐、字幕和剪辑表。`Pipeline/Trailer` 内的 `valley.py` 合成配乐，`edit.py` 按帧剪辑并生成文字，`inspect_media.py` 检查编码、切点和声音同步。需要支持 libass 与 libx264 的 FFmpeg。

从恢复的 `QinArray` 运行下列命令即可重剪。更改剪辑时可在 `edit.py` 的 `edit` 列表修改帧区间，保留总长 1,920 帧。每次用新的输出目录。切点和前景旗帜检查针对交付版，重排后需相应调整。

```powershell
python .\Pipeline\Trailer\edit.py ..\Trailer D:\TS\TianShu ..\Trailer\NewCut 1080p
python .\Pipeline\Trailer\inspect_media.py ..\Trailer\NewCut 1080p
```

重拍时运行 `capture.py`，依次传入 Development 程序、目标目录、`survey` 或 `shoot` 或 `stars`。后两者的目标目录名分别是 `Day` 和 `Night`。用 `python .\Pipeline\Trailer\develop.py D:\TS\NewNegative Day Night` 在目标目录的上级目录合并采样。两条原始 BGRA 合计约 142.4 GiB，常规重剪可直接使用工程包中的母片。

## 从归档恢复

`TianShu_Windows.zip` 是完整可用包。源程序与美术分开保存。解压 Windows 版后，可在其中运行 `.\Tools\Verify.ps1` 按 `Integrity.sha256` 逐文件检查内容。它检查发行文件有无变化，不检验发布者身份，也不处理新建的个人资料。把 `TianShu_Source.zip` 解到空目录，例如 `D:\TS\Studio`。保持 `QinArray` 与 `QinEngine` 两目录同级。后者只收录基础旗手所需资料。把 `TianShu_Art.zip` 解到 `D:\TS`，得到 `D:\TS\Art`。源工程已有完整 Content，运行或改代码无需重新导入美术。

推荐先在新目录编译。Windows 版使用 UE 5.9 和 Visual Studio 2022 C++ x64 工具。用 `-Engine` 指定含 Binaries 和 Build 的 Engine 文件夹。未指定引擎时，脚本先在 Program Files 下查找，再查找用户目录下的 `Epic Games\UE_5.9\Engine`。以下命令从恢复后的 QinArray 目录执行。

```powershell
$env:QIN_BULK = 'D:\TS'
$env:QIN_ENGINE = "$HOME\Epic Games\UE_5.9\Engine"
.\Pipeline\Build.ps1 -Target Tests -Name Core01
.\Pipeline\Build.ps1 -Target Inventory -Name Inventory01
.\Pipeline\Build.ps1 -Target Shipping -Name Show01
.\Pipeline\Build.ps1 -Target Development -Name Capture01
```

脚本在 `QIN_BULK\Build` 下面各建新目录，重复构建请更换名字。`Console` 只编译命令行工具，`Editor` 只编译编辑器模块，`Inventory` 还会对现有地图执行只读检查。构建不会替换原交付目录。UE 项目自己的 Intermediate、Saved、Binaries 仍在工程旁生成，Epic 的公共缓存遵循本机原设置。

Python 复核建议使用 3.11 或更高版本。旗位复算、性能报表仅需标准库。命令行扩展测试需要 NumPy，音视频验证和合成另需 SciPy、FFmpeg、ffprobe。离线页面已生成，只有重建页面才需要 markdown-it-py。浏览器回归用 Playwright 与本机 Chrome，网页模型独立测试用 Node.js。Blender 脚本使用其自带 Python 和 NumPy。

```powershell
$player = "$env:QIN_BULK\Build\Show01\Package\Windows\QinArray.exe"
$dev = "$env:QIN_BULK\Build\Capture01\Package\Windows\QinArray.exe"
python .\Pipeline\QA\player.py $player show
python .\Pipeline\QA\player.py $player profile --samples 840
python .\Pipeline\witness.py --exe $dev
python .\Pipeline\render.py $dev River --sample
```

`show` 依次运行 `trial`、`order` 和 `sound`。`trial` 需要原样的 user.qin。以上实机检查在独立离屏进程中执行。`witness.py` 只采集程序自身的声音，生成两个单独的 40.4 秒实录和 CSV。正片脚本的 `--sample` 只测试开场一秒的渲染与双规格编码。去掉该参数可完整录制。片名参数为 `TianShu`、`Epoch` 或 `River`。

如需自选题完整录制，请先确认有足够空间，再用 `python .\Pipeline\render.py $dev River --operation sub --a 226 --b 173`。可追加 `--reverse` 改令，`--clean` 隐藏字幕。演算与录制检查保存在同一批次的 `Measurements`。若仅要复核网页参数和实机输出，用 `python .\Pipeline\QA\orders.py $player D:\TS\QA\Probe01`，指定未使用的输出目录。

**空间规划。** 请将 `QIN_BULK` 保持在大盘。完整的 80 秒四倍采样 BGRA 文件有 254,803,968,000 字节，约 237.3 GiB。脚本会额外留出 96 GiB 空间，逐部录制较稳妥。每次录制建立新目录，保留原始帧供复核。确认自己的 MP4、日志和解码报告后可清理该次 Frames 内的 BGRA。交付压缩包不含这些临时帧。

## 美术与复核文件

- `Art\Blender` 有王台、朝臣、山谷、铜盘、浑仪、宫阙、队列等分件。`Art\Exchange` 有 FBX 和几何元数据。`Art\Library` 收录原始材质和 HDRI。`Art\Sound` 含配乐、氛围和提示音原始 WAV。
- 仅在副本上重建。`Pipeline\Art\court.py` 从上述分件、同级 QinEngine 中的旗手和 TS_Court.qtf 重新生成母版。`inspect_reel.py` 检查视口与实例。`plates.py` 渲染指定机位。`Pipeline\UE` 是 UE 编辑器资产制作脚本，部分会重建专用资产或地图内指定演员。恢复现有工程无需执行这些脚本。
- `Pipeline\Art\score.py`、`counterpoint.py`、`river.py` 为音频合成源码。`Pipeline\QA\media.py` 逐帧解码，检查帧数、剪切位置、黑场、时基与立体声相关性。`Evidence\Film` 内的十份媒体报告和四段日志摘录对应交付影片。
- `Evidence\Player` 含 696 项检查和界面原图。`Order` 含 125 项发令检查、画面与读数。`Readings` 与 `Witness` 是逐门记录。`Core` 是 C++ 测试，`Sound` 是引擎混音测试，`Performance` 保存三组原始数据和视口。`level.json` 是编辑器场景清单。
- `Pipeline\Delivery\stage.py` 用于收集已有实验室输出，需要原始测试、镜头日志和素材目录。恢复交付网页时可直接以 Windows 包为底，解压到副本后执行 `python .\Pipeline\Delivery\publish.py D:\TS\TianShu`，不需要重录或新建实验室。
