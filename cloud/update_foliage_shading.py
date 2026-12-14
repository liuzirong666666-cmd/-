"""Generic foliage shading update, with no mesh or map changes."""
from pathlib import Path
import sys
root = Path(sys.argv[1])
p = root / "walk.gd"
s = p.read_text(encoding="utf-8")
old = 'if a[0] in ["grass", "leaf", "hedge", "lawn18", "Lawn"] and m.albedo_texture:'
assert s.count(old) == 1
s = s.replace(old, old.replace(" and m.albedo_texture", ""), 1)
old = 'breeze_mat.set_shader_parameter("original_color", m.albedo_texture)'
assert s.count(old) == 1
s = s.replace(old, '''breeze_mat.set_shader_parameter("has_color_texture", m.albedo_texture != null)
			if m.albedo_texture != null:
				breeze_mat.set_shader_parameter("original_color", m.albedo_texture)''', 1)
p.write_text(s, encoding="utf-8")
p = root / "quality_ambient" / "wind.gdshader"
s = p.read_text(encoding="utf-8")
s = s.replace("uniform vec4 tint", "uniform bool has_color_texture = true;\nuniform vec4 tint", 1)
old = """    vec3 original = texture(original_color, UV).rgb * tint.rgb;
    float wave = sin(TIME*1.15 + stable_position.x*1.2 + stable_position.z*0.9);
    float shade = 1.0 + detail*0.035*wave;
    ALBEDO = original*shade;
    ROUGHNESS = surface_roughness;"""
new = """    vec3 original = tint.rgb;
    if (has_color_texture) {
        original *= texture(original_color, UV).rgb;
    }
    float wave = sin(TIME*1.15 + stable_position.x*1.2 + stable_position.z*0.9);
    float variation = sin(UV.x*31.0 + sin(UV.y*19.0))*sin(UV.y*23.0);
    float shade = 1.0 + detail*(0.035*wave + 0.055*variation);
    ALBEDO = original*shade;
    ROUGHNESS = clamp(surface_roughness + detail*variation*0.05,0.55,1.0);
    BACKLIGHT = ground_cover ? vec3(0.0) : original*detail*0.12;"""
assert s.count(old) == 1
p.write_text(s.replace(old,new,1),encoding="utf-8")
print("Generic foliage shading updated, including untextured materials; original meshes and placement preserved.")
