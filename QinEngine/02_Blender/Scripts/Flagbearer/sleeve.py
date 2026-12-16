group('05 • Sleeves & hands')
for d,side in sides:
    A,B,W,O=armcoords(d)
    handbone='hand_'+side;upper='upperarm_'+side;lower='forearm_'+side
    cap=Mesh('Sleeve | shoulder gusset '+side,'Charcoal',lambda p,t,j:blend('clavicle_'+side,upper,smooth((p[0]*d-15.8)/6)))
    cap.oval(A-V((d*1.34,0,1.76)),(6.62,6.78,6.41),24,15)
    cap.finish(1)
    H=Mesh('Grip | '+side,'Skin',lambda p,t,j:blend(handbone,lower,smooth(((O.inverted()@(V(p)-W)).y+.35)/3.3)))
    readmesh(H,anatomy('grip'),lambda p:W+O@mirror(p,d),d<0)
    H.finish(2)
    wristBridge=Mesh('Wrist | twill '+side,'Ash',lower)
    direction=(B-W).normalized()
    track=[W+direction*t for t in (2.36,2.58,2.77,3.26,4.75,6.33,7.4,8.23,9.8,12.5,15.5)]
    wristBridge.tube(track,lambda t:(3.67+.55*t,3.92+.55*t),24,hint=X)
    wristBridge.finish(1)
    cord=Mesh('Wrist | binding '+side,'Black hide',lower)
    for distance,thick in [(2.89,.32),(3.64,.19),(4.2,.19),(4.81,.24)]:
        a1,a2=frame(direction)
        cord.tube([W+direction*distance+(3.63+.061*distance)*cos(j*tau/22)*a1+(3.88+.061*distance)*sin(j*tau/22)*a2 for j in range(22)],thick,6,'Black hide' if distance<4.2 else 'Sash',cyclic=True)
    cord.finish()
    def centre(t):
        return cubic([A-(B-A)*.11,A,A+(B-A)*.36,A+(B-A)*.73,B,B+(W-B)*.29,B+(W-B)*.57,B+(W-B)*.82],t)
    def sleeve(a,t,pad=0):
        C=centre(t);tangent=(centre(t+.002)-centre(t-.002)).normalized()
        ex,ey=frame(tangent)
        r=spl([(0,1.77),(.055,5.12),(.118,6.63),(.25,7.7),(.43,6.98),(.52,6.68),(.66,6.82),(.82,7.12),(1,8.44)],t)
        fold=.57*sin(7*a-4*t+d)+.29*sin(11*a+t*2)+.14*cos(a*19-10*t)+.3*sin(a*3+25*t)+.67*cos(t*70+2.41*sin(a+t*3.3)+d)*exp(-((t-.58)/.13)**2)+.14*cos(90*t-2*cos(a*2+t*4))
        r+=fold*smooth(t*6)+pad
        return C+ex*(r*cos(a))+ey*(r*sin(a))-.9*Z*smooth((t-.48)*2)
    def sw(p,t,j):return blend(upper,lower,smooth((t-.445)/.255))
    fabric('Sleeve | field '+side,'Charcoal',sw,sleeve,49,48,(1.84,2.29),thick=.26,wear=lambda a,t:.18+.4*t**4)
    fabric('Sleeve | folded cuff '+side,'Ink hem',lower,lambda a,t:sleeve(a,.904+t*.096,.29),9,52,(2.1,.2),thick=.32,wear=lambda a,t:.57+.19*sin(7*a)+.14*t)
    turn=Mesh('Sleeve | binding '+side,'Ash',lower)
    for t in (.91,.987):
        turn.tube([sleeve(i*tau/62,t,.27) for i in range(62)],.116,6,cyclic=True)
        stitch(turn,lambda v:sleeve(v*tau,t-.009,.36),.042,53)
    turn.finish()
    lining=Mesh('Sleeve | lining '+side,'Ink hem',lower)
    lining.tube([centre(.66),centre(.737),centre(.83),centre(.865)],4.58,24)
    lining.finish(1)
