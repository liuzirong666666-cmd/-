extends Node3D

var env: Environment
var camera: Camera3D
var wind: ShaderMaterial
var materials: Array[StandardMaterial3D] = []
var info: Label
var angle := 0.0
var orbit := true
var rng := RandomNumberGenerator.new()
var probe: ReflectionProbe
var sun: DirectionalLight3D
var keys: Array[String] = ["plaster", "tile", "granite", "wood"]
var selected_8k := -1

func _ready() -> void:
	rng.seed = 4301
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("79a9d2")
	sky.sky_horizon_color = Color("e8eef2")
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.7
	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-47, -35, 0)
	sun.shadow_enabled = true
	sun.light_angular_distance = 1.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_split_1 = 0.12
	sun.directional_shadow_split_2 = 0.30
	sun.directional_shadow_split_3 = 0.60
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_fade_start = 0.82
	sun.directional_shadow_max_distance = 32.0
	add_child(sun)
	camera = Camera3D.new()
	add_child(camera)
	camera.current = true
	var green := StandardMaterial3D.new()
	green.albedo_color = Color("536e39")
	green.roughness = 0.94
	box(Vector3(16,0.15,16),Vector3(0,-0.075,0),green)
	wind = ShaderMaterial.new()
	wind.shader = preload("res://wind.gdshader")
	var grass := MultiMesh.new()
	grass.transform_format = MultiMesh.TRANSFORM_3D
	grass.mesh = blade(0.34,0.035)
	grass.instance_count = 16000
	for i in range(grass.instance_count):
		var pos := Vector3(rng.randf_range(-7.7,7.7),0,rng.randf_range(-7.7,7.7))
		var scale_value := rng.randf_range(0.55,1.2)
		grass.set_instance_transform(i,Transform3D(Basis(Vector3.UP,rng.randf_range(0,TAU)).scaled(Vector3.ONE*scale_value),pos))
	var g := MultiMeshInstance3D.new()
	g.multimesh = grass
	add_child(g)
	for pos in [Vector3(-4,0,-3),Vector3(4,0,-3),Vector3(0,0,4)]:
		tree(pos)
	for i in range(keys.size()):
		var m := StandardMaterial3D.new()
		var root: String = "res://materials/" + str(keys[i])
		m.albedo_texture = load(root + "_albedo.jpg")
		m.normal_enabled = true
		m.normal_texture = load(root + "_normal.png")
		m.normal_scale = 0.6
		m.roughness_texture = load(root + "_rough.jpg")
		m.roughness = 1.0
		m.ao_enabled = true
		m.ao_texture = load(root + "_ao.jpg")
		m.heightmap_texture = load(root + "_height.jpg")
		m.heightmap_scale = 0.025
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m.uv1_triplanar = false
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3(1.7,1.7,1.7)
		materials.append(m)
		var sphere := SphereMesh.new()
		sphere.radius = 0.55
		sphere.height = 1.1
		sphere.radial_segments = 96
		sphere.rings = 48
		sphere.material = m
		mesh_node(sphere,Vector3(-3.3+2.2*i,1.1,0))
		box(Vector3(1.8,0.5,1.8),Vector3(-3.3+2.2*i,0.25,0),m)
	box(Vector3(4,2.5,0.5),Vector3(0,1.25,-2),materials[0])
	var paving := StandardMaterial3D.new()
	paving.albedo_texture = load("res://materials/paving_albedo.jpg")
	paving.normal_texture = load("res://materials/paving_normal.png")
	paving.normal_enabled = true
	paving.roughness = 1.0
	paving.roughness_texture = load("res://materials/paving_rough.jpg")
	paving.ao_enabled = true
	paving.ao_texture = load("res://materials/paving_ao.jpg")
	paving.uv1_triplanar = true
	paving.uv1_scale = Vector3(2,2,2)
	paving.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	materials.append(paving)
	box(Vector3(5,0.15,2),Vector3(0,0.075,3),paving)
	shrub(Vector3(-4.7,0,2.5))
	shrub(Vector3(4.7,0,2.5))
	probe = ReflectionProbe.new()
	probe.size = Vector3(12,7,12)
	probe.position = Vector3(0,2,0)
	add_child(probe)
	build_ui()
	quality(7)
