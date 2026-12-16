"""Generate the offline array-only entry point from the same UI as the full edition."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
site=root/'QinArray/Pipeline/Delivery/Site'
frame=(site/'frame.html').read_text(encoding='utf-8-sig')
page=(site/'array.html').read_text(encoding='utf-8-sig')
path='../QinArray/Pipeline/Delivery/Site/'
frame=frame.split('<nav aria-label=')[0].replace('天枢 · 放映厅','天枢 · 旗阵实验室')
frame=frame.replace('@@TITLE@@','阵图').replace('@@ID@@','array')
frame=frame.replace('@@STYLE@@','<link rel="stylesheet" href="Showcase/array.css">')
frame=frame.replace('@@SCRIPT@@','<script defer src="reel.js"></script>\n'+'\n'.join(
    f'<script defer src="Showcase/{s}.js"></script>' for s in ['tape-reader','order-reader','array']))
frame+='''<nav aria-label="项目"><a href="../README.md">构建指南</a>
<a href="https://github.com/jaguarliuu/QinForge/releases" target="_blank" rel="noopener">Windows 版 ↗</a></nav>
</header>\n'''
page=re.sub('<div class="foot">.*?</div>','<div class="foot"><a href="../QinArray/Manual/Assembly.md">指令集与示例</a><a href="https://github.com/jaguarliuu/QinForge">QinForge ↗</a></div>',page)
page=page.replace('Film/Order/River_1080p.mp4','https://github.com/jaguarliuu/QinForge/releases').replace('看 1 ＋ 0 演示','获取 Windows 版')
body=(frame+page).replace('Showcase/',path)
body=body.replace('</head>',"""<style>@font-face{font-family:Wenkai;src:url('../QinArray/Content/Qin/Fonts/LXGWWenKai-Regular.ttf') format('truetype');font-display:swap}</style></head>""")
body+='<noscript>请在启用 JavaScript 的浏览器中打开。</noscript>\n</body>\n</html>\n'
(root/'Demo/index.html').write_text(body,encoding='utf8',newline='\n')
