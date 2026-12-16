# 分包下载与离线使用

[返回构建指南](../README.md) · [v1.2.0 全部附件](https://github.com/jaguarliuu/QinForge/releases/tag/v1.2.0) · [SHA-256 校验值](../Tools/Release.sha256)

在克隆后的仓库根目录执行。选择一行即可，已有文件会复用。以下大小按十进制估算，磁盘用量包括 ZIP 缓存和解压文件，另请预留克隆、个人存档与构建所需空间。

| 选项 | 内容 | 下载量 | 占用约 |
| --- | --- | ---: | ---: |
| `Game` | Windows 三维版、CLI 和程序示例 | 648 MB | 1.5 GB |
| `Gallery` | Game、离线展厅、五部影片的两种分辨率、Blender 母版、测量记录 | 4.34 GB | 8.9 GB |
| `Studio` | 美术源文件、旗手导出和宣传片剪辑素材 | 1.99 GB | 4.1 GB |
| `All` | Gallery 和 Studio 全部内容 | 6.34 GB | 13 GB |

```powershell
.\Tools\Get-QinForge.ps1 -Set Game
.\Tools\Get-QinForge.ps1 -Set Gallery
.\Tools\Get-QinForge.ps1 -Set Studio
.\Tools\Get-QinForge.ps1 -Set All
```

## 试玩版

运行 `.\Play.cmd` 会自动完成 `Game` 安装并启动游戏。手动安装时可下载 [QinForge-Windows-x64.zip](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Windows-x64.zip) 并解开整个文件夹。`QinForge\Windows\NOTICES.txt` 是 Windows 包附带的组件声明。

## 离线展厅

运行 `-Set Gallery` 后，在仓库根目录执行以下命令。也可以在资源管理器打开 `Runtime\v1.2.0\QinForge\index.html`。使用本机 Edge 或 Chrome 即可。

```powershell
$gallery = '.\Runtime\v1.2.0\QinForge'
Invoke-Item "$gallery\index.html"
& "$gallery\Tools\Verify.ps1"
```

| 想找的内容 | 在展厅内打开 |
| --- | --- |
| 放映厅、1080p 和 4K 切换 | `index.html` |
| <a id="order"></a>1 + 0 实算演示 | `Film\Order\River_1080p.mp4` 或 `Film\Order\River_UHD.mp4` |
| <a id="trailer"></a>《天枢 · 万旗》宣传片 | `Film\TianShu_Trailer_UHD.mp4` 或[单独下载 1080p](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Trailer-1080p.mp4) |
| <a id="witness"></a>一旗之差，按帧对比、读取 CSV | `witness.html` |
| 自选题阵图 | `array.html` |
| <a id="cameras"></a>Blender 十个机位 | `gallery.html` 和 `Blender\TS_Court.blend` |
| 操作、制作、指令和性能手册 | `manual.html` |

手动还原展厅时，将 [Windows 版](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Windows-x64.zip)、[展厅本体](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Gallery.zip)、[4K 影片 A](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Film-4K-A.zip) 和 [4K 影片 B](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Film-4K-B.zip) 解压到同一个空目录。四个独立 ZIP 共用同一层 `QinForge` 目录，合并后 `index.html` 和 `Play.cmd` 应在同一级。要分享还原后的离线展厅，可整体复制此文件夹，并保留其中的来源说明。

如果从 Windows PowerShell 5.1 的新进程调用发行包内的工具，请为 `powershell.exe -File` 明确提供路径。校验脚本追加 `-Root .`，换卷脚本追加 `-Master .\Blender\TS_Court.blend`，两者都从展厅目录执行。直接在 PowerShell 窗口中运行上面的命令时无需追加参数。

## 创作素材

`-Set Studio` 将 [TianShu_Art.zip](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/TianShu_Art.zip) 和 [QinForge-Studio.zip](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/QinForge-Studio.zip) 解到仓库根目录。手动下载时同样操作，保持以下目录与 `QinArray` 同级。

- `Art\Blender\TS_Court.blend` 是完整母版，使用 Blender 5.2.1 LTS 制作，材质已打包。`Art\Exchange`、`Art\Library`、`Art\Sound` 分别保存交换文件、原始材质和音频。
- `QinEngine\03_Exports\CH_SOL_001\CH_SOL_001_Game.blend` 是旗手源文件。旁边还有 FBX、纹理和动作。
- `Trailer` 包含日夜母片、配乐、字幕和剪辑表。宣传片还引用两段 4K 成片，重剪时使用 `-Set All`。见[制作说明](../QinArray/README.md)。

这些目录默认不纳入 Git。建议把编辑中的文件另存到独立工作目录，避免更新时与原版校验冲突。

## 下载中断或无法启动

- 下载脚本用 `curl.exe` 时支持续传，网络中断后重新执行同一命令。系统没有 curl 时使用 PowerShell 下载。无法连接 GitHub Releases 时，可在联网电脑下载 ZIP，保留文件名，拷贝到本机后执行 `.\Tools\Get-QinForge.ps1 -Set Gallery -Cache 'D:\Packages'`。按实际需要更换选项。
- 默认缓存位于 `Out\Packages\v1.2.0`。脚本按 [压缩包摘要](../Tools/Release.sha256) 和 [逐文件摘要](../Tools/Files.sha256) 检查内容。如果提示 `SHA256 mismatch`，先备份并移走提示路径的异常文件，再重试。完整安装后可移走 ZIP 以节省空间。
- 若电脑的执行策略禁止本地 PowerShell 脚本，可按上面的手动步骤解压，直接运行 `Windows\QinArray.exe`。若要保存在同目录的 `User` 下，请使用解压包里的 `Play.cmd`。
- 如果只想手动校验 ZIP，可在下载目录执行 `Get-FileHash .\QinForge-Windows-x64.zip -Algorithm SHA256`，对照[发布清单](https://github.com/jaguarliuu/QinForge/releases/download/v1.2.0/SHA256SUMS.txt)。摘要用于检查文件是否与版本一致。
