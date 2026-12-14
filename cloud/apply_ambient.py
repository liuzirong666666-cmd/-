from pathlib import Path
import sys
import numpy as np
from PIL import Image

root=Path(sys.argv[1])
assets=root/"quality_ambient"
assets.mkdir(exist_ok=True)

# Native-sized synthetic surface detail, not sampled from a location.
# Generate in strips to avoid multiple large float arrays.
for n in (2048,8192):
    rng=np.random.default_rng(309+n)
    normal=Image.new("RGB",(n,n))
    rough=Image.new("L",(n,n))
    for y in range(0,n,128):
        h=min(128,n-y)
        v=rng.standard_normal((h+2,n+2),dtype=np.float32)
        dx=(v[1:-1,2:]-v[1:-1,:-2])*0.035
        dy=(v[2:,1:-1]-v[:-2,1:-1])*0.035
        norm=np.sqrt(1+dx*dx+dy*dy)
        rgb=np.stack(((-dx/norm*.5+.5)*255,(-dy/norm*.5+.5)*255,(1/norm*.5+.5)*255),axis=2)
        normal.paste(Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)),(0,y))
        rough.paste(Image.fromarray(np.clip(224+v[1:-1,1:-1]*4,0,255).astype(np.uint8)),(0,y))
    normal.save(assets/f"micro_{n}.png",compress_level=2)
    rough.save(assets/f"rough_{n}.jpg",quality=90)
    del normal,rough

(assets/"wind.gdshader").write_text("""shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
uniform sampler2D original_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec3 emission_color : source_color = vec3(0.0);
uniform float surface_roughness = 0.8;
uniform float detail = 0.0;
uniform float breeze = 0.025;
void vertex() {
    float weight = smoothstep(0.05, 0.95, clamp(UV.y,0.0,1.0));
    float phase = TIME*1.3 + VERTEX.x*0.61 + VERTEX.z*0.43;
    VERTEX.x += detail*breeze*weight*(sin(phase)+0.20*sin(phase*3.1));
    VERTEX.z += detail*breeze*weight*0.4*cos(phase*0.83);
}
void fragment() {
    ALBEDO = texture(original_color, UV).rgb * tint.rgb;
    ROUGHNESS = surface_roughness;
    EMISSION = emission_color;
}
""",encoding="utf-8")

p=root/"walk.gd"
s=p.read_text(encoding="utf-8")
def replace(old,new):
    global s
    if old not in s:
        raise RuntimeError("Expected source fragment not found: "+old)
    s=s.replace(old,new,1)

replace('var quality = 2','var ambient_surfaces = []\nvar ambient_texture_size = 0\nvar quality = 2')
replace('\t\tmats.append(flow_surface() if a[0] in ["current", "water"] else m)',
        '''		if a[0] == "plaster":
			ambient_surfaces.append([m, m.normal_texture, m.roughness_texture, m.normal_scale, m.roughness])
		if a[0] in ["grass", "leaf"] and m.albedo_texture:
			var breeze_mat = ShaderMaterial.new()
			breeze_mat.shader = preload("res://quality_ambient/wind.gdshader")
			breeze_mat.set_shader_parameter("original_color", m.albedo_texture)
			breeze_mat.set_shader_parameter("tint", m.albedo_color)
			breeze_mat.set_shader_parameter("emission_color", m.emission * m.emission_energy_multiplier)
			breeze_mat.set_shader_parameter("surface_roughness", m.roughness)
			breeze_mat.set_shader_parameter("breeze", 0.018 if a[0] == "grass" else 0.025)
			mats.append(breeze_mat)
		else:
			mats.append(flow_surface() if a[0] in ["current", "water"] else m)''')
replace('get_viewport().scaling_3d_scale = [0.7, 0.85, 1.0, 1.0, 1.0, 1.25, 1.5, 2.0][i]',
        'get_viewport().scaling_3d_scale = [0.7, 0.85, 1.0, 1.0, 1.0, 1.25, 2.0, 1.0][i]')
replace('\tvar config = ConfigFile.new()\n\tconfig.set_value("display", "quality", i)',
        '\tapply_ambient_surface(i)\n\tvar config = ConfigFile.new()\n\tconfig.set_value("display", "quality", i)')
replace('var panel = CanvasLayer.new()', '''func apply_ambient_surface(i):
	var size = 0
	if i >= 4:
		size = 2048
	if i == 7:
		var rd = RenderingServer.get_rendering_device()
		if rd != null and rd.limit_get(RenderingDevice.LIMIT_MAX_TEXTURE_SIZE_2D) >= 8192:
			size = 8192
	if size == ambient_texture_size:
		return
	var normal: Texture2D
	var rough: Texture2D
	if size > 0:
		normal = load("res://quality_ambient/micro_%d.png" % size)
		rough = load("res://quality_ambient/rough_%d.jpg" % size)
		if normal == null or rough == null or normal.get_width() != size or rough.get_width() != size:
			size = 2048
			normal = load("res://quality_ambient/micro_2048.png")
			rough = load("res://quality_ambient/rough_2048.jpg")
	for entry in ambient_surfaces:
		var m = entry[0]
		m.normal_texture = normal if size > 0 and normal != null else entry[1]
		m.normal_enabled = i > 0 and m.normal_texture != null
		m.normal_scale = 0.25 if size > 0 else entry[3]
		m.roughness_texture = rough if size > 0 and rough != null else entry[2]
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED if size > 0 else BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.roughness = 1.0 if size > 0 else entry[4]
	ambient_texture_size = size
var panel = CanvasLayer.new()''')
replace('option("返回", home)\nfunc choose(i):',
        'label20("程序化微表面：%s" % ("%d × %d" % [ambient_texture_size, ambient_texture_size] if ambient_texture_size > 0 else "原始材质"), 16)\n\toption("返回", home)\nfunc choose(i):')
s=s.replace('"无限极致"]','"无限极致 · 原生1:1"]',1)
p.write_text(s,encoding="utf-8")
# Import settings for dynamic-load resources: 3D compressed, mipmapped.
p=root/"project.godot"
s=p.read_text(encoding="utf-8")
if "[importer_defaults]" not in s:
    s+='\n[importer_defaults]\n\ntexture={\n"compress/mode": 2,\n"mipmaps/generate": true,\n"process/size_limit": 0\n}\n'
p.write_text(s,encoding="utf-8")
print("Generated synthetic 2K/8K micro normal and roughness; added ambient animation. No new scene assets or layout changes.")