func mesh_node(m: Mesh,pos: Vector3) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	add_child(n)
	n.position = pos
	return n
func box(size: Vector3,pos: Vector3,m: Material) -> void:
	var b := BoxMesh.new()
	b.size = size
	b.material = m
	mesh_node(b,pos)
func blade(h: float,w: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_material(wind)
	for i in range(6):
		var a := float(i)/6.0
		var b := float(i+1)/6.0
		var l0 := Vector3(-w*(1-a),a*h,0.1*a*a)
		var r0 := Vector3(w*(1-a),a*h,0.1*a*a)
		var l1 := Vector3(-w*(1-b),b*h,0.1*b*b)
		var r1 := Vector3(w*(1-b),b*h,0.1*b*b)
		for v in [l0,r0,l1,r0,r1,l1]:
			st.set_uv(Vector2(v.x/(w*2)+0.5,v.y/h))
			st.add_vertex(v)
	st.generate_normals()
	return st.commit()
func tree(pos: Vector3) -> void:
	var trunk := CylinderMesh.new()
	trunk.top_radius = 0.1
	trunk.bottom_radius = 0.23
	trunk.height = 2.8
	trunk.radial_segments = 32
	var bark := StandardMaterial3D.new()
	bark.albedo_color = Color("725540")
	bark.roughness = 0.9
	trunk.material = bark
	mesh_node(trunk,pos+Vector3(0,1.4,0))
	var leaves := MultiMesh.new()
	leaves.transform_format = MultiMesh.TRANSFORM_3D
	leaves.mesh = leaf_mesh(0.28,0.12)
	leaves.instance_count = 2700
	for i in range(leaves.instance_count):
		var dir := Vector3(rng.randfn(),rng.randfn(),rng.randfn()).normalized()
		var local := dir*pow(rng.randf(),1.0/3.0)*1.5
		local.y *= 0.75
		var b := Basis(Vector3.UP,rng.randf_range(0,TAU))*Basis(Vector3.RIGHT,rng.randf_range(-0.9,0.9))
		leaves.set_instance_transform(i,Transform3D(b,local+Vector3(0,3.0,0)))
	var n := MultiMeshInstance3D.new()
	n.multimesh = leaves
	add_child(n)
	n.position = pos
func leaf_mesh(length: float,width: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_material(wind)
	for row in range(8):
		for col in range(4):
			for corner in [Vector2(0,0),Vector2(1,0),Vector2(0,1),Vector2(1,0),Vector2(1,1),Vector2(0,1)]:
				var t: float = (float(row)+corner.y)/8.0
				var u: float = (float(col)+corner.x)/4.0
				var side := 2.0*u-1.0
				var profile := maxf(0.015,pow(maxf(0.0,sin(PI*t)),0.8))
				st.set_uv(Vector2(u,t))
				st.add_vertex(Vector3(side*width*0.5*profile,length*t,length*(0.23*t*t-0.09*absf(side)*profile)))
	st.generate_normals()
	return st.commit()
func shrub(pos: Vector3) -> void:
	var leaves := MultiMesh.new()
	leaves.transform_format = MultiMesh.TRANSFORM_3D
	leaves.mesh = leaf_mesh(0.16,0.08)
	leaves.instance_count = 4200
	for i in range(leaves.instance_count):
		var direction := Vector3(rng.randfn(),rng.randfn(),rng.randfn()).normalized()
		var local := direction*pow(rng.randf(),0.18)*0.8
		local.y = local.y*0.55+0.55
		var b := Basis(Vector3.UP,rng.randf_range(0,TAU))*Basis(Vector3.RIGHT,rng.randf_range(-1.2,1.2))
		leaves.set_instance_transform(i,Transform3D(b,local))
	var n := MultiMeshInstance3D.new()
	n.multimesh = leaves
	add_child(n)
	n.position = pos
func build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := VBoxContainer.new()
	layer.add_child(panel)
	panel.position = Vector2(16,16)
	var title := Label.new()
	title.text = "无限极致 · 独立材质测试"
	panel.add_child(title)
	var q := OptionButton.new()
	for t in ["流畅","标准","高清","超高","原生高清","极致","最终","无限极致 · 原生1:1"]:
		q.add_item(t)
	q.select(7)
	q.item_selected.connect(quality)
	panel.add_child(q)
	var label := Label.new()
	label.text = "微风强度"
	panel.add_child(label)
	var slider := HSlider.new()
	slider.min_value = 0.0
	slider.max_value = 0.3
	slider.step = 0.005
	slider.value = 0.09
	slider.value_changed.connect(func(v: float): wind.set_shader_parameter("strength",v))
	panel.add_child(slider)
	var toggle := CheckButton.new()
	toggle.text = "自动环绕"
	toggle.button_pressed = true
	toggle.toggled.connect(func(v: bool): orbit = v)
	panel.add_child(toggle)
	var tex := OptionButton.new()
	for t in ["2K常驻材质","8K白墙颜色","8K瓷砖颜色","8K花岗岩颜色","8K木纹颜色"]:
		tex.add_item(t)
	tex.item_selected.connect(select_8k)
	panel.add_child(tex)
	info = Label.new()
	panel.add_child(info)
func select_8k(i: int) -> void:
	if selected_8k >= 0:
		materials[selected_8k].albedo_texture = load("res://materials/"+keys[selected_8k]+"_albedo.jpg")
	selected_8k = i-1
	if selected_8k >= 0:
		materials[selected_8k].albedo_texture = load("res://materials/"+keys[selected_8k]+"_8k.jpg")
func quality(i: int) -> void:
	var vp := get_viewport()
	var scales := [0.65,0.85,1.0,1.0,1.0,1.0,1.0,1.0]
	var levels := [0,0,1,1,2,2,3,3]
	var method := RenderingServer.get_current_rendering_method()
	var forward := method == "forward_plus"
	vp.scaling_3d_scale = scales[i] if method != "gl_compatibility" else 1.0
	vp.msaa_3d = levels[i]
	env.ssr_enabled = forward and i >= 5
	env.ssao_enabled = forward and i >= 4
	env.ssil_enabled = forward and i >= 7
	env.sdfgi_enabled = forward and i >= 7
	env.volumetric_fog_enabled = forward and i >= 6
	env.volumetric_fog_density = 0.012
	env.volumetric_fog_albedo = Color("e4ebf1")
	env.glow_enabled = method != "gl_compatibility" and i >= 5
	env.glow_intensity = 0.25
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.94
	vp.use_taa = forward and i >= 6
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if method != "gl_compatibility" and i >= 3 and not vp.use_taa else Viewport.SCREEN_SPACE_AA_DISABLED
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if i >= 4 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	probe.visible = i >= 4
	for m in materials:
		m.normal_enabled = i >= 2
		m.ao_enabled = i >= 2
		m.heightmap_enabled = forward and i >= 6 and m.heightmap_texture != null and not m.uv1_triplanar
	info.text = "请求比例：%d%% | MSAA：%s\n渲染器：%s\nSSR：%s | SSAO：%s | GI：%s\n体积雾：%s | TAA：%s" % [int(vp.scaling_3d_scale*100), ["关闭","2x","4x","8x"][levels[i]],method,"开" if env.ssr_enabled else "关","开" if env.ssao_enabled else "关","开" if env.sdfgi_enabled else "关","开" if env.volumetric_fog_enabled else "关","开" if vp.use_taa else "关"]
func _process(delta: float) -> void:
	if orbit:
		angle += delta*0.12
	camera.position = Vector3(sin(angle)*10,4.5,cos(angle)*10)
	camera.look_at(Vector3(0,1,0))
