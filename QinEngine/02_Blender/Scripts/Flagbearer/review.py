group('99 • Rig')
ground=Mesh('Stone plinth','Ash',None)
ground.tube([(0,0,-4),(0,0,-.2),(0,0,-.02)],135,96)
floor=ground.finish(smooth_faces=False,c=STAGE)
front=camera('01 • Standing',(0,-450,93),(0,-3,93),72,147)
three=camera('02 • Tailoring',(190,-350,145),(0,-4,93),83)
back=camera('03 • Back',(-170,395,126),(0,-1,93),91)
detail=camera('04 • Chest',(31,-180,141),(0,-3,132),93)
feet=camera('05 • Puttees',(78,-164,28),(0,-3,32),85)
if mode in ('tailor','dress'):
    for cam,n,w,h in [(front,'uniform',790,1080),(three,'turn',748,920),(back,'back',700,910),(detail,'chest',900,940),(feet,'feet',850,740)]:
        render(cam,n,w,h,10)
if mode=='motion':
    mast=camera('06 • Gesture',(85,-544,149),(0,-37,128),81)
    left=camera('07 • Profile',(420,-266,170),(0,-48,128),70)
    up=camera('08 • Sky',(50,-144,560),(0,-32,115),72,235)
    for step in (1,56,73,110,135,185):
        s.frame_set(step)
        render(mast,'pose'+str(step),640,860,6)
    for step in (1,135):
        s.frame_set(step);render(left,'left'+str(step),690,780,6)
        render(up,'sky'+str(step),640,660,6)
if mode=='joint':
    include('intersect')
    for j,(frameID,position,target,w) in enumerate([(136,(-96,-177,157),(-14,-13,138),66),(136,(-166,42,187),(-18,-13,139),64),(72,(94,-179,127),(17,-9,136),71),(72,(125,89,212),(14,-13,139),67),(1,(30,-177,152),(0,0,136),70),(54,(79,-147,151),(16,-4,136),73)]):
        s.frame_set(frameID)
        render(camera('Check'+str(j),position,target,85,w),'joint'+str(j),690,620,8)
if mode=='overlap':include('intersect')
if mode in ('layout','final','export','validate','movie','draft'):
    include('deliver')
if mode=='blink':
    for fr in [1,14,19,21,32]:
        s.frame_set(fr)
        render(camera('Look '+str(fr),(2,-99,163),(0,-7,163),78,18),'look'+str(fr),688,360,13)
