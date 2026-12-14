from pathlib import Path
import io,json,sys
import numpy as np
from PIL import Image

root=Path(sys.argv[1])
index=json.loads((root/"index.txt").read_text(encoding="utf-8"))
materials={m[0]:m for m in index["mat"]}
out=root/"style_restore"
out.mkdir(exist_ok=True)

# Match the former generic surface palette, without adding new geometry
# or location-specific imagery. Keep the original image dimensions.
def get_texture(i):
    offset,length=index["tex"][i][:2]
    result=bytearray()
    while length:
        page,start=divmod(offset,1048576)
        take=min(length,1048576-start)
        with (root/f"page{page}.bin").open("rb") as f:
            f.seek(start)
            result.extend(f.read(take))
        offset+=take
        length-=take
    return Image.open(io.BytesIO(result)).convert("RGB")

for key,source,target,contrast in [
    ("plaster","plaster",(248,248,248),0.17),
    ("limestone","limestone",(248,248,248),0.17),
    ("tile","tile",(241,241,239),0.28),
    ("honed18","honed18",(240,240,238),0.28),
    ("granite","Grain24",(166,167,162),0.80)
]:
    image=get_texture(int(materials[source][2]))
    a=np.asarray(image,dtype=np.float32)
    gray=a.mean(axis=2)
    delta=(gray-gray.mean())*contrast
    rgb=np.clip(np.asarray(target,dtype=np.float32)[None,None,:]+delta[:,:,None],0,255).astype(np.uint8)
    Image.fromarray(rgb).save(out/f"{key}.jpg",quality=96,subsampling=0)
    print(key,image.size)

p=root/"walk.gd"
s=p.read_text(encoding="utf-8")
needle='\t\tif a[0] == "plaster":\n\t\t\tambient_surfaces.append'
if needle not in s:
    raise RuntimeError("Ambient patch anchor missing")
patch='''		# Restore prior generic material style after original gray tint.
		if a[0] in ["plaster", "limestone", "tile", "honed18", "granite", "Grain24", "Ivory24"]:
			var style_key = {"Grain24": "granite", "Ivory24": "honed18"}.get(a[0], a[0])
			var style_texture = load("res://style_restore/%s.jpg" % style_key)
			if style_texture is Texture2D:
				m.albedo_texture = style_texture
				m.albedo_color = Color.WHITE
				m.roughness_texture = null
				m.roughness = 0.87 if style_key in ["plaster", "limestone"] else (0.38 if style_key == "granite" else 0.23)
				m.metallic_specular = 0.28 if style_key in ["plaster", "limestone"] else 0.45
		if a[0] in ["Portico warm pale limestone", "Portico warm pale limestone.001"]:
			m.albedo_color = Color(0.98, 0.98, 0.975).linear_to_srgb()
			m.roughness = 0.84
		if a[0] == "Stripe24":
			m.albedo_color = Color(0.96, 0.7, 0.015).linear_to_srgb()
			m.roughness = 0.66
'''
s=s.replace(needle,patch+needle,1)
# Remove global brick desaturation: retain the original brick texture color.
s=s.replace('if a[0] == "brick": m.albedo_color = Color("e0ded9")','if a[0] == "brick": m.albedo_color = Color.WHITE',1)
p.write_text(s,encoding="utf-8")
print("Prior neutral material style restored. Original geometry and original blue/dark/wood materials remain unchanged.")
