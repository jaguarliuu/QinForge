fullcam=camera('06 • Full signals',(164,-593,158),(7,-40,131),88)
frontal=camera('07 • Front view',(0,-605,137),(5,-40,130),88)
upper=camera('08 • Face',(28,-146,158),(0,-3,150),87)
hero=camera('09 • Standard',(155,-519,132),(8,-30,129),86)
for f in (1,73,136):
    if mode=='layout':
        s.frame_set(f)
        render(fullcam,'gesture'+str(f),784,1024,10)
if mode=='layout':
    s.frame_set(136)
    render(camera('10 • Shoulder',(-123,-96,185),(-18,-5,142),75,70),'guard',770,708)
    s.frame_set(73)
    render(camera('11 • Holding',(56,-168,122),(26,-51,156),71,57),'hold',768,700)
    render(camera('12 • Side',(146,104,212),(14,-13,139),85,70),'lift',768,690)
    s.frame_set(1)
    render(detail,'breast',800,930,14)
    vs=[(len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons),o.name) for o in CHAR.all_objects if o.type=='MESH']
    print('Unsubdivided',sum(v[0] for v in vs),sum(v[1] for v in vs),sorted(vs,reverse=True)[:17])
if mode=='validate':include('validation')
if mode in ('draft','final','movie','export'):include('studio')
