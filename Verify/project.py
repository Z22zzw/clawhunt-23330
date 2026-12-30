import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from studio import *
import studio
def build():
 setup()
 cream=material('Warm porcelain','E8EBDA',.29,.08);rim=material('Birch satin','D0C5A6',.35,.10)
 dark=material('Mineral blue','142E40',.28,.33);navy=material('Ink rubber','10202C',.72)
 red=material('Vermilion enamel','FF5429',.29,.10);mint=material('Pool green','14BBA8',.28,.23)
 black=material('Tinted jewel','071627',.14,.58);spark=material('Glow strip','98FFF2',.2,0,2.2)
 ground=material('Infinite sweep','B8CBCB',.8);felt=material('Dusty green','416263',.63)
 box('Backdrop',(0,0,-.23),(130,130,.25),ground,0)
 tube('Exhibition base',(0,0,-.017),4.85,.19,cream,None,.08,sides=112)
 tube('Felt insert',(0,0,.09),4.6,.04,felt,None,.012,sides=112)
 hoop('Exhibition inlay',(0,0,.11),4.44,.011,rim)
 root=group('MANTA  /  art maquette')
 root['purpose']='Non-functional civilian decorative sculpture. No working systems or flight data.'
 box('Lower lip',(0,.03,.64),(2.06,2.93,.71),navy,.34,root)
 box('Colour seam',(0,0,.94),(2.24,3.10,.33),red,.15,root)
 box('Shell',(0,0,1.16),(2.29,3.16,.67),cream,.30,root)
 box('Crown',(0,.19,1.48),(1.75,2.40,.22),cream,.107,root)
 box('Satin inset',(0,.04,1.594),(1.09,1.83,.041),dark,.019,root)
 for j in range(11):box('Crown rib',(-.407+j*.0814,.49,1.622),(.029,.57,.02),mint if j in (0,1) else navy,.009,root)
 tube('Badge',(0,-.35,1.636),.25,.036,red,root,.015)
 for j in range(3):box('Wave emblem',(-.078+.078*j,-.35,1.663),(.04,.11+.105*(j==1),.018),cream,.009,root)
 box('Face trim',(0,-1.552,.893),(1.84,.36,.75),dark,.17,root)
 for s in (-1,1):
    box('Light slit',(s*.60,-1.743,.97),(.31,.033,.065),spark,.016,root)
    box('Soft landing block',(s*.68,.18,.28),(.37,2.39,.33),navy,.16,root)
    box('Lower piping',(s*.68,.21,.35),(.397,2.0,.045),mint,.022,root)
    for j in range(6):box('Side pleat',(1.142*s,.08*j+.18,1.17),(.025,.035,.2),dark,.012,root)
 for radius,y,col in [(.39,-1.728,navy),(.318,-1.809,rim),(.278,-1.831,dark),(.22,-1.856,black)]:
    tube('Enamel medallion',(0,y,.77),radius,.093,col,root,.018,(pi/2,0,0))
 hoop('Badge glint',(0,-1.905,.77),.161,.011,mint,root,(pi/2,0,0))
 oval('Glaze',(0,-1.904,.77),(.125,.028,.125),black,root)
 for s in (-1,1):
    for j in (-1,1):
        arm=group('FoldTab_%s_%s'%(s,j),(.86*s,.905*j,.81),root)
        arm.rotation_euler.z=math.atan2(.59*j,s)
        arm['display_rotation']='Free pose for folded illustration only'
        lim=arm.constraints.new('LIMIT_ROTATION');lim.owner_space='LOCAL';lim.use_limit_x=True;lim.min_x=-.21;lim.max_x=.21
        box('Graphic fin',(.824,0,-.018),(1.88,.48,.221),dark,.107,arm)
        box('Porcelain cover',(.801,0,.131),(1.282,.408,.17),cream,.081,arm)
        box('Accent panel',(1.178,0,.219),(.365,.28,.035),mint if j>0 else red,.016,arm)
        for k in range(3):box('Striping',(.65+.10*k,0,.224),(.056,.328,.03),dark,.012,arm)
        tube('Decal seal',(.414,0,.22),.157,.051,rim,arm)
        pod=group('Rosette',(2.20,0,.08),arm)
        tube('Rosette bowl',(0,0,-.12),.61,.28,dark,pod,.122)
        tube('Porcelain rim',(0,0,.017),.78,.166,cream,pod,.066)
        tube('Nonfunctional solid disk',(0,0,.107),.682,.054,navy,pod,.024)
        hoop('Colour perimeter',(0,0,.148),.686,.03,red if j<0 else mint,pod)
        for r in range(6):
            a=r*pi/3
            leaf=oval('Decorative petal',(.397*cos(a),.397*sin(a),.154),(.236,.112,.036),felt if r else mint,pod)
            leaf.rotation_euler.z=a+.41
        tube('Seal',(0,0,.189),.199,.136,cream,pod,.06)
        tube('Enamel dot',(0,0,.262),.099,.027,red if j<0 else mint,pod,.01)
 lamp('Key',(-4,-5,8),(0,0,.4),1150,5.5)
 lamp('Bounce',(5,-2,4),(0,0,1),520,4,(.60,.81,1))
 lamp('Edge',(0,6,6),(0,0,1),1050,4)
 camera('Plan',(0,-.001,11),(0,0,.8),55,10.8)
 camera('Trim',(3.8,-6.9,5),(0,-.8,1),62)
 camera('Cover',(6.5,-11,9.6),(0,0,.6),51)
 studio.scene.render.filepath='//Evidence/'
 studio.scene.cycles.samples=64
 studio.scene.render.resolution_x=1920;studio.scene.render.resolution_y=1440
 for a in bpy.context.screen.areas if bpy.context.screen else []:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
 bpy.ops.object.select_all(action='DESELECT')
 save('Manta')
def check():
 r=audit('Manta')
 arms=[o for o in bpy.data.objects if o.name.startswith('FoldTab')]
 assert len(arms)==4 and all(len(o.constraints)==1 for o in arms)
 tab=arms[0];pod=next(o for o in tab.children if o.name.startswith('Rosette'));bpy.context.view_layer.update()
 initial=pod.matrix_world.translation.copy();tab.rotation_euler.z+=.3;bpy.context.view_layer.update()
 r['display_arm_delta']=round((pod.matrix_world.translation-initial).length,5);assert r['display_arm_delta']>.4
 r['fold_tabs']=len(arms);r['purpose']='visual hierarchy test only'
 (E/'audit.json').write_text(json.dumps(r,indent=2))
if __name__=='__main__':build()
