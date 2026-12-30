extends SceneTree
## Revisa la casa sola: fotos desde varios lados, la rutina completa y una conversación. Sale con «PRUEBA … bien» o «MAL».
var casa: Node3D
var carpeta := ""
var modo := "fotos"
var mal := 0

func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--foto="):
			carpeta = a.trim_prefix("--foto=")
		if a.begins_with("--modo="):
			modo = a.trim_prefix("--modo=")
	casa = load("res://casa.tscn").instantiate()
	root.add_child(casa)
	_corre.call_deferred()

func revisa(que: String, bien: bool, dato = "") -> void:
	print("PRUEBA ", que, " bien " if bien else " MAL ", dato)
	mal += 0 if bien else 1

func mira(desde: Vector3, hacia: Vector3) -> void:
	casa.visita.position = desde - Vector3(0, 1.42, 0)
	casa.visita.velocity = Vector3.ZERO
	var v := hacia - desde
	casa.giro = Vector2(atan2(-v.x, -v.z), atan2(v.y, Vector2(v.x, v.z).length()))

func foto(n: String, cuadros := 4) -> void:
	for i in cuadros:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(carpeta + "/" + n + ".png")

func hasta(f: Callable, tope: float) -> void:
	var fin := Time.get_ticks_msec() + tope * 1000.0
	while not f.call() and Time.get_ticks_msec() < fin:
		await process_frame

func tecla(k: int, letra := 0) -> void:
	for abajo in [true, false]:
		var t := InputEventKey.new()
		t.keycode = k
		t.physical_keycode = k
		t.unicode = letra if abajo else 0
		t.pressed = abajo
		Input.parse_input_event(t)
		await process_frame
		await process_frame

func escribe(s: String) -> void:
	for i in s.length():
		await tecla(OS.find_keycode_from_string(s[i].to_upper()) if s[i] != " " else KEY_SPACE, s.unicode_at(i))

