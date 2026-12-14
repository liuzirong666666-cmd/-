shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform float strength = 0.09;
varying float h;
void vertex() {
 vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
 h=clamp(UV.y,0.0,1.0);
 VERTEX.x+=h*h*strength*(sin(TIME*1.25+w.x*.75+w.z*.39)+.22*sin(TIME*4.7+w.x*3.1));
 VERTEX.z+=h*h*strength*.28*sin(TIME*.83+w.z*.61);
}
void fragment(){
 ALBEDO=mix(vec3(.12,.26,.055),vec3(.35,.52,.12),h);
 ROUGHNESS=.73;
 BACKLIGHT=vec3(.08,.12,.025);
}