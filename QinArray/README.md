# 天枢工程与制作说明

如果通过 Git 获取源码，先看[仓库首页](../README.md)和[素材分包说明](../Docs/Downloads.md)。本目录也可作为独立的 UE C++ 工程使用。保留 `QinArray` 文件夹名称，地图检查脚本会核对它。

## 从 QinArray 目录构建

以下构建命令从包含 `QinArray.uproject` 的目录执行。Windows x64 下使用 Visual Studio 2022 的 MSVC v143、Windows SDK 和 UE 5.9。先设置引擎路径，根据需要选择目标。

```powershell
$env:QIN_ENGINE = 'C:\Program Files\Epic Games\UE_5.9\Engine'
.\Pipeline\Build.ps1 -Target Console -Name Cli01
.\Pipeline\Build.ps1 -Target Shipping -Name Game01
..\Out\Build\Game01\Package\Windows\QinArray.exe
```

默认输出目录是上一级的 `Out`。若指定 `-Bulk` 或已设置 `QIN_BULK`，打开对应目录中的 `Build\Game01\Package\Windows`。每次构建会新建工作目录，省略 `-Name` 可自动命名。

| 目标 | 内容 |
| --- | --- |
| `Console` | 只编译命令行程序，试算 `13 + 29`。 |
| `Tests` | 加上九组 C++ 测试与 CLI 集成测试。请准备 Python 3.11+ 和 NumPy。 |
| `Editor` | 编译编辑器模块。打开 `QinArray.uproject` 后，进入播放模式查看动态生成的旗阵。 |
| `Inventory` | 读取地图演员、网格与材质绑定，结果写入工作区的 `Work\Measurements`。 |
| `Development` | 打包可用于调试和影片录制的 Windows 程序。 |
| `Shipping` | 构建发行版并打包。运行时请保留完整的 `Windows` 目录。 |

## 从实机到 Blender

[游览与实算](Manual/UserGuide.md) · [编写竹简](Manual/Assembly.md) · [制作手册](Manual/Production.md) · [性能报告](Manual/Performance.md) · [素材来源](Manual/Credits.md)

手册沿用完整离线发行版的目录约定。Git 版的“交付目录”对应 `-Set Gallery` 安装后的 `Runtime\v1.2.0\QinForge`。手册“从归档恢复”一节用于旧式离线总包。在 Git 工作区使用上面的编译命令和分包下载工具即可。

1. 从仓库根目录安装 `Gallery`，进入 `Runtime\v1.2.0\QinForge`。在 `array.html` 中试算并导出 .qtf 文件，或直接执行 `.\Tools\TianShuCLI.exe blender .\new.qtf add 1 0`。
2. 安装 Blender 5.2.1 LTS。在交付目录执行 `.\Tools\MakeReel.ps1 -Tape .\new.qtf -Blender 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'`。按安装位置调整路径。脚本会复算输入，在 `User\Reels` 中生成并验证新场景。
3. 若要修改分件，安装 `Studio`。建模脚本按 `$env:QIN_BULK` 查找 `Art`，建议将素材复制到独立工作目录后再运行脚本，并将这个变量设为包含 `Art` 的目录。少数制作脚本会重建同名资产，运行现有地图无需操作它们。

## 重新剪辑《万旗》

安装 `All`，准备带有 libass 与 libx264 的 FFmpeg 和 ffprobe，加入 PATH。以下命令从 **仓库根目录** 运行，先复制素材，避免字幕和剪辑表覆盖原件。选用新建的输出目录。剪辑脚本按帧引用日夜母片和展厅的 4K 影片。复核工具需要 Python 3.11+、NumPy 和 SciPy。

```powershell
python -m pip install numpy scipy
New-Item -ItemType Directory -Path .\Out\Cut01
Copy-Item -Path .\Trailer\* -Destination .\Out\Cut01
python .\QinArray\Pipeline\Trailer\edit.py .\Out\Cut01 .\Runtime\v1.2.0\QinForge .\Out\Cut01\Video 1080p
python .\QinArray\Pipeline\Trailer\inspect_media.py .\Out\Cut01\Video 1080p
```

如果需要 4K，请把两条 Python 命令末尾的 `1080p` 都换成 `UHD`。重剪可以直接使用安装好的录像。重新录制会产生大量未压缩帧，空间预算和复核方法见[制作手册](Manual/Production.md)。
