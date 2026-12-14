from pathlib import Path
from PIL import Image
import numpy as np
import zipfile, io, sys

root=Path(sys.argv[1])
source=Path(sys.argv[2])
out=root/"old_generic_8k"
out.mkdir(exist_ok=True)
keys=["plaster","limestone","tile","granite","oak","softwood","honed_stone","brick"]
items=[(f"repaired/{k}_albedo.png",f"{k}_albedo.jpg","color") for k in keys]
items += [(f"maps/{k}_normal.png",f"{k}_normal.png","normal") for k in keys]
items += [("maps/brick_roughness.png","brick_roughness.png","rough")]
with zipfile.ZipFile(source) as z:
    if z.testzip() is not None:
        raise RuntimeError("Source material pack is corrupt")
    for path,name,kind in items:
        with Image.open(io.BytesIO(z.read(path))) as image:
            image.load()
            for size in (2048,8192):
                dest=out/f"{size}_{name}"
                im=image.convert("RGB").resize((size,size),Image.Resampling.LANCZOS if kind=="color" else Image.Resampling.BILINEAR)
                if kind=="normal":
                    for y in range(0,size,128):
                        y1=min(y+128,size)
                        vec=np.asarray(im.crop((0,y,size,y1)),dtype=np.float32)/127.5-1
                        vec/=np.maximum(np.linalg.norm(vec,axis=2,keepdims=True),1e-8)
                        im.paste(Image.fromarray(np.clip(np.rint((vec+1)*127.5),0,255).astype(np.uint8)),(0,y))
                if kind=="color":
                    im.save(dest,quality=96,subsampling=0)
                else:
                    im.save(dest,compress_level=1)
                with Image.open(dest) as test:
                    assert test.size==(size,size)
                    test.verify()
                del im
                print(dest.name,flush=True)

p=root/"walk.gd"
s=p.read_text(encoding="utf-8")
def change(old,new):
    global s
    if old not in s:
        raise RuntimeError("Expected anchor missing: "+old[:90])
    s=s.replace(old,new,1)

change("var ambient_surfaces = []","var old_surface_materials = []\nvar old_texture_size = 0\nvar ambient_surfaces = []")
change('\t\tif a[0] == "plaster":\n\t\t\tambient_surfaces.append',
'''		var old_key = {"plaster":"plaster", "limestone":"limestone", "tile":"tile", "granite":"granite", "Grain24":"granite", "oak":"oak", "Pale lacquered softwood":"softwood", "honed18":"honed_stone", "Ivory24":"honed_stone", "brick":"brick"}.get(a[0], "")
		if old_key != "":
			old_surface_materials.append([m, old_key])
		if a[0] == "plaster":
			ambient_surfaces.append''')
change("\tapply_ambient_surface(i)\n","\tapply_ambient_surface(i)\n\tapply_old_surface(i)\n")
change("var panel = CanvasLayer.new()",'''func apply_old_surface(i):
	var size = 2048
	var rd = RenderingServer.get_rendering_device()
	var memory_bytes = int(OS.get_memory_info().get("physical", 0))
	# 8K source textures are optional; avoid loading 17 large images on small devices.
	if i == 7 and rd != null and rd.limit_get(RenderingDevice.LIMIT_MAX_TEXTURE_SIZE_2D) >= 8192 and memory_bytes >= 12884901888:
		size = 8192
	for entry in old_surface_materials:
		var m = entry[0]
		var key = entry[1]
		var prefix = "res://old_generic_8k/%d_%s" % [size, key]
		var color_tex = load(prefix + "_albedo.jpg")
		var normal_tex = load(prefix + "_normal.png")
		if color_tex is Texture2D and normal_tex is Texture2D:
			m.albedo_texture = color_tex
			m.albedo_color = Color.WHITE
			m.normal_texture = normal_tex
			m.normal_enabled = i > 0
			m.normal_scale = 0.45
		if key == "brick":
			var rough_tex = load(prefix + "_roughness.png")
			if rough_tex is Texture2D:
				m.roughness_texture = rough_tex
				m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
				m.roughness = 1.0
	old_texture_size = size
var panel = CanvasLayer.new()''')
change('label20("程序化微表面：%s"', 'label20("旧版材质实际加载档位：%d × %d" % [old_texture_size, old_texture_size], 16)\n\tlabel20("程序化微表面：%s"')
p.write_text(s,encoding="utf-8")
print("Old generic materials integrated; 8K and 2K source files generated. No new geometry or location-specific imagery.")
