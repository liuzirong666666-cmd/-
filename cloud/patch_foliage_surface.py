"""Generic foliage material compatibility and gentle ambient animation.

Preserves existing mesh, layout, collision and original color textures.
No new scene geometry, scans or location-specific content.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "walk.gd"
s = p.read_text(encoding="utf-8")

def change(old, new):
    global s
    if s.count(old) != 1:
        raise RuntimeError("Expected one foliage integration anchor: " + old[:100])
    s = s.replace(old, new, 1)

change('if a[0] in ["grass", "leaf"] and m.albedo_texture:',
       'if a[0] in ["grass", "leaf", "hedge", "lawn18", "Lawn"] and m.albedo_texture:')
change('breeze_mat.set_shader_parameter("breeze", 0.018 if a[0] == "grass" else 0.025)',
       '''breeze_mat.set_shader_parameter("ground_cover", a[0] in ["lawn18", "Lawn"])
			breeze_mat.set_shader_parameter("use_normal", m.normal_texture != null)
			if m.normal_texture != null:
				breeze_mat.set_shader_parameter("original_normal", m.normal_texture)
				breeze_mat.set_shader_parameter("normal_amount", m.normal_scale)
			breeze_mat.set_shader_parameter("breeze", 0.012 if a[0] == "hedge" else (0.018 if a[0] == "grass" else 0.025))''')
p.write_text(s, encoding="utf-8")

(root / "quality_ambient" / "wind.gdshader").write_text("""shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
uniform sampler2D original_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D original_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec3 emission_color : source_color = vec3(0.0);
uniform float surface_roughness = 0.8;
uniform float normal_amount = 0.5;
uniform bool use_normal = false;
uniform bool ground_cover = false;
uniform float detail = 0.0;
uniform float breeze = 0.025;
varying vec3 stable_position;
void vertex() {
    stable_position = VERTEX;
    float phase = TIME*1.3 + VERTEX.x*0.61 + VERTEX.z*0.43;
    float weight = smoothstep(0.05, 0.95, clamp(UV.y,0.0,1.0));
    // Keep flat lawn geometry fixed; only its surface shade moves.
    if (!ground_cover) {
        VERTEX.x += detail*breeze*weight*(sin(phase)+0.20*sin(phase*3.1));
        VERTEX.z += detail*breeze*weight*0.4*cos(phase*0.83);
    }
}
void fragment() {
    vec3 original = texture(original_color, UV).rgb * tint.rgb;
    float wave = sin(TIME*1.15 + stable_position.x*1.2 + stable_position.z*0.9);
    float shade = 1.0 + detail*0.035*wave;
    ALBEDO = original*shade;
    ROUGHNESS = surface_roughness;
    EMISSION = emission_color;
    if (use_normal) {
        NORMAL_MAP = texture(original_normal, UV).rgb;
        NORMAL_MAP_DEPTH = normal_amount;
    }
}
""", encoding="utf-8")
print("Generic foliage update: existing grass, hedge, leaf and lawn materials; gentle ambient motion; geometry and walls unchanged.")
