extends SceneTree
## Revisa la casa sola: fotos, la rutina, una conversación, las tareas, la casa propia y caminar con teclas. Sale con «PRUEBA … bien» o «MAL».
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

## Pasa el tiempo sin esperar el reloj
func pasa(segundos: float, cada := Callable()) -> void:
	for i in int(segundos * 30.0):
		if cada.is_valid() and cada.call():
			return
		casa.eclipse._process(1.0 / 30.0)
		casa.tuerca._process(1.0 / 30.0)

## La visita camina por una lista de lugares, con Eclipse detrás; devuelve si alguna vez atravesó una pared
func pasea(lugares: Array) -> bool:
	var pared := false
	for l in lugares:
		while casa.visita.position.distance_to(l) > 0.12:
			casa.visita.position += (l - casa.visita.position).limit_length(3.0 / 30.0)
			for i in 2:
				casa.eclipse._process(1.0 / 60.0)
			casa.tuerca._process(1.0 / 30.0)
			var e: Vector3 = casa.eclipse.position
			for c in [[Vector3(0, 0, -4), 4.0, Vector3(0, 0, 0)], [casa.mia.casa.position, MiCasa.R, casa.mia.casa.to_global(Vector3(0, 0, MiCasa.R))]]:
				if absf(Vector2(e.x - c[0].x, e.z - c[0].z).length() - c[1]) < 0.12 and Vector2(e.x - c[2].x, e.z - c[2].z).length() > 0.75:
					pared = true
	await process_frame
	return pared

## Se para frente a una cosa, la mira y aprieta E como lo haría una persona
func aprieta(donde: Vector3, desde: Vector3, texto: String) -> bool:
	mira(desde * Vector3(1, 0, 1) + Vector3(0, 1.45, 0), donde)
	casa.visita.rotation.y = casa.giro.x
	casa.camara.rotation.x = casa.giro.y
	casa.p.titulo.visible = false
	casa._que_hay_cerca()
	var bien: bool = texto in casa.p.aviso.text and casa.p.aviso.visible
	if not bien:
		print("  esperaba «%s» y dice «%s»" % [texto, casa.p.aviso.text])
	var t := InputEventKey.new()
	t.keycode = KEY_E
	t.physical_keycode = KEY_E
	t.pressed = true
	casa._unhandled_input(t)
	return bien

