"""The app icon: the planet half in shadow, ringed by an orbit, as a rendered model."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
setup(); reset(); EM['hot']=((.87,.145,.025),1,1); M=bpy.data.materials.new('pl'); M.use_nodes=True; N,L=M.node_tree.nodes,M.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.9
tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.7; n.inputs['Detail'].default_value=14; n.inputs['Roughness'].default_value=.66; n.inputs['Distortion'].default_value=.5; r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(.13,.12,.11,1); e[1].position=.62; e[1].color=(.72,.69,.62,1)
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.09; L.new(tc.outputs['Object'],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); MATS['pl']=M
sph('pl',(0,0,0),1,128); MATS['hot'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.87,.145,.025,1); MATS['hot'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
tor('hot',(0,0,0),(-.30,-.34,.89),1.52,.028,200,12); d=V((-.30,-.34,.89)).normalized(); u=V((1,0,.34)); u=(u-d*u.dot(d)).normalized(); w=d.cross(u); p=(u*math.cos(-.9)+w*math.sin(-.9))*1.52; sph('white',p,.085,32)
import kit; L0=kit.light
def light(k): L0('space'); aim(bpy.data.objects['sun'],(.93,.30,-.30)); bpy.data.objects['fill'].data.energy=.02; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.06; bpy.context.scene.view_settings.view_transform='Standard'; bpy.context.scene.view_settings.look='None'
kit.light=light
render('/tmp/w/icon',260,0,0,'space',night=False,samples=160,box_=(-1.95,-1.95,1.95,1.95),pad=0)
from PIL import Image
i=Image.open('/tmp/w/icon.png').convert('RGBA'); O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../icons/')
for nm,s,f in(('icon-512',512,1),('icon-192',192,1),('icon-maskable-512',512,.84)):
    B=Image.new('RGBA',(s,s),(13,14,16,255)); q=i.resize((int(s*f),)*2,Image.LANCZOS); B.alpha_composite(q,((s-q.width)//2,)*2); B.convert('RGB').save(O+nm+'.png')
