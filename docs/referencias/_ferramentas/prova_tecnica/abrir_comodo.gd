extends Node
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var pasta: String = a[0]; var sala: String = a[1]; var saida: String = a[2]
	var doc := GLTFDocument.new(); var st := GLTFState.new()
	assert(doc.append_from_file(pasta + "/" + sala + ".glb", st) == OK)
	var cena := doc.generate_scene(st)
	var vp := SubViewport.new(); vp.size = Vector2i(960, 540) if a.size() > 3 and a[3] == "960" else Vector2i(640, 360)
	vp.own_world_3d = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(vp)
	vp.add_child(cena)
	var m := ShaderMaterial.new(); m.shader = load("res://comodo.gdshader")
	for n in ["cor", "luz"]:
		var im := Image.load_from_file(pasta + "/" + sala + "_" + n + ".png")
		if n == "cor": im.generate_mipmaps()
		m.set_shader_parameter(n, ImageTexture.create_from_image(im))
	for x in cena.find_children("*", "MeshInstance3D", true, false): x.material_override = m
	var cam: Camera3D = cena.find_children("*", "Camera3D", true, false)[0]
	cam.current = true
	print("camera fov ", cam.fov, " pos ", cam.global_position)
	var tr := TextureRect.new(); tr.texture = vp.get_texture()
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_SCALE
	var f := ShaderMaterial.new(); f.shader = load("res://cctv.gdshader"); tr.material = f; add_child(tr)
	tr.position = Vector2.ZERO; tr.size = Vector2(1280, 720)
	var amb := float(a[4]) if a.size() > 4 else 0.34
	m.set_shader_parameter("ganho", float(a[5]) if a.size() > 5 else 3.2)
	for modo in [["normal", Vector3(amb, 1, 1), 0.0], ["apagada", Vector3(amb * 0.35, 0.0, 0.0), 0.0], ["infra", Vector3(amb, 0, 0), 1.0]]:
		m.set_shader_parameter("grupos", modo[1]); m.set_shader_parameter("infra", modo[2])
		for i in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(saida + "_" + modo[0] + ".png")
	get_tree().quit()