func _corre() -> void:
	await process_frame
	var e = casa.eclipse
	var p = casa.p
	if modo == "fotos":
		for f in [["1-llegada", Vector3(0, 1.6, 12.6), Vector3(0, 1.9, 0)], ["2-casa", Vector3(3.6, 1.7, 3.8), Vector3(-0.8, 1.5, -2)], ["3-adentro", Vector3(0.4, 1.75, -0.7), Vector3(-0.3, 1.0, -7)],
				["4-sillon", Vector3(-1.9, 1.75, -5.6), Vector3(2.2, 0.8, -2.4)], ["5-jardin", Vector3(8.6, 1.7, 1.2), Vector3(-5, 0.9, 8)], ["6-tunel", Vector3(13.2, 1.5, 0), Vector3(25, 1.3, -0.5)], ["7-la-tuya", Vector3(24, 1.6, 3.6), Vector3(31, 1.4, -2.5)]]:
			mira(f[1], f[2])
			await foto(f[0])
			print("MEDIDA %s: %d dibujos, %d mil triángulos, %d MB de video" % [f[0], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
		mira(e.global_position + Vector3(0.3, 1.45, 0) + (Vector3(0, 0, -4) - e.global_position).normalized() * Vector3(1.9, 0, 1.9), e.global_position + Vector3(0, 0.85, 0))
		await foto("8-eclipse")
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
			e.hablando = false
			for i in 30:
				e._process(d)
			var c: Vector3 = Vector3(0, 0, -4) if e.position.z < 0 else Vector3(0, 0, 7)
			var hacia: Vector3 = (c - e.global_position) * Vector3(1, 0, 1)
			mira(e.global_position * Vector3(1, 0, 1) + hacia.normalized() * 1.9 + hacia.normalized().rotated(Vector3.UP, 1.3) * 0.7 + Vector3(0, 1.6, 0), e.global_position + Vector3(0, 0.5 if a[1] == "dormir" else 0.85, 0))
			casa.mundo.luz_del_dia(casa.hora)
			await foto("vida-%04.1f-%s" % [a[0], a[1]], 3)
	elif modo == "charla":
		await hasta(func() -> bool: return casa.estado.has("ia"), 12.0)
		revisa("el puente contesta y hay IA", casa.estado.get("ia", "") == "liviana", casa.estado)
		mira(Vector3(0, 1.45, 2.2), Vector3(0, 1.3, 0.2))
		await foto("c1-puerta", 6)
		revisa("ofrece tocar la puerta", casa.cerca == 0, p.aviso.text)
		casa._toca_puerta()
		await create_timer(2.2).timeout
		revisa("la puerta se abre", casa.abierta > 0.9)
		mira(e.global_position * Vector3(1, 0, 1) + Vector3(-1.2, 1.55, -0.9), e.global_position + Vector3(0, 1.0, 0))
		for i in 6:
			await process_frame
		revisa("ofrece hablar", casa.cerca == -2, p.aviso.text)
		casa._empieza()
		await create_timer(2.0).timeout
		await foto("c3-hola")
		casa._manda("me llamo cami")
		revisa("aprende el nombre", casa.recuerdos.nombre == "Cami", casa.recuerdos.nombre)
		revisa("la casa nueva lleva su nombre", casa.mia.letrero.text == "Cami")
		casa._manda("¿Por qué la Luna no se cae? $(touch /tmp/casa-mal) \"x\" `touch /tmp/casa-mal`")
		var antes := Time.get_ticks_msec()
		await hasta(func() -> bool: return casa.llego != "" and not casa.esperando, 10.0)
		var primera := Time.get_ticks_msec() - antes
		revisa("empieza a mostrar antes de que termine", not casa.completo, "%d ms, «%s»" % [primera, casa.llego])
		await hasta(func() -> bool: return casa.completo, 10.0)
		await create_timer(1.5).timeout
		await foto("c4-responde")
		revisa("contesta entero y sin emojis ni marcas", p.dice.text.begins_with("Mmm, buena pregunta. Yo creo"), p.dice.text)
		revisa("lo escrito no llega a la terminal", not FileAccess.file_exists("/tmp/casa-mal"))
		casa._manda("esto lo corto")
		casa._manda("mañana tengo una prueba de ciencias")
		await hasta(func() -> bool: return casa.completo and "ciencias" in casa.llego, 10.0)
		revisa("si se escribe otra cosa, contesta lo último", "ciencias" in casa.llego, casa.llego)
		casa._manda("abrázame porfa")
		revisa("escrito también da un abrazo", e.gesto == "abraza", e.gesto)
		await hasta(func() -> bool: return casa.completo, 10.0)
		await foto("c4b-abrazo", 10)
		casa._hace("choca", "¡Chócala!")
		revisa("los botones contestan al tiro", p.dice.text in Frases.CONTESTA["choca"] and casa.completo, p.dice.text)
		casa._termina()
		revisa("se puede ir", not casa.hablando and not p.panel.visible)
		await hasta(func() -> bool: return not casa.recuerdos.notas.is_empty(), 10.0)
		revisa("anota algo para la otra visita", casa.recuerdos.notas.size() == 1, casa.recuerdos.notas)
		casa._abre_cuaderno()
		await foto("c5-cuaderno")
		casa._borra_recuerdos()
		var g = JSON.parse_string(FileAccess.get_file_as_string("user://recuerdos.json"))
		revisa("se puede borrar", g.notas.is_empty() and g.nombre == "" and g.juntos.is_empty())
		casa._cierra(p.cuaderno)
		casa._ajustes()
		await foto("c7-ajustes")
		casa._cierra(p.ajustes)
		casa._mira_telescopio()
		await create_timer(1.6).timeout
		await foto("c6-telescopio")
		var pid: int = casa.puente.pid
		casa.puente.cierra()
		var quedan := []
		OS.execute("pgrep", ["-af", "python3.*prueba-motor.py.*" + OS.get_environment("CASA_MODELO")], quedan)
		revisa("al salir no queda nada encendido", not OS.is_process_running(pid) and Array(quedan[0].split("\n", false)).all(func(x: String) -> bool: return "sh -c" in x), quedan)
	elif modo == "ayuda":      # las cuatro tareas, de a una, apretando E donde toca
		casa.recuerdos.nombre = "Cami"
		casa.set_physics_process(false)
		casa.estado = {}
		Engine.time_scale = 4.0
		var orden := []
		for vez in 4:
			var o: String = casa.tareas.propone()
			if o == "" and vez == 3:      # Tuerca se pierde otro día
				casa.recuerdos.dia = {}
				o = "busca"
			orden.append(o)
			casa._empieza() if vez == 0 else null
			if vez == 0:
				casa._hace("ayuda", "¿Te ayudo en algo?")
				revisa("acepta la ayuda", casa.tareas.actual == o and p.dice.text == Tareas.TEXTO[o][1], p.dice.text)
				await foto("a0-acepta", 10)
				casa._termina(false)
			else:
				casa.tareas.empieza(o)
			var sacada := false
			for n in 24:
				if casa.tareas.actual == "":
					break
				var l: Array = casa.tareas.cosas
				if l.is_empty():
					pasa(0.5)
					await create_timer(0.5).timeout
					continue
				var c: Array = l[0]
				var d: Vector3 = (Vector3(0, 0, c[0].z) if absf(c[0].x) < 5.0 and c[0].z > 3.0 else (Vector3(0, 0, -4) if c[0].z < -2.0 and absf(c[0].x) < 4.0 else (MiCasa.CENTRO if c[0].x > 14.0 else Vector3(0, 0, 5)))) - c[0]
				var bien := await aprieta(c[0], c[0] + (d * Vector3(1, 0, 1)).normalized() * 1.1, c[2])
				if not bien:
					revisa(o + ": " + c[2], false)
				if not sacada:
					sacada = true
					await foto("a-%s" % o, 3)
				if o == "busca":      # lo lleva de vuelta
					pasa(2.0)
					casa.visita.position = casa.eclipse.position + Vector3(0, 0, 1.5)
					casa.tuerca.position = casa.visita.position + Vector3(0.5, 0, 0.5)
				pasa(1.0)
				await create_timer(1.1).timeout
			revisa("termina «%s»" % o, casa.tareas.actual == "" and o in casa.tareas.dia().hechas)
			await create_timer(0.8).timeout
			await foto("a-%s-listo" % o, 3)
			await create_timer(6.5).timeout
			revisa("regala algo por ayudar", casa.mia.datos.regalos.size() == mini(8, vez + 1), casa.mia.datos.regalos)
		revisa("hizo las cuatro", orden.size() == 4 and "piezas" in orden and "busca" in orden and casa.tuerca.vivo, orden)
		revisa("lo recuerda y son más amigos", casa.recuerdos.juntos.size() >= 5 and int(casa.recuerdos.amistad) >= 8, casa.recuerdos.juntos)
		casa.recuerdos.dia = {}
		casa.hora_fija = 1.0
		casa.hora = 1.0
		casa.hablando = true
		revisa("de madrugada tiene sueño y dice que no", casa._accion("invita")[0] in Frases.CONTESTA["sueño"] and not e.sigue)
	elif modo == "micasa":
		casa.recuerdos.nombre = "Cami"
		casa.estado = {}
		casa.set_physics_process(false)
		casa.set_process(false)
		for k in MiCasa.PUESTOS:
			casa._pone(k, 0, randi() % 10)
		casa._elige("asiento")
		mira(casa.mia.lugar(Vector3(-0.6, 1.45, -0.6)), casa.mia.lugar(Vector3(1.75, 0.5, 1.0)))
		casa._physics_process(0.0)
		await foto("t1-elige")
		casa._pone("asiento", 1, 7)
		casa._pone("asiento", 2, 7)
		revisa("cambia el mueble y queda guardado", casa.mia.nombre("asiento") == "Mecedora" and int(JSON.parse_string(FileAccess.get_file_as_string("user://recuerdos.json")).casa.muebles.asiento[1]) == 7)
		casa._pone("asiento", 0, 7)
		casa._que_elija("planta")
		revisa("Eclipse elige algo que se puede", casa.mia.puede("planta", int(casa.mia.datos.muebles.planta[0])))
		casa._pinta()
		casa.mia.datos.pinturas["techo"] = "ff9ecb"
		casa.mia.pinta()
		mira(Vector3(24.4, 1.6, 2.6), Vector3(31, 1.5, -2.2))
		casa._physics_process(0.0)
		await foto("t2-pinta")
		casa._cierra(p.elige)
		var q: Vector3 = casa.mia.nodos["asiento"].to_global(Vector3(0, 0.6, 0))
		revisa("se puede sentar", await aprieta(q, casa.mia.lugar(Vector3(0.6, 0, 0.2)), "Sentarte") and not casa.posado.is_empty())
		casa._levanta()
		# lo invita: del taller a su casa, siguiendo a la visita sin atravesar nada
		casa.hora = 10.0
		casa.hora_fija = 10.0
		e.ubicar(10.0)
		casa.visita.position = Vector3(0, 0.12, -4.6)
		casa._empieza()
		casa._hace("invita", "¿Quieres venir a mi casa?")
		revisa("acepta la invitación", e.sigue and p.dice.text in Frases.CONTESTA["invita"], p.dice.text)
		casa._termina(false)
		var f: Vector3 = casa.mia.casa.to_global(Vector3(0, 0, MiCasa.R + 1.4))
		casa.recuerdos.tuerca = true
		casa.tuerca.despierta(e.position + Vector3(0.6, 0, 0.6), e)
		var choco: bool = await pasea([Vector3(0, 0.12, -1.5), Vector3(0, 0, 2.2), Vector3(4.6, 0, 1.3), Vector3(13.4, 0, 0), Vector3(21.2, 0, 0), Vector3(f.x, 0, f.z), casa.mia.lugar(Vector3(0, 0, 2.2)), casa.mia.lugar(Vector3(-0.7, 0, -0.9))])
		pasa(5.0)
		casa._acompaña(0.1)
		revisa("Eclipse entra a su casa", casa.mia.adentro(e.position) and e.position.distance_to(casa.visita.position) < 2.4, e.position)
		revisa("no atraviesa paredes", not choco)
		revisa("Tuerca también llega", casa.tuerca.position.distance_to(e.position) < 2.5, casa.tuerca.position)
		revisa("opina de la casa", "Eclipse: " in p.subtitulo.text and casa.visito, p.subtitulo.text)
		mira(casa.visita.position + Vector3(0, 1.3, 0), e.position + Vector3(0, 0.8, 0))
		casa._physics_process(0.0)
		await foto("t3-de-visita", 6)
		casa._accion("queda")
		pasa(60.0, func() -> bool: return e.postura == "arreglar")
		revisa("después vuelve solo a lo suyo", e.postura == "arreglar", e.position)
		# la visita sorpresa
		casa.visito = false
		casa.recuerdos.amistad = 5
		casa.visita.position = casa.mia.lugar(Vector3(0, 0, 1.5))
		casa.toco = 44.9
		casa._acompaña(0.5)
		revisa("un día llega con un regalo", casa.viene != "", casa.viene)
		pasa(60.0, func() -> bool: return e.camino.is_empty())
		casa._acompaña(0.5)
		casa.visita.position = casa.mia.casa.to_global(Vector3(0.9, 0, MiCasa.R + 2.6))
		casa._acompaña(0.5)
		revisa("toca y lo entrega", casa.viene == "" and casa.mia.datos.regalos.size() == 1, casa.mia.datos.regalos)
		mira(casa.visita.position + Vector3(0, 1.45, 0), e.position + Vector3(0, 0.8, 0))
		casa._physics_process(0.0)
		pasa(1.0)
		await foto("t4-regalo", 3)
	elif modo == "siente":      # lo que siente, y que las reglas no se adelanten a lo que le quisieron decir
		var mal := []
		for x in [["mi papá perdió el trabajo", ""], ["no tengo plata", ""], ["no quiero bailar", ""], ["ayer fui a bailar", ""], ["ayudé a mi hermana", ""], ["me da miedo saltar", ""], ["un abrazo grande le di a mi mamá", ""], ["quédate callado", ""], ["mi profe me dijo siéntate", ""], ["espera un poco", ""],
				["¡Abrázame, porfa!", "abraza"], ["oye eclipse, ¿te ayudo en algo?", "ayuda"], ["¿Quieres venir a mi casa?", "invita"], ["ya, no me sigas más", "queda"], ["¡Bailemos!", "baila"], ["¿tienes trabajo para mí?", "trabajo"], ["Chócala", "choca"], ["acompáñame un rato", "sigue"], ["dame un abrazo po", "abraza"], ["ya ahora si, bailemos", "baila"], ["no me sigas, quédate acá", "queda"], ["te ayudo en algo a ti?", "ayuda"], ["hola, me siento mal", ""]]:
			if Frases.pedido(x[0]) != x[1]:
				mal.append([x[0], Frases.pedido(x[0])])
		revisa("entiende qué es un pedido y qué no", mal.is_empty(), mal)
		mal = []
		for x in [["eres tonto", "dolido"], ["no eres tonto", ""], ["perdón, era broma", "cariñoso"], ["se murió mi perrito", "preocupado"], ["no estoy triste", ""], ["me saqué un 7 en mate", "orgulloso"], ["te quiero mucho", "cariñoso"], ["qué hora es", ""]]:
			if Frases.siente(x[0]) != x[1]:
				mal.append([x[0], Frases.siente(x[0])])
		revisa("sin IA también reconoce lo que le dicen", mal.is_empty(), mal)
		casa.recuerdos.merge({"nombre": "Cami", "visitas": 2, "antes": Time.get_unix_time_from_system() - 9000.0, "siente": {"que": "preocupado", "cuando": Time.get_unix_time_from_system() - 9000.0}}, true)
		await hasta(func() -> bool: return casa.estado.has("ia"), 12.0)
		casa.visita.position = e.global_position + Vector3(0.9, 0, 0.9)
		mira(e.global_position * Vector3(1, 0, 1) + Vector3(-0.9, 1.45, -0.9), e.global_position + Vector3(0, 1.1, 0))
		casa._empieza()
		revisa("se acuerda de cómo quedó", "pensando en lo que me contaste" in casa.llego and not casa.recuerdos.has("siente"), casa.llego)
		var ve := {}
		for x in [["eres tonto", "dolido"], ["ya perdon, no quise", "cariñoso"], ["me saque un siete", "orgulloso"], ["se murio mi gato", "triste"], ["vi un fantasma", "asustado"]]:
			casa._manda(x[0])
			await hasta(func() -> bool: return casa.completo and not casa.esperando, 10.0)
			await create_timer(1.6).timeout
			ve[x[1]] = e.emocion
			revisa("siente " + x[1], e.emocion == x[1] and x[1] in p.quien.text and "<" not in casa.llego and "|" not in casa.llego, [p.quien.text, casa.llego.left(40)])
			await foto("s-" + x[1])
		casa._manda("te puedo echar una mano con lo que sea")
		await hasta(func() -> bool: return casa.completo and not casa.esperando, 10.0)
		revisa("lo que la IA entendió también se hace", casa.tareas.actual != "" and Tareas.TEXTO[casa.tareas.actual][1] in casa.llego, [casa.tareas.actual, casa.llego])
		casa._termina(false)
		casa.tareas.limpia()
		e.siente("dolido", "algo")
		casa._empieza()
		casa._termina(false)
		revisa("para la otra visita guarda qué sintió y no lo que le dijeron", casa.recuerdos.siente.que == "dolido" and "algo" not in str(casa.recuerdos.siente), casa.recuerdos.siente)
		e.emocion_t = 0.5
		await create_timer(1.2).timeout
		revisa("se le va pasando", e.emocion == "")
	elif modo == "voz":      # con la voz de verdad: hace falta CASA_VOZ
		casa.recuerdos.merge({"nombre": "Cami", "visitas": 2}, true)
		await hasta(func() -> bool: return casa.estado.has("ia"), 12.0)
		revisa("encuentra la voz del juego", casa.estado.get("cada", false) and casa.con_voz(), casa.estado)
		await create_timer(2.5).timeout
		for q in [e, casa.plaza.de("bulon")]:
			casa.visita.position = q.global_position + Vector3(0.9, 0, 0.9)
			var antes := Time.get_ticks_msec()
			casa._empieza(q)
			await hasta(func() -> bool: return casa.voz3d.playing, 12.0)
			revisa("habla " + casa.nombre_de(q), casa.voz3d.playing and casa.habla_quien == q and is_equal_approx(casa.voz3d.pitch_scale, 1.0) and casa.voz3d.stream.mix_rate == 44100, "%d ms, %.1f s" % [Time.get_ticks_msec() - antes, casa.voz3d.stream.get_length() if casa.voz3d.stream else 0.0])
			casa._manda("¿Por qué la Luna no se cae?")
			await create_timer(4.0).timeout
			casa._termina(false)
		casa.puente.di({"que": "voz", "si": false})
		casa.recuerdos.voz = false
		casa.voz3d.stop()
		casa.voces.clear()
		casa._empieza()
		await create_timer(2.0).timeout
		revisa("apagada no suena", not casa.voz3d.playing)
		casa._termina(false)
		casa.actualiza.forzada = true
		casa.actualiza.dice = "Ya tienes la última versión."
		casa._menu()
		await foto("menu")
		casa._ajustes()
		await foto("ajustes")
	elif modo == "plaza":
		casa.recuerdos.merge({"nombre": "Cami", "monedas": 60}, true)
		casa.monedas(0)
		casa.set_physics_process(false)
		var pl = casa.plaza
		for f in [["p1-plaza", Vector3(-19.6, 1.7, 0.6), Vector3(-32, 1.4, 0.4)], ["p2-super", Vector3(-31, 1.6, 1.2), Vector3(-31, 1.5, -5)], ["p3-estantes", Vector3(-31.2, 1.55, -3.4), Vector3(-31.6, 1.0, -8)], ["p4-caja", Vector3(-30.2, 1.5, -5.4), Vector3(-27.2, 1.0, -4.5)],
				["p5-correo", Vector3(-26.4, 1.6, 2.6), Vector3(-24.6, 1.2, 6.4)], ["p6-tablero", Vector3(-20.0, 1.5, 2.2), Vector3(-21.8, 1.2, 2.6)], ["p7-ropa", Vector3(-32.6, 1.5, -5.2), Vector3(-35.2, 0.9, -5.9)], ["p8-jardin", Vector3(0, 1.6, 6.4), Vector3(0, 1.0, 2.0)]]:
			mira(f[1], f[2])
			casa._physics_process(0.0)
			await foto(f[0])
		print("PRUEBA dibujos por cuadro ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		for i in pl.vecinos.size():      # cada vecino, de cerca
			var v = pl.vecinos[i]
			v.set_process(false)
			mira(v.to_global(Vector3(0.15, 1.4, 1.35)), v.to_global(Vector3(0, 0.95, 0)))
			casa._physics_process(0.0)
			await foto("v%d-%s" % [i, v.quien], 2)
			v.set_process(true)
		mira(Vector3(-28, 1.42, 1.0), Vector3(-28, 0.1, 0.5))
		casa._physics_process(0.0)
		await foto("b1-cuerpo")
		casa._posa(Vector3(-28.0, 1.12, 6.15), deg_to_rad(20.0))
		casa.giro.y = -0.9
		for i in 30:
			casa._physics_process(0.03)
		await foto("b3-sentado")
		casa._levanta()
		casa._posa(Vector3(-2.75, 1.02, -5.55), deg_to_rad(-90.0), true)
		casa.giro = Vector2(deg_to_rad(-90.0), -0.5)
		for i in 30:
			casa._physics_process(0.03)
		await foto("b4-acostado")
		casa._levanta()
		casa.lleva("paquete")
		mira(Vector3(-28, 1.42, 1.0), Vector3(-28, 0.9, -0.4))
		casa._physics_process(0.0)
		await foto("b2-paquete")
		casa.lleva("")
		# comprar
		for id in ["pan", "helado", "libro"]:
			revisa("saca " + id, await aprieta(pl.lugar[id], pl.lugar[id] * Vector3(1, 0, 1) + Vector3(0, 0, 1.1), str(Plaza.PRODUCTOS[id][0]).to_lower()) and id in casa.canasta)
		revisa("paga en la caja", await aprieta(Plaza.CAJA, Vector3(-28.9, 0, -4.6), "Pagar  ·  29") and casa.recuerdos.monedas == 31 and casa.recuerdos.mochila.size() == 3, casa.recuerdos.mochila)
		casa._al_canasto("peluche")
		casa._al_canasto("libro")
		casa._paga()
		revisa("sin plata no se lleva nada", casa.recuerdos.monedas == 31 and casa.canasta.is_empty() and casa.recuerdos.mochila.size() == 3)
		casa._al_canasto("pan")
		casa.visita.position = Vector3(-31, 0, -1.0)
		casa._process(0.01)
		revisa("si sale sin pagar, vuelve al estante", casa.canasta.is_empty())
		casa._mochila()
		await foto("m1-mochila")
		casa._cierra(p.elige)
		casa._ropa()
		await foto("m2-ropa")
		casa._cierra(p.elige)
		# conversar con cada vecino, con la IA de mentira y su propia charla
		await hasta(func() -> bool: return casa.estado.has("ia"), 12.0)
		casa.puente.di({"que": "elige", "ia": "liviana"})
		await create_timer(1.0).timeout
		for q in ["chispa", "nona"]:
			var v = pl.de(q)
			casa.visita.position = v.position + Vector3(-1.3, 0, 0.4)
			casa._empieza(v)
			revisa("saluda " + q, p.dice.text in v.datos.hola and v.hablando, p.dice.text)
			casa._manda("Hola, ¿cómo te llamas?")
			await hasta(func() -> bool: return casa.recibido.length() > 10 if "recibido" in casa else p.dice.visible_characters > 60, 8.0)
			await create_timer(1.0).timeout
			await foto("h-" + q)
			casa._termina(false)
			revisa("vuelve a lo suyo", not v.hablando and casa.con == e)
		casa._empieza(pl.de("chispa"))
		casa._hace("da:helado", "Toma")
		revisa("recibe su favorito", "favorito" in p.dice.text and not casa.recuerdos.mochila.has("helado"), p.dice.text)
		casa._termina(false)
		revisa("la pelota se patea", await aprieta(casa.pelota.position, casa.pelota.position + Vector3(0, 0, 0.9), "Patear") and casa.pelota.linear_velocity.length() > 3.0)
	elif modo == "trabajos":
		casa.recuerdos.merge({"nombre": "Cami", "monedas": 0}, true)
		casa.set_physics_process(false)
		var tr = casa.trabajos
		revisa("el tablero se abre", await aprieta(Plaza.TABLERO, Vector3(-20.6, 0, 2.6), "Ver los trabajos") and p.elige.visible)
		await foto("j0-tablero")
		casa._cierra(p.elige)
		for i in 5:
			tr.empieza("reparto")
			var d: Vector3 = tr.donde()
			if i == 0:
				mira(d + Vector3(1.9, 0.5, 0.6), d)
				casa._physics_process(0.0)
				await foto("j1-reparto")
			var antes: int = casa.recuerdos.monedas
			revisa("entrega en " + tr.destino.nombre, await aprieta(d, d * Vector3(1, 0, 1) + (Vector3(1.1, 0, 0) if d.x < 20.0 else Vector3(-1.1, 0, 0)), "Entregar") and casa.recuerdos.monedas > antes and casa.en_mano == "", casa.recuerdos.monedas)
		tr.empieza("bodega")
		var antes: int = casa.recuerdos.monedas
		for i in 4:
			revisa("saca caja", await aprieta(Plaza.BODEGA + Vector3(0, 0.3, 0), Vector3(-33.7, 0, -3.7), "Sacar una caja") and casa.en_mano == "caja")
			var l: Vector3 = casa.plaza.lugar[tr.faltan[tr.van]]
			if i == 0:
				mira(l + Vector3(0.6, 0.6, 2.4), l)
				casa._physics_process(0.0)
				await foto("j2-bodega")
			revisa("la pone", await aprieta(l, l * Vector3(1, 0, 1) + Vector3(0, 0, 1.1), "Poner la caja") and casa.en_mano == "")
		revisa("la bodega se paga", casa.recuerdos.monedas == antes + 18 and tr.actual == "")
		tr.empieza("caja")
		casa._physics_process(0.0)
		await foto("j3-caja", 8)
		antes = casa.recuerdos.monedas
		for i in 5:
			var suma := 0
			for x in p.elige.find_children("*", "Label", true, false):
				if "Paga con" in x.text:
					var n: String = x.text
					var paga := int(n.get_slice("Paga con ", 1))
					for z in n.get_slice("lleva: ", 1).get_slice(".", 0).split(","):
						suma += int(z.strip_edges().get_slice(" ", z.strip_edges().get_slice_count(" ") - 1))
					tr._vuelto(paga - suma if i else paga, paga - suma)
					break
			await process_frame
		revisa("la caja se paga (4 de 5 bien)", casa.recuerdos.monedas == antes + 17 and tr.actual == "" and not p.elige.visible, casa.recuerdos.monedas - antes)
		tr.empieza("caja")
		var t := InputEventKey.new()
		t.keycode = KEY_ESCAPE
		t.physical_keycode = KEY_ESCAPE
		t.pressed = true
		casa._unhandled_input(t)
		revisa("Esc deja el turno", tr.actual == "" and not p.elige.visible)
		# Eclipse acompaña a la plaza sin atravesar nada
		casa.hora_fija = 10.0
		casa.hora = 10.0
		e.ubicar(10.0)
		e.acompaña(true) if e.has_method("acompaña") else null
		e.sigue = true
		casa.visita.position = e.position + Vector3(0.8, 0, 1.2)
		var choco: bool = await pasea([Vector3(0, 0.12, -1.5), Vector3(0, 0, 2.2), Vector3(-4.6, 0, 1.3), Vector3(-13.4, 0, 0), Vector3(-25.0, 0, 0.2), Vector3(-31, 0, -1.2), Vector3(-31, 0.04, -4.2)])
		pasa(8.0)
		revisa("Eclipse te acompaña al súper", Plaza.adentro(e.position) and not choco, e.position)
		mira(Vector3(-30.2, 1.5, -5.2), e.position + Vector3(0, 1.0, 0))
		casa._physics_process(0.0)
		await foto("j4-juntos")
	elif modo in ["camina", "camina2", "camina3"]:      # con teclas de verdad
		casa.recuerdos.merge({"nombre": "Cami", "visitas": 2}, true)
		await hasta(func() -> bool: return casa.estado.has("ia"), 12.0)
		root.scaling_3d_scale = 0.3      # sin tarjeta de video van pocos cuadros por segundo: así alcanza el tiempo
		casa.giro = Vector2.ZERO
	if modo == "camina":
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
		revisa("las letras llegan al cuadro y no mueven a la visita", p.escribe.text == "hola que haces", p.escribe.text)
		await tecla(KEY_ENTER)
		revisa("Enter manda y sigue lista para escribir", p.escribe.text == "" and p.escribe.is_editing())
		await create_timer(1.5).timeout
		await foto("m1-hablando")
		await tecla(KEY_ESCAPE)
		revisa("Esc termina la charla sin abrir el menú", not casa.hablando and not p.menu.visible)
		await tecla(KEY_ESCAPE)
		revisa("Esc abre el menú", p.menu.visible)
		await foto("m2-menu")
		await tecla(KEY_ESCAPE)
	elif modo == "camina2":      # por el túnel hasta la casa propia
		casa.visita.position = Vector3(12.6, 0.05, 0)
		casa.giro = Vector2(-PI / 2.0, 0)
		Input.action_press("adelante")
		await hasta(func() -> bool: return casa.visita.position.x > 21.5, 14.0)
		revisa("se cruza el túnel", casa.visita.position.x > 21.5, casa.visita.position)
		var f: Vector3 = casa.mia.casa.to_global(Vector3(0, 0, MiCasa.R + 1.6))
		for l in [Vector3(f.x, 0, f.z), casa.mia.lugar(Vector3(0, 0, 0.8))]:
			await hasta(func() -> bool:
				var w: Vector3 = l - casa.visita.position
				casa.giro.x = atan2(-w.x, -w.z)
				return Vector2(w.x, w.z).length() < 0.25, 9.0)
		Input.action_release("adelante")
		revisa("se entra a la casa propia", casa.mia.adentro(casa.visita.position) and casa.visita.position.y > 0.08, casa.visita.position)
		await foto("m3-en-casa")
		casa.visita.position = Vector3(36.0, 0.05, 1.0)
		casa.giro = Vector2(-PI / 2.0, 0)
		Input.action_press("adelante")
		await create_timer(2.5).timeout
		Input.action_release("adelante")
		revisa("la cúpula no deja irse", casa.visita.position.x < 39.3 and casa.visita.position.x > 37.5, casa.visita.position)
	elif modo == "camina3":      # por el otro túnel hasta el súper, con el cuerpo a la vista
		casa.visita.position = Vector3(-12.6, 0.05, 0)
		casa.giro = Vector2(PI / 2.0, 0)
		Input.action_press("adelante")
		await hasta(func() -> bool: return casa.visita.position.x < -20.5, 14.0)
		revisa("se cruza el túnel de la plaza", casa.visita.position.x < -20.5, casa.visita.position)
		casa.giro.y = -1.2
		await foto("n1-camina")
		casa.giro.y = 0.0
		for l in [Vector3(-26.5, 0, -0.6), Vector3(-30.6, 0, -1.2), Vector3(-30.6, 0, -4.2)]:
			await hasta(func() -> bool:
				var w: Vector3 = l - casa.visita.position
				casa.giro.x = atan2(-w.x, -w.z)
				return Vector2(w.x, w.z).length() < 0.3, 9.0)
		Input.action_release("adelante")
		revisa("se entra al súper", Plaza.adentro(casa.visita.position), casa.visita.position)
		await foto("n2-super")
	print("RESULTADO ", "todo bien" if mal == 0 else "MAL: %d" % mal)
	casa.puente.cierra()
	quit(mal)
