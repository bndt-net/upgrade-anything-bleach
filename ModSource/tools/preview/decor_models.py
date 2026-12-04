"""Offline 3D check of the decoration set's hand-built models (reads only the written JSON and textures).

    python ModSource/tools/preview/decor_models.py      -> tools/preview/decor_models.png

Uses the renderer of tools/models/orient_blocks.py; the red arrow is the FACING of the state drawn.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models"))
import orient_blocks as ob
from PIL import Image
T = "bleachmod:block/"
items = [("andon",0,None),("clay_jar",0,None),("sake_barrel",0,None),("stepping_stones",0,None),("bone_pile",180,"south"),
         ("bone_pile",90,"east"),("hanging_scroll",180,"south"),("hanging_scroll",90,"east"),("shop_signboard",180,"south"),("noren",180,"south"),
         ("tansu",180,"south"),("tansu",90,"east"),("dagashi_shelf",180,"south"),("lined_asphalt",0,"north"),("lined_asphalt",90,"east"),
         ("rice_bale",0,None),("seireitei_pillar",0,None),("quincy_pillar",0,None),("scroll_shelf",0,None),("straw_mat",0,None),
         ("quincy_banner",180,"south"),("quincy_banner_pole",180,"south"),("gotei_banner_13_pole",90,"east"),("substitute_banner",90,"east"),
         ("urahara_shop_banner_pole",180,"south"),("las_noches_banner",180,"south"),("shiba_banner_pole",180,"south"),("hell_butterfly_banner",180,"south"),
         ("chiseled_hueco_sandstone",0,None),("las_noches_brick_wall_inventory",0,None)]
ims = [ob.panel(T+m, 0, y, m+(" "+f if f else ""), f) for m,y,f in items]
cols = 6; W = 260
rows = (len(ims)+cols-1)//cols
sheet = Image.new("RGB",(cols*W, rows*W),(20,20,24))
for k, im in enumerate(ims): sheet.paste(im, ((k%cols)*W,(k//cols)*W))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "decor_models.png")
sheet.save(out)
print("wrote", out)
