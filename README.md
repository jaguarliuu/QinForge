# 天枢 · QinForge

![天枢人列计算机](Docs/Cover.jpg)

一台运行在六公里方阵里的八位计算机。克隆后可打开 [Demo/index.html](Demo/index.html) 在浏览器中试算。进入 UE 版后，王台按 **Y** 演算 1 + 0，按 **3** 和 **P** 看十五名旗手完成 13 + 29。

## 构建

完整地图、模型、音频、字体与运行时数据随 Git 提交。使用 Windows x64、Visual Studio 2022 的桌面 C++ 和游戏 C++ 工作负载、Windows SDK 与 UE 5.9。用 PowerShell 在仓库根目录运行，按安装位置调整 `-Engine`。

```powershell
git clone https://github.com/jaguarliuu/QinForge.git
cd QinForge
.\QinArray\Pipeline\Build.ps1 -Target Shipping -Engine 'C:\Program Files\Epic Games\UE_5.9\Engine' -Name Game01
.\Out\Build\Game01\Package\Windows\QinArray.exe
```

只算数时可以省去 UE。使用同一套 C++ 逻辑的命令行工具。

```powershell
.\QinArray\Pipeline\Build.ps1 -Target Console -Name Cli01
.\Out\Build\Cli01\TianShuCLI.exe calc add 13 29
```

每次构建请换一个名称，或省略 `-Name`。可用 `-Bulk` 指定输出目录。详见[操作指南](QinArray/Manual/UserGuide.md)、[指令表](QinArray/Manual/Assembly.md)与[创作来源](QinArray/Manual/Credits.md)。
