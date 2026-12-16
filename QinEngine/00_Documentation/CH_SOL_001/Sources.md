# 旗手 001 · 素材说明

[返回角色说明](README.md)

## 角色设计

[项目内的 C04](../../01_ConceptArt/C04.png) 为生成式概念设计。角色从该造型目标发展而来，使用可编辑三维模型、材质、骨骼和相机完成展示。人物无现实公众人物原型。没有提取或复用影视镜头、游戏模型、影视动作数据。

- 人体数据取头颈、眼球和手。头部使用年龄与脸型目标混合，额外调整眼周、颧骨、下颌、口鼻和颈部。手依据标准手指权重转成握旗姿态，并将形体固化为网格。预处理逻辑见 [anatomy.py](../../02_Blender/Scripts/Flagbearer/anatomy.py)。
- 面部附加的色彩层 [portrait.png](../../02_Blender/Scripts/Flagbearer/Data/portrait.png) 来自本角色正交渲染和概念参考的生成式纹理辅助制作，经专用 UV 和顶点遮罩混入皮肤材质。眨眼、视线、转头和肢体动作为骨骼驱动。皮肤与眼睛基础纹理来源见下。
- 发冠、偏髻、髭须、绑带、甲片、系绳、各层服装、履、旗杆和旗布由项目中的建模脚本建立。材质磨损、织纹、杆身和饰边在 Blender 中构建。表演动作与九段同步循环用本项目骨骼和曲线制作。UE 材质使用 Blender 烘焙的图集。
- 视频一为 Blender Cycles 渲染，视频二为独立版 UE5 转台逐帧捕获。两者均为实际三维动画，视频编码由 FFmpeg 完成，无配乐。

## 基础数据及署名

1. [MakeHuman Community / MPFB2](https://github.com/makehumancommunity/mpfb2/tree/0bf1118c5918b60c6f86c7ad7f05fa3cf1012613/src/mpfb/data) 提供 hm08 基础网格、形体目标与标准权重。本项目使用其资产数据。项目 [许可说明 C、D 节](https://github.com/makehumancommunity/mpfb2/blob/0bf1118c5918b60c6f86c7ad7f05fa3cf1012613/LICENSE.md) 区分程序与资产，并标明资产采用 CC0 1.0。附 [原说明](MPFB-LICENSE.md) 和 [CC0 文本](LICENSE.ASSETS.md)。
2. [MakeHuman 官方素材包](https://static.makehumancommunity.org/assets/assetpacks.html) 的 [系统 CC0 包](https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip) 提供 high-poly 眼球网格和定位、brown_eye.png、middleage_asian_male 基础肤色。原 [材质文件](middleage_asian_male.mhmat) 与眼球描述文件头部注明于 2020 年 9 月发布为 CC0。原署名为 Copyright © 2020 Data Collection AB、Joel Palmius、Jonas Hauquier。
3. [来源清单](credits.json) 留有上游版本、文件路径及校验值。其中也列出预处理时取得但未用于最终形体的辅助文件。脚本生成所需的头、手、眼部局部网格数据已保存在 Data 中。
4. 制作工具包括 Blender 5.2.1 LTS、Unreal Engine 5.9、xatlas 0.0.11、Khronos glTF Validator 与 FFmpeg。相关工具及引擎使用各自的许可。独立运行包保留引擎生成的 NOTICES.txt。本页对 CC0 的说明限于列明的基础资产。

