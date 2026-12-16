"""Make a performance report from three unedited QinPerf CSV files and viewport metadata."""
import csv,json,math,os,sys,struct
from pathlib import Path

names=dict(zip('terrace flags bits cpu court flight relay crowd turns aisle orbits suns twins digits pixels adjacent hands handsClose'.split(),
               '王台发令 三人门 八位阵 竹简循环 观景 高速飞越 传令实验 阵列近景 频繁切台 低空穿行 三日推演 三日天象 双机对照 数字旗屏 位图旗屏 邻格演化 十五人全景 近景切门'.split()))
def check(test,s):
    if not test:raise ValueError(s)
def pct(values,fraction):
    i=fraction*(len(values)-1);l=math.floor(i)
    return round(values[l]+(i-l)*(values[math.ceil(i)]-values[l]),4)
def read(path,label,w,h,cap):
    info=dict(s.split('=',1)for s in path.with_suffix('.txt').read_text(encoding='utf-8-sig').splitlines() if '=' in s)
    for k,v in dict(Viewport=f'{w} x {h}',Offscreen=1,**{'r.ScreenPercentage':100,'r.DynamicRes.OperationMode':0,
                'r.VSync':0,'t.MaxFPS':cap,'r.AntiAliasingMethod':2}).items():
        check(info[k]==str(v),f'{k}={info[k]} ({v} expected)')
    proof=path.parent.parent/'Preview'/(path.name+'_viewport.png')
    if not proof.exists():proof=path.with_name(path.name+'_viewport.png')
    with proof.open('rb') as f:
        check(f.read(8)==b'\x89PNG\r\n\x1a\n','PNG signature')
        f.seek(16)
        check(struct.unpack('>II',f.read(8))==(w,h),'screenshot resolution')
    samples=int(info['Samples']);settle=int(info['Settle']);batch=samples+settle
    check(samples>=100 and settle>0,'short capture')
    groups=[];per=[]
    with path.with_suffix('.csv').open(encoding='utf-8-sig',newline='')as f:
        reader=csv.DictReader(f)
        check(reader.fieldnames=='scenario frame sample frame_ms gpu_ms ws_mb geometry_instances gm_ms rebuild_ms'.split(),'format')
        rows=list(reader)
    check(len(rows)==batch*len(names),'missing frames')
    for n,(key,cn)in enumerate(names.items()):
        group=rows[n*batch:(n+1)*batch]
        check(all(int(row['frame'])==i and row['scenario']==key and int(row['sample'])==int(i>=settle) for i,row in enumerate(group)),f'{key} invalid warmup or frame numbers')
        def get(column):
            values=sorted(float(r[column])for r in group if r['sample']=='1')
            check(len(values)==samples and min(values)>=0 and all(map(math.isfinite,values)),f'{column}')
            return values
        frames=get('frame_ms')
        check(frames[0]>0,'frame time')
        per.extend(frames)
        groups.append(dict(id=key,name=cn,count=samples,p50=pct(frames,.50),p95=pct(frames,.95),p99=pct(frames,.99),
            peak=frames[-1],over=sum(m>1000/30 for m in frames),gpu95=pct(get('gpu_ms'),.95),
            mode95=pct(get('gm_ms'),.95),build=max(get('rebuild_ms')),instances=int(max(get('geometry_instances'))),ws=max(get('ws_mb'))))
    return dict(label=label,stem=path.name,meta=info,groups=groups,n=len(per),overall95=pct(sorted(per),.95),
            worst95=max(g['p95'] for g in groups),peak=max(per),over=sum(m>1000/30 for m in per),
            ws=max(g['ws']for g in groups),maxInstances=max(g['instances'] for g in groups))
def make(root,prefix):
    runs=[read(root/(prefix+s),label,w,w*9//16,cap) for s,label,w,cap in (
        ('HD','1080p · 不限帧 · 无声',1920,0),('UHD','4K · 不限帧 · 无声',3840,0),('Cap','4K · 限 60 帧 · 引擎混音',3840,60))]
    check(len(set(x['meta']['Device'] for x in runs))==1,'device changed')
    meta=runs[0]['meta']
    content=['# 性能实测','',f"Windows 打包版 · {meta['Device']} · DX12 · TAA · 原生渲染比例 100% · 动态分辨率与垂直同步关闭。",
    '',f"每组先预热 {meta['Warm']} 帧。每个场景再跳过 {meta['Settle']} 帧，统计接下来 {meta['Samples']} 帧。共 {sum(r['n'] for r in runs):,} 帧。每种配置分别记录完整视口 PNG、设置和原始 CSV。",
    '',"帧时间以毫秒计，越低越好。P95 表示 95% 的帧用时不高于该值，采用相邻排序样本间的线性插值。最慢场景 P95 取各场景 P95 的最大值，单帧峰值取全部有效帧的最大值。超时列统计超过 1000 ÷ 30 毫秒的帧。",'',
    '| 配置 | 有效帧 | 总体 P95 | 最慢场景 P95 | 单帧峰值 | 超时帧 | 工作集峰值 MiB |',
    '|---|---:|---:|---:|---:|---:|---:|']
    for d in runs:
        content.append(f"| {d['label']} | {d['n']:,} | {d['overall95']:.2f} | {d['worst95']:.2f} | {d['peak']:.2f} | {d['over']} | {d['ws']:,.0f} |")
    content+=['','测试以独立进程离屏渲染，保留真实 GPU 提交。第三组启用确定性音频混音。数据不含显示器扫描、实体音频设备、冷启动和着色器首次编译。快速飞越和每 40 帧切换场景会触发近景实例重建。不限帧测试中存在长帧。建议先用默认 60 帧上限，遇到卡顿可改用 1080p。',
    '',"下表的 GPU 时间来自引擎 RHI 计数器，可能与主线程相差一帧。工作集每 60 帧采一次。实例列只统计近中景士兵组件。远景百人组由场地材质表示。峰值和分位数都只使用 sample=1 的行。"]
    for r in runs:
        content+=['','## '+r['label'],'',f"原始数据见 Evidence / Performance / {r['stem']}.csv 。",'',
         '| 线路 | P50 | P95 | P99 | 单帧峰值 | 超时 | GPU P95 | 近中景实例峰值 |',
         '|---|---:|---:|---:|---:|---:|---:|---:|']
        for g in r['groups']:
            content.append(f"| {g['name']} | {g['p50']:.2f} | {g['p95']:.2f} | {g['p99']:.2f} | {g['peak']:.2f} | {g['over']} | {g['gpu95']:.2f} | {g['instances']:,} |")
        print(r['label'],r['n'],r['overall95'],r['worst95'],r['peak'],r['over'],r['ws'],r['maxInstances'],[g['id']for g in r['groups']if g['p95']==r['worst95'] or g['peak']==r['peak']])
    (root/'performance.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2),encoding='utf8')
    (root/'Performance.md').write_text('\n'.join(content)+'\n',encoding='utf8')
if __name__=='__main__':
    root=Path(sys.argv[1])if len(sys.argv)>1 else Path(os.environ.get('QIN_BULK','D:/QinForge'))/'Work/Measurements'
    make(root,sys.argv[2] if len(sys.argv)>2 else ('check' if (root/'checkHD.csv').exists() else 'metal'))
