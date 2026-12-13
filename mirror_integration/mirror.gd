extends Control
# Noncombat standalone integration. Not the original campus scene.
# Adapted interfaces: chafmere HUD.gd; TheDahoom fps_counter.gd;
# r0401 camera.gd; gamespice gs_npc_pacer.gd; jordi04 ENetLobbyBackend.gd.
class StatusHUD:
	extends Label
	func set_status(items: Array[String]) -> void:
		text = ""
		for item in items:
			text += "\n" + item
class FrameCounter:
	extends Label
	func _process(_delta: float) -> void:
		text = "帧率 " + str(Engine.get_frames_per_second())
class MirrorPacer:
	extends RefCounted
	var since := 0
	var owed := 0.0
	var every := 4
	func advance(delta: float) -> float:
		since += 1
		owed += delta
		if since < every:
			return -1.0
		var elapsed := owed
		since = 0
		owed = 0.0
		return elapsed
class Orbit:
	extends Node3D
	var yaw := 0.0
	var zoom := 4.0
	func drag(relative: Vector2) -> void:
		yaw -= relative.x / 2.0
		zoom = clampf(zoom + relative.y / 200.0, 2.5, 7.0)
		rotation_degrees.y = yaw
		$Camera.position.z = zoom
	func reset_view() -> void:
		yaw = 0.0
		zoom = 4.0
		rotation_degrees.y = yaw
		$Camera.position.z = zoom
class Room:
	extends RefCounted
	const DEFAULT_PORT := 7777
	func create_peer(host: bool, address: String = "127.0.0.1", port: int = DEFAULT_PORT) -> ENetMultiplayerPeer:
		var peer := ENetMultiplayerPeer.new()
		var err: Error
		if host:
			err = peer.create_server(port, 4)
		else:
			err = peer.create_client(address, port)
		if err != OK:
			return null
		return peer

var hud := StatusHUD.new()
var pacer := MirrorPacer.new()
var room := Room.new()
var orbit := Orbit.new()
var mirror: MeshInstance3D
var elapsed := 0.0
var score := 0
var best := 0
var target := 0
var status := "准备"
var address: LineEdit
var peer: ENetMultiplayerPeer
var preview: SubViewportContainer
var choices: Array[Button] = []

func _ready() -> void:
	var settings := ConfigFile.new()
	if settings.load("user://mirror_records.cfg") == OK:
		best = int(settings.get_value("records", "best", 0))
	var root := VBoxContainer.new()
	add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 8)
	var header := Label.new()
	header.text = "镜像循环 · 超越自己"
	header.add_theme_font_size_override("font_size", 30)
	root.add_child(header)
	root.add_child(FrameCounter.new())
	root.add_child(hud)
	preview = SubViewportContainer.new()
	preview.stretch = true
	preview.custom_minimum_size = Vector2(0, 200)
	preview.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(preview)
	var viewport := SubViewport.new()
	viewport.own_world_3d = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	preview.add_child(viewport)
	var world := Node3D.new()
	viewport.add_child(world)
	world.add_child(orbit)
	var camera := Camera3D.new()
	camera.name = "Camera"
	camera.position = Vector3(0, 0, 4)
	orbit.add_child(camera)
	camera.current = true
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-40, -35, 0)
	world.add_child(light)
	mirror = MeshInstance3D.new()
	mirror.mesh = SphereMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("67c6d7")
	material.emission_enabled = true
	material.emission = Color("22566b")
	mirror.material_override = material
	world.add_child(mirror)
	preview.gui_input.connect(_preview_input)
	var row := HBoxContainer.new()
	root.add_child(row)
	for i in range(4):
		var b := Button.new()
		b.text = str(i + 1)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(b)
		b.pressed.connect(_choose.bind(i))
		choices.append(b)
	var actions := HBoxContainer.new()
	root.add_child(actions)
	_button(actions, "开始新挑战", _restart)
	_button(actions, "重置视角", orbit.reset_view)
	address = LineEdit.new()
	address.placeholder_text = "局域网主机地址"
	address.text = "127.0.0.1"
	actions.add_child(address)
	_button(actions, "创建房间", _connect_room.bind(true))
	_button(actions, "加入房间", _connect_room.bind(false))
	_button(actions, "离开", _leave)
	multiplayer.connected_to_server.connect(func(): status = "房间已连接")
	multiplayer.connection_failed.connect(func(): status = "连接失败"; _leave())
	multiplayer.server_disconnected.connect(func(): _leave())
	_restart()

func _button(parent: Node, title: String, action: Callable) -> void:
	var b := Button.new()
	b.text = title
	parent.add_child(b)
	b.pressed.connect(action)

func _preview_input(event: InputEvent) -> void:
	if event is InputEventScreenDrag:
		orbit.drag(event.relative)
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		orbit.drag(event.relative)

func _restart() -> void:
	score = 0
	target = randi_range(0, 3)
	status = "选择数字 " + str(target + 1)

func _choose(i: int) -> void:
	if i == target:
		score += 1
		if score > best:
			best = score
			var cfg := ConfigFile.new()
			cfg.set_value("records", "best", best)
			cfg.save("user://mirror_records.cfg")
		target = randi_range(0, 3)
		status = "选择数字 " + str(target + 1)
	else:
		status = "再试一次：选择 " + str(target + 1)

func _process(delta: float) -> void:
	var tick := pacer.advance(delta)
	if tick >= 0.0 and is_instance_valid(mirror):
		elapsed += tick
		mirror.scale = Vector3.ONE * (1.0 + 0.08 * sin(elapsed * 3.0))
	hud.set_status(["当前记录：%d / 最佳：%d" % [score, best], status])

func _connect_room(host: bool) -> void:
	_leave()
	peer = room.create_peer(host, address.text.strip_edges())
	if peer == null:
		status = "房间创建失败"
		return
	multiplayer.multiplayer_peer = peer
	status = "房间已创建" if host else "正在连接"

func _leave() -> void:
	if peer != null:
		peer.close()
		multiplayer.multiplayer_peer = null
		peer = null
	status = "已离开房间"

func _exit_tree() -> void:
	if peer != null:
		peer.close()
