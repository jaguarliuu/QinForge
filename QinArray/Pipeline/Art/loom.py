"""Geometry Nodes for a 60 x 50 binary plain. Each quadrilateral is one
platoon with 132 binary flag samples from the portable C++ machine."""
import sys, math, struct
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from workshop import blend,rgb
def trace(path):
    with path.open("rb") as f:
        sig,w,h,ticks,stride,words,op,A,B,Y,C,Z=struct.unpack("<12I",f.read(48))
        assert (sig,w,h,ticks,stride,words)==(0x31465451,600,500,132,20,7)
        receiver=list(f.read(ticks))
        image=np.fromfile(f,dtype="<i4").reshape(words,w*h)
        assert receiver[-1]==Y
        return dict(A=A,B=B,Y=Y,op=op,C=C,Z=Z,receiver=receiver),image

def chip(name,hexcolor):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb(hexcolor),1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=m.diffuse_color
    bs.inputs["Roughness"].default_value=.84
    return m
def cohorts():
    coll=bpy.data.collections.new("Instances · 4 resolutions × 2 flags")
    # This collection is referenced only by Geometry Nodes. It has no
    # independent root in the scene and is never rendered by itself.
    with bpy.data.libraries.load(str(blend/"Ranks.blend"),link=False) as (src,dst):
        dst.objects=["SM_"+n for n in ["Guard","Company","File","Distant"]]
    for i,obj in enumerate(dst.objects):
        obj.location=(0,0,0)
        dark=obj.copy();dark.data=obj.data.copy()
        for signal,child in enumerate((obj,dark)):
            child.name="Band %d  ·  %d   %s"%(i,signal,"Black" if signal else "White")
            coll.objects.link(child)
            me=child.data
            rows=np.empty(len(me.loops),dtype=np.int32)
            me.loops.foreach_get('vertex_index',rows)
            fx=np.empty((len(rows),2),dtype='f')
            me.uv_layers['Motion'].data.foreach_get('uv',fx.ravel())
            index=np.unique(rows[fx[:,0]>1.999])
            assert len(index)>=400
            dye=me.color_attributes['Dye']
            colors=np.empty((len(me.vertices),4),dtype='f')
            dye.data.foreach_get('color',colors.ravel())
            colors[index,:3]=(.012,.011,.015) if signal else (.81,.753,.641)
            # Pitch the free edge of the cloth away from the mast. Even a
            # zenith camera can distinguish the two faces on the same reel.
            coords=np.empty((len(me.vertices),3),dtype='f')
            me.vertices.foreach_get("co",coords.ravel())
            motion=np.zeros((len(me.vertices),2),dtype='f')
            motion[rows]=fx
            cloth=np.empty_like(fx)
            me.uv_layers['Fabric'].data.foreach_get('uv',cloth.ravel())
            weave=np.zeros_like(motion);weave[rows]=cloth
            off=1.-weave[index,1]
            w=11. if i==0 else 19. if i==1 else 38.
            coords[index,0]-=off*w
            coords[index,2]+=off*w*.19
            me.vertices.foreach_set("co",coords.ravel())
            shine=np.sin(73.*motion[index,0])*np.sin(251.*motion[index,0])
            if not signal:colors[index,:3]*=1.+.25*shine[:,None]
            else:colors[index,:3]*=1.+.66*shine[:,None]
            dye.data.foreach_set('color',colors.ravel())
            # A small additive response keeps the exposed cloth readable in backlight.
            bright=me.attributes.new("Parchment","FLOAT","POINT")
            coeff=np.zeros(len(me.vertices),dtype='f')
            if not signal:coeff[index]=1.
            bright.data.foreach_set("value",coeff)
            me.update()
    mat=dst.objects[0].data.materials[0]
    tree=mat.node_tree;bs=tree.nodes["Principled BSDF"]
    t=tree.nodes.new("ShaderNodeAttribute");t.attribute_name="Parchment";t.location=(-500,-250)
    tree.links.new(t.outputs["Fac"],bs.inputs["Emission Strength"])
    bs.inputs["Emission Color"].default_value=(.472,.391,.291,1)
    bs.inputs["Specular IOR Level"].default_value=.17
    return coll

