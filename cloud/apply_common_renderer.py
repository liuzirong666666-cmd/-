"""General renderer settings for the existing non-combat walkthrough.
No changes to scene geometry, layout, collision, movement, or original texture data.
"""
from pathlib import Path
import sys, hashlib

root=Path(sys.argv[1])
p=root/"walk.gd"
s=p.read_text(encoding="utf-8")

anchor='\tapply_ambient_surface(i)\n\tapply_old_surface(i)\n'
assert s.count(anchor)==1, "Unexpected existing quality integration"
s=s.replace(anchor,anchor+'\tapply_common_renderer(i)\n',1)
anchor='var panel = CanvasLayer.new()'
assert s.count(anchor)==1
s=s.replace(anchor,'''func apply_common_renderer(i):
	var method = RenderingServer.get_current_rendering_method()
	var forward = method == "forward_plus"
	var vp = get_viewport()
	var env = cam.environment
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if i >= 4 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1 = 0.12
	sun.directional_shadow_split_2 = 0.30
	sun.directional_shadow_split_3 = 0.60
	sun.directional_shadow_blend_splits = i >= 3
	sun.directional_shadow_fade_start = 0.80
	sun.light_angular_distance = 0.8 if i >= 4 else 0.0
	if env != null:
		env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
		env.glow_enabled = method != "gl_compatibility" and i >= 5
		env.glow_intensity = 0.18
		env.ssao_enabled = forward and i >= 5
		env.ssil_enabled = forward and i >= 6
		env.ssr_enabled = forward and i >= 6
	vp.use_taa = forward and i == 6
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if method != "gl_compatibility" and i == 3 else Viewport.SCREEN_SPACE_AA_DISABLED
var panel = CanvasLayer.new()''',1)
# Preserve original exposure, ambient energy, sun energy, and existing color palette.
p.write_text(s,encoding="utf-8")

p=root/"project.godot"
s=p.read_text(encoding="utf-8")
for key,value in {
    "lights_and_shadows/directional_shadow/size":"4096",
    "lights_and_shadows/directional_shadow/soft_shadow_filter_quality":"4",
    "textures/vram_compression/import_s3tc_bptc":"true",
}.items():
    if key+"=" not in s:
        s=s.replace("[rendering]","[rendering]\n"+key+"="+value,1)
p.write_text(s,encoding="utf-8")
print("General renderer configuration updated; original scene and map data untouched.")
