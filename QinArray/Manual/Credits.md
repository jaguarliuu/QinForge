# 创作与来源

灵感来自刘慈欣《三体》中有关人列计算机的章节。[第十七章的文字描述](https://www.99csw.com/book/576/18074.htm)给了场景三个尺度。一面旗以黑白表示 1 和 0。三人相互看旗就能组成一道门。拉远到六公里见方的平原，三千万人站成了一台机器。

《天枢》沿着这三个尺度重新设计了一次发令。王台上是戴冕的虚构发令者，以背影和动作示令。地形、建筑、仪器、阵列分工、指令集、镜头、乐曲和声响均为本项目创作。三日模型、票决方法和八位机器属于本次实现的设计。影片没有使用改编影视作品的镜头、演员肖像、配乐或人物模型。

## 旗手与基础人体

旗手以工程内的生成式概念图 C04 为造型参考。头部与手部基于人体数据重新塑形，皮肤另有生成式辅助绘制的面部色彩层。发冠、甲片、层衣、履、旗杆与旗布为三维建模。视线、转头、手臂、旗布由骨骼动画驱动。制作过程与原始清单随源程序保存在 `QinEngine` 内。

- [MakeHuman Community / MPFB2](https://github.com/makehumancommunity/mpfb2/tree/0bf1118c5918b60c6f86c7ad7f05fa3cf1012613/src/mpfb/data) 提供 hm08 基础网格、形体目标和标准权重。附[原始许可说明](../Licenses/Character/MPFB-LICENSE.md)与[资产 CC0 1.0 文本](../Licenses/Character/LICENSE.ASSETS.md)。
- [MakeHuman 系统资产](https://static.makehumancommunity.org/assets/assetpacks.html)提供眼球网格、定位、棕色虹膜及基础肤色。Copyright © 2020 Data Collection AB、Joel Palmius、Jonas Hauquier。见[来源及校验值](../Licenses/Character/credits.json)与[基础材质](../Licenses/Character/middleage_asian_male.mhmat)。

## 材质与天空

下列材料来自 [Poly Haven](https://polyhaven.com/license) 的 CC0 资产库。各分辨率的来源、作者与文件校验值收录于 `Licenses\PolyHaven`。点击名称可访问信息页。

| 资产 | 作者 | 用途 |
| --- | --- | --- |
| [Dirt Floor](https://polyhaven.com/a/dirt_floor) | eye-candy.xyz | 土地 |
| [Aerial Sand](https://polyhaven.com/a/aerial_sand) | Rob Tuytel | 远地 |
| [Old Sandstone 02](https://polyhaven.com/a/old_sandstone_02) | Dimitrios Savva | 台基 |
| [Rock Face 03](https://polyhaven.com/a/rock_face_03) | Dario Barresi、Rico Cilliers | 岩壁 |
| [Clay Plaster](https://polyhaven.com/a/clay_plaster) | Amal Kumar | 墙面 |
| [Rough Wood](https://polyhaven.com/a/rough_wood) | Rob Tuytel | 木作 |
| [Rusty Metal 03](https://polyhaven.com/a/rusty_metal_03) | Amal Kumar | 金属表面 |
| [Quatrefoil Jacquard Fabric](https://polyhaven.com/a/quatrefoil_jacquard_fabric) | colormass、Rico Cilliers | 织物 |
| [Kloppenheim 06 Pure Sky](https://polyhaven.com/a/kloppenheim_06_puresky) | Greg Zaal、Jarod Guest | 环境光与天空 |
| [Qwantani Sunset Pure Sky](https://polyhaven.com/a/qwantani_sunset_puresky) | Greg Zaal、Jarod Guest | 美术库备选 |
| [Wasteland Clouds Pure Sky](https://polyhaven.com/a/wasteland_clouds_puresky) | Sergej Majboroda、Jarod Guest | 美术库备选 |

## 字体与工具

页面与引擎界面使用[霞鹜文楷](https://github.com/lxgw/LxgwWenKai)。Copyright 2021–2026 LXGW，Copyright 2020 The Klee Project Authors。[SIL Open Font License 1.1 全文](../Licenses/OFL.txt)随交付包保留。

建模及渲染使用 Blender 与 Cycles。三维交互与实时影片使用 Unreal Engine 5.9。[Windows 版组件声明](../../Docs/Downloads.md#试玩版)由引擎打包生成。声音由 Python 合成，引擎负责实时混音，影片使用 FFmpeg 编码。上面列出的第三方素材声明分别对应各自的文件。

页面打开后可断网使用。仅当主动点击本卷的外部来源链接时，浏览器才会访问相应网站。
