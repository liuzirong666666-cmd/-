shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec4 base_color : source_color = vec4(0.22,0.40,0.12,1.0);
uniform float wind_strength : hint_range(0.0, 1.0) = 0.09;
uniform float wind_speed : hint_range(0.0, 5.0) = 1.25;
uniform float flutter : hint_range(0.0, 0.2) = 0.028;
uniform float sway_height = 0.45;
varying float blade_height;
varying float tint_variation;
void vertex() {
    vec3 world = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
    float h = clamp(VERTEX.y / max(sway_height,0.01),0.0,1.0);
    float t = TIME * wind_speed;
    float wave = sin(t + world.x * 0.75 + world.z * 0.39);
    float gust = sin(t * 0.41 + world.z * 0.16);
    float fine = sin(t * 4.7 + world.x * 3.1 + world.z * 4.3);
    VERTEX.x += h*h*(wind_strength*(0.65*wave+0.35*gust)+flutter*fine);
    VERTEX.z += h*h*wind_strength*0.28*sin(t*0.83+world.z*0.61);
    blade_height = h;
    vec3 origin = MODEL_MATRIX[3].xyz;
    tint_variation = fract(sin(dot(origin.xz,vec2(12.9898,78.233))) * 43758.5453);
}
void fragment() {
    float grain = sin(UV.x*120.0)*sin(UV.y*42.0);
    float vein = 1.0-smoothstep(0.006,0.045,abs(UV.x-0.5));
    float side_veins = pow(max(0.0,cos(UV.y*45.0-abs(UV.x-0.5)*16.0)),14.0);
    ALBEDO = base_color.rgb * (0.72 + 0.26*blade_height + 0.20*tint_variation + 0.025*grain + 0.08*vein + 0.035*side_veins);
    ROUGHNESS = 0.73;
    METALLIC = 0.0;
    BACKLIGHT = base_color.rgb * 0.18;
}
