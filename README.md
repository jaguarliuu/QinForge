# 天枢 · QinForge

**在六公里见方的平原上，让三千万个旗位算出 1 + 0。**

[下载 Windows 版 · 648 MB](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Windows-x64.zip)　·　[看 80 秒宣传片《万旗》](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Trailer-1080p.mp4)　·　[完整发行包与校验值](https://github.com/jaguarliuu/QinForge/releases/tag/v1.2.0)

![从王台俯瞰人列计算机](Docs/Cover.jpg)

灵感来自刘慈欣《三体》中的人列计算机。黑旗表示 1，白旗表示 0。三名旗手组成一道逻辑门，五道门完成一位加法。你可以走近看旗手的动作，改动一面旗，再到五十排外检查收到的数字。

## 克隆后直接体验

在 PowerShell 中进入准备存放工程的目录。建议用空间充足的 SSD 和较短的路径，例如 `D:\Projects`。工程地图、112 项 UE 内容资产、字体、程序和声音均在 Git 中。**无需 Git LFS、子模块或手动导入模型。**

```powershell
git clone https://github.com/jaguarliuu/QinForge.git
cd QinForge
```

| 想做什么 | 在仓库根目录运行 | 需要什么 |
| --- | --- | --- |
| 先算一道题 | `Invoke-Item .\Demo\index.html` | 现代浏览器，克隆后可离线运行 |
| 进入三维世界 | `.\Play.cmd` | Windows x64、DX12，首次下载约 648 MB |
| 自己修改、编译 | [从源码构建](#从源码构建) | Visual Studio 2022，三维版另需 UE 5.9 |
| 看 4K 影片、打开 Blender 母版 | [安装展厅与创作素材](Docs/Downloads.md) | 按用途选择分包 |

**只想试玩也可以直接下载** [Windows ZIP](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Windows-x64.zip)，把整个 `QinForge` 文件夹解压到可写目录，双击里面的 `Play.cmd`。不需要安装 UE、Blender 或 Python。若提示缺少 `VCRUNTIME140` 或 `MSVCP140`，请安装 [Microsoft Visual C++ x64 运行库](https://aka.ms/vs/17/release/vc_redist.x64.exe)。

仓库里的 `Play.cmd` 使用 Windows PowerShell 下载并校验固定版本。再次启动可离线运行。用户数据在 `Runtime\v1.2.0\QinForge\User`。要测试自己改过的 C++，请运行下方构建出的 exe。浏览器版可在本机直接打开 [Demo/index.html](Demo/index.html)，GitHub 文件页只显示源码。

## 第一次发令

1. 进入王台按 **Y**。用 80 秒看三名旗手读入最低位，阵纹铺开，北端收到 `00000001`。按空格暂停，按 `Esc` 提前返回。
2. 再按 **Y**，在开场约 7.7 秒内按一次 **I**。第一项输入从 1 变为 0，观察答案也随之变为 0。
3. 回到王台，按 **3** 再按 **P**。十五名旗手逐位计算 `13 + 29`，经过 40 次读旗得到 **42**。空格暂停，`N` 单步，`C` 看近景。
4. 按 **4** 再按 **E** 打开书案，写入下面四行，`Ctrl + Enter` 运行。把第二行改为 `ADDI 1`，再看末排从 1 变为 2。

```text
LDI 1
ADDI 0
OUT
HLT
```

[完整操作指南](QinArray/Manual/UserGuide.md) · [指令表与示例](QinArray/Manual/Assembly.md) · [性能实测](QinArray/Manual/Performance.md)

## 从源码构建

以下命令均在 **仓库根目录** 用 PowerShell 执行。已验证的环境是 Windows x64、Visual Studio 2022、MSVC v143（14.44）、Windows SDK 10.0.26100.0 和 Unreal Engine 5.9。在 Visual Studio Installer 中安装“使用 C++ 的桌面开发”，编译三维版时再安装“使用 C++ 的游戏开发”。`Build.ps1` 可自动寻找 VS，也可以使用 VS 的 x64 Developer PowerShell。

### 只编译计算机

这一步使用 C++20，独立于 UE 和 Blender。第一条算式末行应出现 `OUT=1`、`received=1` 和 `faults=0`。示例程序用反复加法计算 7 × 9，最后输出 63。

```powershell
.\QinArray\Pipeline\Build.ps1 -Target Console -Name Cli01
.\Out\Build\Cli01\TianShuCLI.exe calc add 1 0
.\Out\Build\Cli01\TianShuCLI.exe exec .\QinArray\Content\Programs\user.qin
```

### 编译 Windows 三维版

把 `QIN_ENGINE` 改为本机包含 `Binaries` 和 `Build` 的 **Engine 子目录**。脚本先编译编辑器模块，再烘焙 `/Game/Qin/Maps/L_Tianshu` 并打包。第一次编译和着色器准备耗时较长。无须下载任何 Release 分包。

```powershell
$env:QIN_ENGINE = 'C:\Program Files\Epic Games\UE_5.9\Engine'
.\QinArray\Pipeline\Build.ps1 -Target Shipping -Name Game01
.\Out\Build\Game01\Package\Windows\QinArray.exe
```

如果希望在编辑器里改场景，在同一窗口执行以下命令。加载地图后点击“播放”。

```powershell
.\QinArray\Pipeline\Build.ps1 -Target Editor -Name Editor01
& "$env:QIN_ENGINE\Binaries\Win64\UnrealEditor.exe" "$PWD\QinArray\QinArray.uproject"
```

`-Target Development` 用于调试和录制。`-Engine` 可以覆盖环境变量。构建默认输出到 `Out\Build\<名称>`。再次构建请换一个 `-Name`，或省略该选项自动按时间命名。可用 `-Bulk D:\QinBuild` 或设置 `$env:QIN_BULK` 指向大盘，随后将示例中的 `.\Out` 替换为该路径。UE 自己的 `Binaries`、`Intermediate` 和 `Saved` 会在工程旁生成，引擎的共享缓存遵循本机设置。

### 验证结果

1. **计算核心**。安装 Python 3.11 或更高版本，确认 `python` 在 PATH 中。NumPy 用于独立解码和比对 Blender 轨迹。运行九组 C++ 测试和命令行集成测试。

```powershell
python -m pip install numpy
.\QinArray\Pipeline\Build.ps1 -Target Tests -Name Core01
```

2. **地图与实机**。保留上面的 `QIN_ENGINE` 设置，先完成 `Game01` 构建。以下测试会启动离屏渲染，需要可用的 GPU。每次测试都要指定新的输出目录。

```powershell
.\QinArray\Pipeline\Build.ps1 -Target Inventory -Name Map01
$player = '.\Out\Build\Game01\Package\Windows\QinArray.exe'
python .\QinArray\Pipeline\QA\player.py $player trial --output .\Out\Trial01
python .\QinArray\Pipeline\QA\player.py $player order --output .\Out\Order01
```

v1.2.0 的核对基准为 112 项资产、696 项交互检查、12 份逐门读旗记录和 125 项发令检查。首次运行请保留原始 `user.qin`。详见[构建与制作说明](QinArray/README.md)。

## 三千万面旗如何运行

[计算核心](QinArray/Source/QinArray/Computer)把全阵划为 60 × 50 个方阵，每阵一万个逻辑旗位。远景按百人组显示，近景按机位部署士兵实例。三千万指参与模拟的旗位数，屏幕上只为近景保留精细角色。十五人实算会等旗布根骨稳定才读数，所以一次反举能改变之后的进位与结果。

- [UE 场景与控制](QinArray/Source/QinArray)负责镜头、动画、声音、读旗和交互。[程序示例](QinArray/Manual/Examples)可在书案或命令行运行。
- [浏览器阵图](Demo/index.html)提供九种八位运算、逐拍回放和 QTF 轨迹导出。完整展厅另有 CSV 验算器和同步对照影片。
- [旗手制作](QinEngine/00_Documentation/CH_SOL_001/README.md)、[Blender 脚本](QinArray/Pipeline/Art)和[宣传片剪辑](QinArray/Pipeline/Trailer)随源码提供。母版、原始纹理、母片和成片可按需[下载](Docs/Downloads.md)。

项目中的人物、造型、场景和镜头为独立创作。详见[创作与来源](QinArray/Manual/Credits.md)及[第三方许可](QinArray/Licenses)。使用 Unreal Engine 需遵循 Epic 的许可条款。