func _corre() -> void:
	await process_frame
	var e = casa.eclipse
	if modo == "fotos":
		casa.set_physics_process(true)
		for f in [["1-llegada", Vector3(0, 1.6, 12.6), Vector3(0, 1.9, 0)], ["2-casa", Vector3(3.6, 1.7, 3.8), Vector3(-0.8, 1.5, -2)], ["3-adentro", Vector3(0.4, 1.75, -0.7), Vector3(-0.3, 1.0, -7)],
				["4-sillon", Vector3(-1.9, 1.75, -5.6), Vector3(2.2, 0.8, -2.4)], ["5-jardin", Vector3(8.6, 1.7, 1.2), Vector3(-5, 0.9, 8)]]:
			mira(f[1], f[2])
			await foto(f[0])
			print("MEDIDA %s: %d dibujos, %d mil triángulos, %d MB de video" % [f[0], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
		mira(e.global_position + Vector3(0.3, 1.45, 0) + (Vector3(0, 0, -4) - e.global_position).normalized() * Vector3(1.9, 0, 1.9), e.global_position + Vector3(0, 0.85, 0))
		await foto("6-eclipse")
	elif modo == "vida":
		var d := 1.0 / 30.0
		for a in Eclipse.DIA:      # el día entero, sin esperar el reloj: tiene que llegar siempre a su lugar
			casa.hora_fija = a[0] + 0.1
			casa._process(0.0)
			for i in 1500:
				e._process(d)
				if a[1] != "pasear" and e.camino.is_empty() and e.postura == a[1]:
					break
			var fin: bool = e.postura == a[1] or a[1] == "pasear"
			revisa("a las %.1f: %s" % [a[0], a[1]], fin, "%s en %s" % [e.postura, e.position.snappedf(0.01)])
			for i in 30:
				e._process(d)
			var c: Vector3 = Vector3(0, 0, -4) if e.position.z < 0 else Vector3(0, 0, 7)
			var hacia: Vector3 = (c - e.global_position) * Vector3(1, 0, 1)
			mira(e.global_position * Vector3(1, 0, 1) + hacia.normalized() * 1.9 + hacia.normalized().rotated(Vector3.UP, 1.3) * 0.7 + Vector3(0, 1.6, 0), e.global_position + Vector3(0, 0.5 if a[1] == "dormir" else 0.85, 0))
			casa._luz_del_dia()
			await foto("vida-%04.1f-%s" % [a[0], a[1]], 3)
	elif modo == "charla":
		DirAccess.remove_absolute("user://recuerdos.json")
		casa.recuerdos = {"nombre": "", "visitas": 1, "notas": []}
		mira(Vector3(0, 1.45, 2.2), Vector3(0, 1.3, 0.2))
		await foto("c1-puerta", 6)
		revisa("ofrece tocar la puerta", casa.cerca == 0, casa.aviso.text)
		casa._toca_puerta()
		await create_timer(2.2).timeout
		await foto("c2-abre")
		revisa("la puerta se abre", casa.abierta > 0.9)
		mira(e.global_position * Vector3(1, 0, 1) + Vector3(-1.2, 1.55, -0.9), e.global_position + Vector3(0, 1.0, 0))
		for i in 6:
			await process_frame
		revisa("ofrece hablar", casa.cerca == -2, casa.aviso.text)
		casa._empieza()
		await create_timer(2.6).timeout
		await foto("c3-hola")
		casa._manda("me llamo cami")
		revisa("aprende el nombre", casa.recuerdos.nombre == "Cami", casa.recuerdos.nombre)
		casa._manda("¿Por qué la Luna no se cae? $(touch /tmp/casa-mal) \"x\" `touch /tmp/casa-mal`")
		for i in 3000:
			await process_frame
			if not casa.esperando:
				break
		await create_timer(3.0).timeout
		await foto("c4-responde")
		revisa("contesta", casa.dice.text.length() > 10 and not casa.dice.text.begins_with("Perdón"), casa.dice.text)
		revisa("lo escrito no llega a la terminal", not FileAccess.file_exists("/tmp/casa-mal") and not FileAccess.file_exists("user://pregunta.json"))
		casa._manda("mañana tengo una prueba de ciencias")
		for i in 3000:
			await process_frame
			if not casa.esperando:
				break
		casa._termina()
		revisa("se puede ir", not casa.hablando and not casa.panel.visible)
		if casa.hay_ia:
			for i in 600:
				await process_frame
				if not casa.recuerdos.notas.is_empty():
					break
			revisa("anota algo para la otra visita", casa.recuerdos.notas.size() == 1, casa.recuerdos.notas)
		casa._abre_cuaderno()
		await foto("c5-cuaderno")
		casa._borra_recuerdos()
		revisa("se puede borrar", JSON.parse_string(FileAccess.get_file_as_string("user://recuerdos.json")).notas.is_empty())
		casa._cierra(casa.cuaderno)
		casa._mira_telescopio()
		await create_timer(1.6).timeout
		await foto("c6-telescopio")
	elif modo == "camina":      # con teclas de verdad: del jardín a la puerta, adentro, hablar y salir
		casa.recuerdos = {"nombre": "Cami", "visitas": 2, "notas": []}
		root.scaling_3d_scale = 0.3      # sin tarjeta de video van 2 cuadros por segundo: así alcanza el tiempo
		casa.giro = Vector2.ZERO
		await create_timer(0.5).timeout
		Input.action_press("adelante")
		await hasta(func() -> bool: return casa.visita.position.z < 1.3, 14.0)
		Input.action_release("adelante")
		revisa("la puerta cerrada no deja pasar", casa.visita.position.z > 0.0, casa.visita.position)
		await tecla(KEY_E)
		await hasta(func() -> bool: return casa.abierta >= 1.0, 6.0)
		Input.action_press("adelante")
		await hasta(func() -> bool: return casa.visita.position.z < -3.0, 8.0)
		Input.action_release("adelante")
		revisa("se entra caminando", casa.visita.position.z < -2.9 and casa.visita.position.y > 0.08, "%s puerta %.2f, %d cuadros por segundo" % [casa.visita.position, casa.abierta, Engine.get_frames_per_second()])
		var v: Vector3 = e.position - casa.visita.position
		casa.giro = Vector2(atan2(-v.x, -v.z), -0.1)
		Input.action_press("adelante")
		await hasta(func() -> bool: return casa.cerca == -2, 5.0)
		Input.action_release("adelante")
		await tecla(KEY_E)
		revisa("la E abre la charla", casa.hablando)
		await escribe("hola que haces")
		revisa("las letras llegan al cuadro y no mueven a la visita", casa.escribe.text == "hola que haces", casa.escribe.text)
		await tecla(KEY_ENTER)
		revisa("Enter manda y sigue lista para escribir", casa.escribe.text == "" and casa.escribe.is_editing())
		await create_timer(1.5).timeout
		await foto("m1-hablando")
		await tecla(KEY_ESCAPE)
		revisa("Esc termina la charla sin abrir el menú", not casa.hablando and not casa.menu.visible)
		await tecla(KEY_ESCAPE)
		revisa("Esc abre el menú", casa.menu.visible)
		await foto("m2-menu")
		await tecla(KEY_ESCAPE)
		casa.giro = Vector2(PI, 0)
		casa.visita.position = Vector3(0, 0.12, -3.0)
		Input.action_press("adelante")
		await hasta(func() -> bool: return casa.visita.position.z > 13.0, 16.0)
		await create_timer(0.8).timeout
		Input.action_release("adelante")
		revisa("se sale al jardín y la cúpula no deja irse", casa.visita.position.z > 13.0 and casa.visita.position.length() < 14.4, casa.visita.position)
	print("RESULTADO ", "todo bien" if mal == 0 else "MAL: %d" % mal)
	quit(mal)