def make_array(parent,source):
    meta,record=trace(source)
    coll=cohorts()
    n=600*500
    q=np.arange(n,dtype=np.int32)
    r,c=q//600,q%600
    x=(r//10)*120+3.36+(r%10)*11.328
    y=(c//10)*100-3000+2.8+(c%10)*9.44
    starts=np.stack([x,-y,x*0],axis=1)*100
    corners=np.array([(0.,0.,0.),(0.,-944.,0.),(1132.8,-944.,0.),(1132.8,0.,0.)])
    points=(starts[:,None,:]+corners[None,:,:]).astype('f')
    me=bpy.data.meshes.new('6 km × 6 km | 300,000 cohorts')
    me.vertices.add(n*4);me.vertices.foreach_set("co",points.flatten())
    me.loops.add(n*4);me.loops.foreach_set("vertex_index",np.arange(4*n,dtype=np.int32))
    me.polygons.add(n);me.polygons.foreach_set("loop_start",np.arange(0,n*4,4,dtype=np.int32))
    me.update()
    me.materials.append(chip("0 · ivory","e5d1aa"))
    me.materials.append(chip("1 · soot","201d1e"))
    for k in range(7):
        a=me.attributes.new("FlagWord_%d"%k,"INT","FACE")
        a.data.foreach_set("value",record[k])
    range2=(x+5.664)**2+(y+4.72)**2
    bands=np.select([range2<54**2,range2<177**2,range2<620**2],[0,2,4],default=6).astype(np.int32)
    me.attributes.new("Cohort","INT","FACE").data.foreach_set('value',bands)
    obj=bpy.data.objects.new('天枢  |  30,000,000 flags',me)
    parent.objects.link(obj)
    obj['source']=source.name
    obj['registers']=[meta[r] for r in ('op','A','B','Y','C','Z')]
    mod=obj.modifiers.new("Physical snapshot → 100 flag bearers",'NODES')
    g=mod.node_group=bpy.data.node_groups.new("天枢  |  3 frames = 1 hop","GeometryNodeTree")
    g.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    show=g.interface.new_socket(name="Detailed viewport",in_out="INPUT",socket_type="NodeSocketBool")
    show.default_value=False
    g.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    def node(kind,title,x,y):
        item=g.nodes.new(kind);item.label=title;item.location=(x,y);return item
    def tie(pin,x):
        if isinstance(x,bpy.types.NodeSocket):g.links.new(x,pin)
        else:pin.default_value=x
    def maths(kind,title,a,b,x,y):
        item=node("FunctionNodeIntegerMath",title,x,y);item.operation=kind
        tie(item.inputs[0],a);tie(item.inputs[1],b)
        return item.outputs[0]
    inp=node('NodeGroupInput','One face per cohort',-1790,750)
    time=node('GeometryNodeInputSceneTime','24 fps',-1760,390)
    a=maths('SUBTRACT','Frame base',time.outputs["Frame"],1,-1570,410)
    b=maths('DIVIDE_FLOOR','Three frames',a,3,-1380,410)
    c=maths('MAXIMUM','First sample',b,0,-1190,410)
    index=maths('MINIMUM','Freeze at sample 131',c,131,-1000,410)
    word=maths('DIVIDE_FLOOR','Word index',index,20,-810,410)
    idx=maths('MODULO','Bit index',index,20,-805,170)
    weight=maths('POWER','Power of two',2,idx,-618,165)
    sw=node("GeometryNodeIndexSwitch","Seven 20-bit words",-306,409)
    sw.data_type="INT";sw.index_switch_items.clear()
    tie(sw.inputs[0],word)
    for k in range(7):
        sw.index_switch_items.new()
        read=node("GeometryNodeInputNamedAttribute","Samples %d – %d"%(k*20,min(k*20+19,131)),-605,-40-167*k)
        read.data_type="INT";read.inputs["Name"].default_value="FlagWord_%d"%k
        tie(sw.inputs[k+1],read.outputs['Attribute'])
    shift=maths("DIVIDE_FLOOR","Shift right",sw.outputs[0],weight,-85,380)
    signal=maths("MODULO","Flag bit",shift,2,105,380)
    band=node("GeometryNodeInputNamedAttribute","Band",104,70)
    band.data_type="INT";band.inputs["Name"].default_value="Cohort"
    pick=maths("ADD","Resolution + bit",signal,band.outputs[0],315,340)
    proxies=node("GeometryNodeSetMaterialIndex","Preview only",364,760)
    tie(proxies.inputs['Geometry'],inp.outputs['Geometry']);tie(proxies.inputs["Material Index"],signal)
    pos=node("GeometryNodeMeshToPoints","300,000 platoons",319,30);pos.mode="FACES"
    tie(pos.inputs["Mesh"],inp.outputs["Geometry"])
    align=node("GeometryNodeSetPosition","Local origin",518,50)
    tie(align.inputs["Geometry"],pos.outputs[0]);tie(align.inputs["Offset"],(-566.4,472.,.12))
    src=node("GeometryNodeCollectionInfo","Eight prototypes",488,-185)
    tie(src.inputs["Collection"],coll);tie(src.inputs["Separate Children"],True);tie(src.inputs["Reset Children"],True)
    many=node("GeometryNodeInstanceOnPoints","100 men each · never realize",740,387)
    tie(many.inputs["Points"],align.outputs[0]);tie(many.inputs["Instance"],src.outputs[0])
    tie(many.inputs["Pick Instance"],True);tie(many.inputs["Instance Index"],pick)
    vp=node("GeometryNodeIsViewport","Interactive",540,984)
    auto=node("FunctionNodeBooleanMath","Preview in solid view",766,958);auto.operation="NIMPLY"
    tie(auto.inputs[0],vp.outputs[0]);tie(auto.inputs[1],inp.outputs['Detailed viewport'])
    out=node("GeometryNodeSwitch","Render full formation",1048,716);out.input_type="GEOMETRY"
    tie(out.inputs['Switch'],auto.outputs[0]);tie(out.inputs['False'],many.outputs[0]);tie(out.inputs['True'],proxies.outputs[0])
    final=node("NodeGroupOutput","Formation",1260,716)
    tie(final.inputs['Geometry'],out.outputs[0])
    g.interface_update(bpy.context)
    print("LOOM",mod.name,"LOD counts",np.bincount(bands//2),"active record",meta["Y"],flush=True)
    return obj,meta

def check(obj,ref):
    meta,data=trace(ref)
    for at in (0,10,19,20,49,70,101,119,120,131):
        bpy.context.scene.frame_set(1+at*3)
        evaluated=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        arr=np.empty(300000,dtype=np.int32)
        evaluated.data.polygons.foreach_get('material_index',arr)
        actual=(data[at//20]>>(at%20))&1
        assert np.array_equal(arr,actual),(at,arr.sum(),actual.sum())
        print("QTF",at,arr.sum(),"black cohorts, receiver",meta["receiver"][at],flush=True)

if __name__=="__main__":
    from workshop import fresh
    s=fresh()
    src=blend/"TS_Court.qtf"
    obj,meta=make_array(s.collection,src)
    check(obj,src)

