# 基础旗手

这个目录保存《天枢》使用的单人基础资产、生成脚本与来源。它是原有角色工程的摘选，旧版独立转台、旧版项目和录屏未收录。运行完整场景请使用同级的 `QinArray` 工程。

- 来源见 [Sources.md](../../QinEngine/00_Documentation/CH_SOL_001/Sources.md)。造型参考保存在 [C04.png](../../QinEngine/01_ConceptArt/C04.png)。
- 可编辑基础文件为 [CH_SOL_001_Game.blend](../../Docs/Downloads.md#创作素材)。姿态与动画交换文件在同级 `SK_SOL_001.fbx` 和 `Commands` 目录，纹理在 `Textures`。
- 早期转台用黑 0 白 1。《天枢》读位默认为黑 1 白 0。模型始终用自己的左手举黑旗、右手举白旗。天枢中的 `F` 可反转近景编码，交付的全阵和 Blender 大阵固定使用黑 1 白 0。
- `02_Blender/Scripts/Flagbearer` 保存原建模脚本及局部基础数据，包含面向原角色工程的独立导出和验证工具。恢复天枢只需保留现有导出文件，不依赖重新运行旧工程。
