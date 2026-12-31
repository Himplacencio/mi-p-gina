extends Node3D
## La casa de Eclipse: mueve a la visita, lleva la conversación y une todo lo demás.
##   godot --path . -- [--hora=21.5]   para verla a otra hora

const USO := {      ## lo que se hace con cada mueble de la casa propia: [texto, cómo]
	"Cama": ["Acostarte", "acostado"], "Colchón en el piso": ["Acostarte", "acostado"], "Hamaca": ["Acostarte", "acostado"],
	"Sillón": ["Sentarte", "sentado"], "Puf": ["Sentarte", "sentado"], "Mecedora": ["Sentarte", "sentado"], "Escritorio con PC": ["Sentarte al PC", "sentado"], "Mesa con sillas": ["Sentarte", "sentado"], "Mesa de picnic": ["Sentarte", "sentado"],
	"Batería": ["Tocar la batería", "tambor"], "Televisor": ["Ver qué dan", "tele"], "Acuario": ["Darles comida a los peces", "peces"], "Repisa": ["Sacar un libro", "libro"], "Cama elástica": ["Saltar", "resorte"],
}
## dónde quedan los ojos y hacia dónde se mira al usar cada uno: [posición en el mueble, giro]
const PONTE := {
	"Cama": [Vector3(0, 0.88, -0.62), 180.0], "Colchón en el piso": [Vector3(-0.1, 0.55, -0.62), 180.0], "Hamaca": [Vector3(0, 0.95, -0.55), 180.0],
	"Sillón": [Vector3(0, 1.08, 0.10), 180.0], "Puf": [Vector3(0, 0.98, 0.05), 180.0], "Mecedora": [Vector3(0, 1.12, 0.0), 180.0], "Escritorio con PC": [Vector3(-0.1, 1.15, 0.66), 0.0], "Mesa con sillas": [Vector3(0.82, 1.12, 0.1), 90.0], "Mesa de picnic": [Vector3(0, 1.1, 0.62), 0.0],
}
const DESPIDE := ["¡Vuelve cuando quieras!", "Nos vemos. Cuídate, {n}.", "Chao, {n}. Gracias por pasar.", "Acá voy a estar."]
const PIENSA := ["Mmm…", "A ver…", "Déjame pensar…"]
var hora := 12.0
var hora_fija := -1.0
var visita: CharacterBody3D
var camara: Camera3D
var eclipse: Eclipse
var tuerca: Tuerca
var mundo: Mundo
var mia: MiCasa
var tareas: Tareas
var sonidos: Sonidos
var puente: Puente
var p: Pantalla
var abierta := 0.0
var quiere_abierta := false
var abierta_mia := 0.0
var telescopio := false
var cosas: Array = []          ## [posición, radio, texto, función, función de C]
var ahora_hay: Array = []
var cerca := -1
var giro := Vector2.ZERO
var recuerdos := {}
var hablando := false
var esperando := false
var estado := {}               ## qué IA, voz y micrófono hay
var turno := 0
var llego := ""                ## lo que ya mandó la IA de esta respuesta
var completo := true
var espera := 0.0
var letras := 0.0
var cierra_en := -1.0
var charlas := 0
var escribi := 0
var oyendo := false
var foto := ""
var mano: Node3D
var en_mano := ""
var regando := 0.0
var posado := {}
var voces: Array = []
var voz3d: AudioStreamPlayer3D
var sobre := PackedFloat32Array()      ## qué tan fuerte suena la voz en cada momento, para mover la boca
var comenta := 14.0
var lo_vi := false
var comentados := {}
var visito := false            ## ya vino a la casa de la persona en esta partida
var toco := 0.0
var viene := ""
var nota_mia := -1

func _ready() -> void:
	randomize()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--hora="):
			hora_fija = a.trim_prefix("--hora=").to_float()
		elif a.begins_with("--foto="):
			foto = a.trim_prefix("--foto=")
	get_tree().auto_accept_quit = false
	_teclas()
	_lee()
	mundo = Mundo.new()
	add_child(mundo)
	mundo.arma()
	mia = MiCasa.new()
	add_child(mia)
	mia.datos.merge(recuerdos.get("casa", {}), true)
	recuerdos["casa"] = mia.datos
	mia.armar()
	eclipse = Eclipse.new()
	eclipse.conoce(mia)
	for h in [mundo.puerta, mia.puerta]:
		for c in h.find_children("*", "StaticBody3D", true, false):
			eclipse.puertas.append(c.get_rid())
	add_child(eclipse)
	tuerca = Tuerca.new()
	add_child(tuerca)
	sonidos = Sonidos.new()
	add_child(sonidos)
	tuerca.bip.stream = sonidos.hechos["bip"].stream
	tareas = Tareas.new()
	tareas.c = self
	p = Pantalla.new()
	add_child(p)
	add_child(tareas)
	_visita()
	_cosas()
	_hojas()
	hora = _hora()
	eclipse.ubicar(hora)
	_animo_de_hoy()
	if recuerdos.tuerca:
		tuerca.despierta(eclipse.position * Vector3(1, 0, 1) + Vector3(0.6, 0.12 if eclipse.position.z < 0.0 else 0.0, 0.4), eclipse)
	else:
		tuerca.position = Vector3(0.35, 0.94, -7.1)
	mia.letrero.text = recuerdos.nombre if recuerdos.nombre != "" else "Tu casa"
	mundo.luz_del_dia(hora)
	puente = Puente.new()
	add_child(puente)
	puente.llega.connect(_llega)
	puente.abre()
	puente.di({"que": "voz", "si": recuerdos.voz})
	puente.di({"que": "estado"})
	if recuerdos.nombre != "":
		_empieza_ia()
	sonidos.pone_musica(recuerdos.musica and foto == "")
	if foto == "":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		p.presenta()

func _hora() -> float:
	if hora_fija >= 0.0:
		return fmod(hora_fija, 24.0)
	var h := Time.get_time_dict_from_system()
	return h.hour + h.minute / 60.0

func _teclas() -> void:
	var t := {"adelante": [KEY_W, KEY_UP], "atras": [KEY_S, KEY_DOWN], "izquierda": [KEY_A, KEY_LEFT], "derecha": [KEY_D, KEY_RIGHT], "saltar": [KEY_SPACE], "usar": [KEY_E], "cambiar": [KEY_C]}
	var m := {"saltar": JOY_BUTTON_A, "usar": JOY_BUTTON_X, "cambiar": JOY_BUTTON_Y}
	for k in t:
		InputMap.add_action(k, 0.2)
		for c in t[k]:
			var e := InputEventKey.new()
			e.physical_keycode = c
			InputMap.action_add_event(k, e)
		if m.has(k):
			var b := InputEventJoypadButton.new()
			b.button_index = m[k]
			InputMap.action_add_event(k, b)
	for k in [["izquierda", JOY_AXIS_LEFT_X, -1.0], ["derecha", JOY_AXIS_LEFT_X, 1.0], ["adelante", JOY_AXIS_LEFT_Y, -1.0], ["atras", JOY_AXIS_LEFT_Y, 1.0]]:
		var j := InputEventJoypadMotion.new()
		j.axis = k[1]
		j.axis_value = k[2]
		InputMap.action_add_event(k[0], j)

# ---------------------------------------------------------------- lo que se puede tocar
func _cosas() -> void:
	cosas = [
		[Vector3(0, 1.2, 0.3), 2.3, "Tocar la puerta", _toca_puerta],
		[Vector3(-0.35, 0.95, -7.0), 1.5, "Leer el cuaderno", _abre_cuaderno],
		[Vector3(2.9, 1.1, -5.6), 1.6, "Sacar un libro", func() -> void: p.suelta("Un libro dice: " + Frases.de(Frases.DATOS))],
		[Vector3(-3.0, 0.9, -2.9), 1.3, "Oler la olla", func() -> void: p.suelta(Frases.de(["Huele a sopa de tomate.", "Huele a pan recién hecho.", "Todavía le falta un rato."]))],
		[Vector3(6.2, 1.2, 8.7), 1.9, "Mirar por el telescopio", _mira_telescopio],
		[Vector3(1.55, 0.62, -2.75), 1.4, "Sentarte en su sillón", func() -> void: _posa(Vector3(1.75, 1.2, -2.6), deg_to_rad(35.0))],
		[Vector3(-4.4, 0.6, 9.9), 1.9, "Sentarte en la banca", func() -> void: _posa(Vector3(-4.35, 1.12, 9.85), deg_to_rad(-45.0))],
		[Vector3(4.42, 0.8, 5.0), 1.3, "Sacar un tomate", func() -> void: _corta("tomate")],
		[Vector3(-4.42, 0.8, 5.0), 1.3, "Cortar una flor", func() -> void: _corta("flor")],
		[Vector3(22.6, 1.1, 1.5), 1.7, "Pintar tu casa", _pinta],
	]
	for k in MiCasa.PUESTOS:
		var n: Node3D = mia.nodos[k]
		var alto := {"muro": 0.0, "piso": 0.05, "patio": 0.5}.get(k, 0.6) as float
		cosas.append([n.to_global(Vector3(0, alto, 0)), 1.5 if k == "piso" else (2.4 if k == "patio" else 1.9), k, _usa.bind(k), _elige.bind(k)])

func _que_dice(c: Array) -> String:
	if not c[2] in MiCasa.PUESTOS:
		return "E   " + c[2]
	var n := mia.nombre(c[2])
	if n == "":
		return "E   Elegir algo para " + str(MiCasa.PUESTOS[c[2]][0]).to_lower()
	return "E   %s      C   Cambiar" % USO[n][0] if n in USO else "C   Cambiar " + n.to_lower()

func _que_hay_cerca() -> void:
	cerca = -1
	if ocupado() or not posado.is_empty() and posado.recien > 0.0 or p.titulo.visible and p.titulo.modulate.a > 0.6:
		p.aviso.visible = false
		return
	if telescopio or not posado.is_empty():
		p.aviso.text = "E   Dejar el telescopio" if telescopio else "E   Levantarte"
		p.aviso.visible = true
		return
	var ojo := camara.global_position
	var frente := -camara.global_basis.z
	var mejor := 0.55
	ahora_hay = cosas + tareas.cosas
	for i in ahora_hay.size():
		var v: Vector3 = ahora_hay[i][0] - ojo
		if Vector2(v.x, v.z).length() < ahora_hay[i][1] and absf(v.y) < 2.4:
			var gana := frente.dot(v.normalized()) + (0.12 if i >= cosas.size() else 0.0)
			if gana > mejor and not (i == 0 and (quiere_abierta or visita.position.z < 0.0)):
				mejor = gana
				cerca = i
	var c := eclipse.cabeza.global_position - ojo
	if c.length() < 2.6 and frente.dot(c.normalized()) > 0.80 and (cerca < cosas.size() or mejor < 0.97):
		cerca = -2
	p.aviso.visible = cerca != -1
	if cerca == -2:
		p.aviso.text = "E   Despertar a Eclipse" if eclipse.postura == "dormir" else "E   Hablar con Eclipse"
	elif cerca >= 0:
		p.aviso.text = _que_dice(ahora_hay[cerca])

func _toca_puerta() -> void:
	suena("golpe")
	await get_tree().create_timer(0.8).timeout
	if Vector2(eclipse.position.x, eclipse.position.z + 4.0).length() > 4.2:
		dice_eclipse("¡Estoy acá afuera! Pasa igual, está abierto.")
	elif eclipse.postura == "dormir":
		dice_eclipse("Mmm… ya voy… pasa, está abierto.")
	else:
		dice_eclipse(Frases.de(["¡Pasa, está abierto!", "¡Adelante! Justo pensaba en tener visita."]))
	quiere_abierta = true

func _mira_telescopio() -> void:
	telescopio = not telescopio
	p.lente.visible = telescopio
	mundo.arcos.visible = not telescopio
	if mano:
		mano.visible = not telescopio
	visita.get_child(0).disabled = telescopio
	if telescopio:
		visita.position = Vector3(5.9, 0.1, 9.75)
		var v := Vector3(58, 62, -150) - (visita.position + Vector3(0, 12.5, 0))
		giro = Vector2(atan2(-v.x, -v.z), atan2(v.y, Vector2(v.x, v.z).length()))

func _corta(q: String) -> void:
	lleva(q)
	suena("toma")
	p.suelta("Llevas un tomate. Puedes dárselo a Eclipse." if q == "tomate" else "Llevas una flor. Puedes dársela a Eclipse.")

## Lo que se lleva en la mano, abajo a la derecha
func lleva(q: String) -> void:
	if mano:
		mano.queue_free()
		mano = null
	en_mano = q
	if q == "":
		return
	mano = Node3D.new()
	mano.position = Vector3(0.34, -0.30, -0.62)
	camara.add_child(mano)
	match q:
		"regadera":
			var m := Piezas.mat(Color("4fb3a5"))
			Piezas.tubo(mano, 0.09, 0.10, 0.17, m)
			Piezas.tubo(mano, 0.014, 0.02, 0.24, m, Vector3(0, 0.03, -0.17), Vector3(-55, 0, 0))
			Piezas.bola(mano, 0.035, m, Vector3(0, 0.10, -0.27), Vector3(1, 1, 0.6))
			Piezas.aro(mano, 0.055, 0.07, m, Vector3(0, 0.05, 0.12), Vector3(0, 0, 90))
		"tomate":
			Piezas.bola(mano, 0.075, Piezas.mat(Color("e2432f"), 0.12, 0.35), Vector3.ZERO, Vector3(1, 0.88, 1))
			Piezas.bola(mano, 0.03, Piezas.mat(Color("5fa85a")), Vector3(0, 0.066, 0), Vector3(1.4, 0.4, 1.4), 8)
		"flor":
			Piezas.tubo(mano, 0.006, 0.008, 0.26, Piezas.mat(Color("4c8a4c")), Vector3(0, -0.06, 0))
			for i in 5:
				Piezas.bola(mano, 0.034, Piezas.mat(Color("ff9ecb")), Vector3(cos(i * TAU / 5.0) * 0.042, 0.08, sin(i * TAU / 5.0) * 0.042), Vector3(1, 0.5, 1), 10)
			Piezas.bola(mano, 0.025, Piezas.mat(Color("fff0b8"), 0.8), Vector3(0, 0.09, 0), Vector3.ONE, 8)
	for h in mano.get_children():
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func riega() -> bool:
	if en_mano != "regadera" or regando > 0.0:
		return false
	regando = 1.3
	suena("agua")
	var g := Piezas.gotas(mano, 24, 0.6, Vector3(0, 0.08, -0.32))
	g.direction = Vector3(0, -0.3, -1)
	get_tree().create_timer(0.8).timeout.connect(func() -> void:
		if is_instance_valid(g):
			g.emitting = false)
	return true

func _posa(ojos: Vector3, hacia: float, acostado := false) -> void:
	posado = {"ojos": ojos, "antes": visita.position, "recien": 1.6, "acostado": acostado}
	giro = Vector2(hacia, 0.5 if acostado else 0.0)
	visita.get_child(0).disabled = true
	if eclipse.sigue and eclipse.position.distance_to(visita.position) < 4.0:
		eclipse.pone_cara("feliz")

func _levanta() -> void:
	visita.position = posado.antes
	visita.velocity = Vector3.ZERO
	visita.get_child(0).disabled = false
	posado = {}

func _usa(k: String) -> void:
	var n := mia.nombre(k)
	if n == "" or not n in USO:
		_elige(k)
		return
	match USO[n][1]:
		"acostado", "sentado":
			var q: Array = PONTE[n]
			var m: Node3D = mia.nodos[k]
			_posa(m.to_global(q[0]), m.global_rotation.y + deg_to_rad(q[1]), USO[n][1] == "acostado")
		"tambor":
			suena("tambor", randf_range(0.95, 1.05))
			if eclipse.position.distance_to(visita.position) < 5.0 and not eclipse.hablando:
				eclipse.hace("baila", 3.0)
				eclipse.alegra(0.05)
		"tele":
			p.suelta("En la tele: " + Frases.de(["el pronóstico. Mañana, otra vez, sin nubes en la Luna.", "un documental. «%s»" % Frases.de(Frases.DATOS), "una carrera de robots. Va ganando uno que se parece a Tuerca."]))
		"peces":
			suena("toma")
			p.suelta("Los peces suben a comer. Uno te mira fijo.")
		"libro":
			p.suelta("Un libro dice: " + Frases.de(Frases.DATOS))
		"resorte":
			visita.position = mia.nodos[k].global_position + Vector3(0, 0.55, 0)
			visita.velocity = Vector3(0, 4.4, 0)
			suena("resorte")

# ---------------------------------------------------------------- la casa propia
func _elige(k: String) -> void:
	var d: Array = mia.datos.muebles.get(k, [])
	var filas := [["Mueble", []], ["Color", []]]
	for i in 3:
		var n: String = MiCasa.PUESTOS[k][3][i]
		if mia.puede(k, i):
			filas[0][1].append([n, not d.is_empty() and int(d[0]) == i, _pone.bind(k, i, -1)])
		else:
			filas[0][1].append([n + " (regalo de Eclipse)", false, func() -> void: pass, true])
	filas[0][1].append(["Nada", d.is_empty(), _pone.bind(k, -1, -1)])
	for i in MiCasa.COLORES.size():
		filas[1][1].append([Color(MiCasa.COLORES[i]), not d.is_empty() and int(d[1]) == i, _pone.bind(k, -2, i)])
	p.pone_elige(MiCasa.PUESTOS[k][0], filas, [["Listo", func() -> void: _cierra(p.elige)], ["Que Eclipse elija", _que_elija.bind(k)]])
	_abre(p.elige)

func _pone(k: String, mueble: int, color: int) -> void:
	var d: Array = mia.datos.muebles.get(k, [0, 0]).duplicate()
	if mueble == -1:
		mia.datos.muebles.erase(k)
	else:
		if mueble >= 0:
			d[0] = mueble
		if color >= 0:
			d[1] = color
		mia.datos.muebles[k] = d
	mia.pone(k)
	suena("toma")
	guarda()
	_elige(k)

func _que_elija(k: String) -> void:
	var antes: Array = mia.datos.muebles.get(k, [-1, -1])
	var puede := range(3).filter(func(i: int) -> bool: return mia.puede(k, i) and i != int(antes[0]))
	_pone(k, puede.pick_random(), randi() % MiCasa.COLORES.size())
	dice_eclipse(Frases.de(["Ese. Va contigo.", "Mmm… así. ¿Te gusta?", "Yo pondría este. Pero es tu casa.", "Con ese color se ve más alegre."]))

func _pinta() -> void:
	var filas := []
	for k in MiCasa.PINTURAS:
		var de_antes := str(mia.datos.pinturas.get(k, MiCasa.PINTURAS[k][1]))
		var l := []
		for q in [MiCasa.PINTURAS[k][1]] + MiCasa.COLORES.filter(func(x: String) -> bool: return x != MiCasa.PINTURAS[k][1]):
			l.append([Color(q), q == de_antes, func() -> void:
				mia.datos.pinturas[k] = q
				mia.pinta()
				guarda()
				_pinta()])
		filas.append([MiCasa.PINTURAS[k][0], l])
	p.pone_elige("Los colores de tu casa", filas, [["Listo", func() -> void: _cierra(p.elige)]])
	_abre(p.elige)

func regalo(k: String) -> void:
	if k in mia.datos.regalos:
		return
	mia.datos.regalos.append(k)
	eclipse.hace("entrega", 3.4)
	suena("listo")
	dice_eclipse("Toma, esto es para ti: %s. Para tu casa." % Frases.REGALA[k])
	aviso_suelto("Nuevo en tu casa: %s. Ponlo en «%s»." % [Frases.REGALA[k], MiCasa.PUESTOS[k][0]])
	recorda("le regalaste %s para su casa" % Frases.REGALA[k])
	guarda()

# ---------------------------------------------------------------- lo que piden las tareas
func suena(n: String, tono := 1.0) -> void:
	sonidos.suena(n, tono)

func aviso_suelto(t: String) -> void:
	p.tarea.text = t
	p.tarea.visible = true
	get_tree().create_timer(5.0).timeout.connect(func() -> void: muestra_tarea())

func muestra_tarea(t := "") -> void:
	if t != "":
		tareas.set_meta("texto", t)
	elif tareas.total > 0 or tareas.actual == "":
		tareas.set_meta("texto", tareas.queda())
	elif not tareas.has_meta("texto") or tareas.get_meta("texto") == "" or tareas.actual == "busca" and tareas.cosas.size() > 0:
		tareas.set_meta("texto", tareas.queda())
	p.tarea.text = str(tareas.get_meta("texto"))
	p.tarea.visible = p.tarea.text != ""

func recorda(q: String) -> void:
	recuerdos.juntos.erase(q)
	recuerdos.juntos.append(q)
	recuerdos.juntos = recuerdos.juntos.slice(-10)
	guarda()

## Lo que dice sin estar conversando: se lee abajo y, si hay voz, se escucha desde donde está
func dice_eclipse(t: String) -> void:
	if hablando:
		_habla(t)
		return
	p.suelta("Eclipse: " + t)
	if con_voz():
		voces.clear()
		voz3d.stop()
		puente.di({"que": "di", "n": -1, "texto": t})
	else:
		eclipse.voz = 1.0
	comenta = maxf(comenta, 16.0)

# ---------------------------------------------------------------- la visita
func _visita() -> void:
	visita = CharacterBody3D.new()
	visita.position = Vector3(0, 0.1, 12.6)
	var f := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.26
	c.height = 1.5
	f.shape = c
	f.position.y = 0.75
	visita.add_child(f)
	add_child(visita)
	camara = Camera3D.new()
	camara.position.y = 1.42
	camara.fov = 72
	camara.near = 0.06
	camara.far = 400
	visita.add_child(camara)
	eclipse.visita = visita
	voz3d = AudioStreamPlayer3D.new()
	voz3d.unit_size = 6.0
	voz3d.max_distance = 40.0
	voz3d.position = Vector3(0, 0.95, 0.2)
	voz3d.finished.connect(_otra_voz)
	eclipse.add_child(voz3d)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		giro -= e.relative * (0.0006 if telescopio else 0.0024)
		giro.y = clampf(giro.y, -1.35, 1.35)
	elif e is InputEventKey and e.pressed and e.keycode == KEY_F11:
		_agranda()
	elif e.is_action_pressed("ui_cancel"):
		if telescopio:
			_mira_telescopio()
		elif hablando:
			_termina()
		else:
			for q in [p.elige, p.ajustes, p.cuaderno, p.menu]:
				if q.visible:
					_cierra(q)
					return
			_menu()
	elif e.is_action_pressed("usar") and not ocupado():
		if telescopio:
			_mira_telescopio()
		elif not posado.is_empty():
			_levanta()
		elif cerca == -2:
			_empieza()
		elif cerca >= 0:
			ahora_hay[cerca][3].call()
	elif e.is_action_pressed("cambiar") and not ocupado() and cerca >= 0 and posado.is_empty() and ahora_hay[cerca].size() == 5:
		ahora_hay[cerca][4].call()

func _notification(q: int) -> void:
	if q == NOTIFICATION_APPLICATION_FOCUS_OUT:      # con otra ventana encima casi no se dibuja
		Engine.max_fps = 8
	elif q == NOTIFICATION_APPLICATION_FOCUS_IN:
		Engine.max_fps = 60
	elif q == NOTIFICATION_WM_CLOSE_REQUEST:
		_sale()

func _sale() -> void:
	guarda()
	get_window().hide()
	puente.cierra()
	get_tree().quit()

func ocupado() -> bool:
	return hablando or p.cuaderno.visible or p.menu.visible or p.ajustes.visible or p.elige.visible

## Los bordes por donde se puede caminar: las dos cúpulas y el túnel
static func adentro(q: Vector2) -> Vector2:
	var c := Vector2(MiCasa.CENTRO.x, MiCasa.CENTRO.z)
	var r := MiCasa.RADIO - 0.9
	var a := q.limit_length(14.1)
	var b := c + (q - c).limit_length(r)
	var t := Vector2(clampf(q.x, 13.4, c.x - r + 0.8), clampf(q.y, -0.86, 0.86))
	var mejor := a
	for x in [b, t]:
		if x.distance_squared_to(q) < mejor.distance_squared_to(q):
			mejor = x
	return mejor

func _physics_process(d: float) -> void:
	if not ocupado() and Input.get_connected_joypads().size() > 0:
		var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
		if j.length() > 0.18:
			giro -= j * d * (0.5 if telescopio else 2.4)
			giro.y = clampf(giro.y, -1.35, 1.35)
	if hablando:      # se mira a Eclipse mientras hablan
		var v := eclipse.cabeza.global_position - camara.global_position
		giro.x = lerp_angle(giro.x, atan2(-v.x, -v.z), minf(1.0, d * 5.0))
		giro.y = lerpf(giro.y, atan2(v.y - 0.2 * minf(1.5, v.length()), Vector2(v.x, v.z).length()), minf(1.0, d * 5.0))
	visita.rotation.y = giro.x
	camara.rotation.x = giro.y
	camara.fov = lerpf(camara.fov, 11.0 if telescopio else 72.0, minf(1.0, d * 6.0))
	var m := Vector2.ZERO if ocupado() or telescopio else Input.get_vector("izquierda", "derecha", "adelante", "atras")
	if not posado.is_empty():
		posado.recien -= d
		visita.position = visita.position.lerp(posado.ojos - Vector3(0, 1.42, 0), minf(1.0, d * 5.0))
		camara.position.y = 1.42
		if m.length() > 0.4 and posado.recien < 0.9:
			_levanta()
		return
	var v3 := visita.transform.basis * Vector3(m.x, 0, m.y) * 3.1
	if hablando:      # ni encima ni al otro lado de la casa; para un abrazo, más cerca
		var c := (visita.global_position - eclipse.global_position) * Vector3(1, 0, 1)
		var justo := 0.85 if eclipse.gesto == "abraza" else 1.4
		if c.length() < justo - 0.05:
			v3 = c.normalized() * 1.1
		elif eclipse.gesto == "abraza" and c.length() > justo + 0.05:
			v3 = -c.normalized() * 1.3
	visita.velocity.x = lerpf(visita.velocity.x, v3.x, minf(1.0, d * 9.0))
	visita.velocity.z = lerpf(visita.velocity.z, v3.z, minf(1.0, d * 9.0))
	if visita.is_on_floor():
		if Input.is_action_just_pressed("saltar") and not ocupado() and not telescopio:
			visita.velocity.y = 2.6
	else:
		visita.velocity.y -= 3.2 * d      # menos gravedad que en la Tierra
	if visita.is_on_wall() and visita.is_on_floor() and m.length() > 0.1 and visita.position.y < 0.1:      # el escalón de las dos entradas
		for escalon in [Vector3(0, 0, 0.45), mia.casa.to_global(Vector3(0, 0, MiCasa.R + 0.45))]:
			if Vector2(visita.position.x - escalon.x, visita.position.z - escalon.z).length() < 0.95:
				visita.position.y += 0.13
	visita.move_and_slide()
	var q := adentro(Vector2(visita.position.x, visita.position.z))
	visita.position.x = q.x
	visita.position.z = q.y
	if telescopio:      # se mira desde arriba de la cúpula: abajo tapan los tomates
		camara.position.y = 12.5
	else:
		camara.position.y = 1.42 + (sin(Time.get_ticks_msec() * 0.0075) * 0.018 if m.length() > 0.2 and visita.is_on_floor() else 0.0)

func _process(d: float) -> void:
	hora = _hora()
	eclipse.hora = hora
	mundo.bulto.visible = eclipse.postura == "dormir"
	if Engine.get_process_frames() % 120 == 0:
		mundo.luz_del_dia(hora)
		_empareja_luces()
	# las puertas se abren para la visita y para Eclipse; la suya hay que tocarla la primera vez
	var e := eclipse.position
	var pasa := not eclipse.camino.is_empty() and Vector2(e.x, e.z - 0.1).length() < 1.4
	if visita.position.length() > 4.2 and quiere_abierta and visita.position.z > 0.0:
		quiere_abierta = false
	abierta = move_toward(abierta, 1.0 if quiere_abierta or pasa or eclipse.sigue and visita.position.length() < 2.0 else 0.0, d * 1.4)
	mundo.puerta.rotation_degrees.y = smoothstep(0.0, 1.0, abierta) * 105.0
	var umbral := mia.casa.to_global(Vector3(0, 0, MiCasa.R))
	abierta_mia = move_toward(abierta_mia, 1.0 if visita.position.distance_to(umbral) < 2.0 or eclipse.position.distance_to(umbral) < 1.5 and viene == "" else 0.0, d * 1.6)
	mia.puerta.rotation_degrees.y = smoothstep(0.0, 1.0, abierta_mia) * 105.0
	if mano:
		regando = maxf(0.0, regando - d)
		mano.rotation.x = lerpf(mano.rotation.x, -0.75 if regando > 0.45 else sin(Time.get_ticks_msec() * 0.002) * 0.04, minf(1.0, d * 9.0))
	_que_hay_cerca()
	_escribe_de_a_poco(d)
	_suena_la_voz()
	if not hablando:
		_acompaña(d)

func _empareja_luces() -> void:
	for n in mia.luces:
		if n is Light3D:
			n.visible = mundo.de_noche[-1].visible

# ---------------------------------------------------------------- la vida juntos
func _animo_de_hoy() -> void:
	var az := RandomNumberGenerator.new()
	az.seed = hash(Time.get_date_string_from_system())
	eclipse.base = az.randf_range(-0.15, 0.45)
	var dias := (Time.get_unix_time_from_system() - float(recuerdos.get("antes", 0))) / 86400.0
	eclipse.animo = clampf(eclipse.base + (0.25 if recuerdos.visitas > 1 and dias < 3.0 else 0.0), -1.0, 1.0)

func amistad() -> String:
	var a := int(recuerdos.amistad)
	return "recién se conocen" if a < 4 else ("ya son amigos" if a < 12 else "son muy buenos amigos y se tienen confianza")

func suma(q: String, cuanto := 1) -> bool:      ## una vez al día por cada cosa
	var d: Dictionary = tareas.dia()
	if q in d.hechas:
		return false
	d.hechas.append(q)
	recuerdos.amistad = int(recuerdos.amistad) + cuanto
	guarda()
	return true

func _acompaña(d: float) -> void:
	var lejos := eclipse.position.distance_to(visita.position)
	var duerme := eclipse.postura == "dormir"
	if viene != "":      # vino a dejar algo a la casa de la persona
		toco -= d
		if eclipse.camino.is_empty() and toco <= 0.0:
			toco = 11.0
			suena("golpe", 1.15)
			dice_eclipse(Frases.de(["¿Se puede? Soy yo.", "¡Hola! ¿Hay alguien? Te traje algo."]))
		if eclipse.camino.is_empty() and lejos < 2.6:
			var k := viene
			viene = ""
			eclipse.libre()
			eclipse.acompaña(true)
			regalo(k)
		return
	if lejos > 9.0:
		lo_vi = false
	elif lejos < 5.0 and not lo_vi and not duerme and not eclipse.sigue and tareas.actual == "":
		lo_vi = true
		eclipse.hace("saluda", 2.2)
		if recuerdos.nombre != "":
			dice_eclipse(Frases.de(["¡Hola, %s!", "¡%s! Qué bueno verte.", "¡Eh, %s! Pasa, pasa."]) % recuerdos.nombre)
	comenta -= d
	if comenta < 0.0:
		comenta = randf_range(26.0, 48.0)
		if lejos < 4.5 and not duerme and tareas.actual == "" and eclipse.camino.is_empty():
			dice_eclipse(_comentario())
	if eclipse.sigue and mia.adentro(eclipse.position) and not visito:
		visito = true
		recorda("visitaste su casa y te gustó")
		suma("visita", 2)
		eclipse.alegra(0.25)
		eclipse.pone_cara("sorpresa", 2.5)
		dice_eclipse(Frases.de(["¡Qué linda tu casa! Permiso.", "Así que aquí vives. Me gusta mucho.", "Se nota que la arreglaste tú. Tiene onda."]))
		comenta = 9.0
	# si la persona está en su casa y ya son amigos, un día cualquiera llega con un regalo
	elif not visito and not eclipse.sigue and not duerme and tareas.actual == "" and int(recuerdos.amistad) >= 4 and visita.position.x > 24.0 and "sorpresa" not in tareas.dia().hechas:
		toco += d
		if toco > 45.0:
			for k in Frases.REGALA:
				if k not in mia.datos.regalos:
					viene = k
					break
			toco = 0.0
			suma("sorpresa", 0)
			if viene != "":
				eclipse.encarga("mi_frente", "quieto")
	if eclipse.sigue and (hora >= 23.5 or hora < 6.5) and lejos < 3.0 and int(hora * 60.0) % 5 == 0 and "sueño" not in comentados:
		comentados["sueño"] = true
		eclipse.pone_cara("sueño", 12.0)
		dice_eclipse("Se me cierran los ojos… en un rato me voy a dormir, ¿ya?")

func _comentario() -> String:
	if mia.adentro(eclipse.position):
		for k in MiCasa.PUESTOS:
			var n := mia.nombre(k)
			if n in Frases.MUEBLES and n not in comentados and eclipse.position.distance_to(mia.nodos[k].global_position) < 3.2:
				comentados[n] = true
				return Frases.MUEBLES[n]
	if posado.size() and randf() < 0.6:
		return Frases.de(Frases.SOLO["sentado"])
	return Frases.de(Frases.SOLO.get(eclipse.postura, Frases.SOLO["quieto"]))

# ---------------------------------------------------------------- la conversación
func hay_ia() -> bool:
	return str(estado.get("ia", "")) != ""

func con_voz() -> bool:
	return recuerdos.voz and estado.get("voz", false)

func _empieza_ia() -> void:
	var d := (Time.get_unix_time_from_system() - float(recuerdos.get("antes", 0))) / 86400.0
	var trato := "Es la primera vez que conversan."
	if recuerdos.visitas > 1 and float(recuerdos.get("antes", 0)) > 0.0:
		trato = "Es su visita número %d. La anterior fue %s, y %s." % [recuerdos.visitas, "hoy mismo" if d < 0.5 else ("ayer" if d < 1.6 else "hace %d días" % roundi(d)), amistad()]
	puente.di({"que": "empieza", "nombre": recuerdos.nombre, "notas": recuerdos.notas, "juntos": recuerdos.juntos, "hoy": "; ".join(Frases.hoy()), "trato": trato})
	puente.di({"que": "prepara"})

## Lo que está pasando, para que la IA conteste como alguien que está ahí
func _ahora(extra := "") -> String:
	var h := int(hora)
	var s := "Son las %d:%02d. " % [h, int((hora - h) * 60.0)]
	if eclipse.sigue:
		s += "Vas acompañando a tu visita. " + ("Están en la casa de tu visita, que tiene %s. " % _mi_casa() if mia.adentro(visita.position) else "")
	else:
		s += "Ahora %s. " % eclipse.haciendo
	s += "Te sientes %s. " % eclipse.como_esta()
	if tareas.actual != "":
		s += "Están en esto juntos: %s. " % str(Tareas.TEXTO[tareas.actual][0]).to_lower()
	return s + extra

func _mi_casa() -> String:
	var l := []
	for k in mia.datos.muebles:
		l.append(mia.nombre(k).to_lower())
	return ", ".join(l.slice(0, 5)) if not l.is_empty() else "todavía nada adentro"

func _empieza() -> void:
	hablando = true
	eclipse.hablando = true
	cierra_en = -1.0
	comenta = 20.0
	escribi = 0
	var dormia := eclipse.postura == "dormir"
	if dormia:
		eclipse.despertar()
		eclipse.pone_cara("sueño", 25.0)
	p.subtitulo.modulate.a = 0.0
	p.panel.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	p.escribe.text = ""
	p.escribe.grab_focus()
	p.micro.visible = estado.get("oye", false)
	charlas += 1
	var n: String = recuerdos.nombre
	if n == "":
		p.escribe.placeholder_text = "Escribe tu nombre o un apodo"
		p.pone_botones([])
		eclipse.hace("saluda")
		_habla("¡Hola! No esperaba visitas. Soy Eclipse, y esta es mi casa. ¿Cómo te llamas?")
		return
	p.escribe.placeholder_text = "Escríbele algo a Eclipse"
	_botones()
	var notas: Array = recuerdos.notas
	var dias := (Time.get_unix_time_from_system() - float(recuerdos.get("antes", 0))) / 86400.0
	if dormia:
		_habla(Frases.de(["Mmm… hola, %s. Me quedé dormido. ¿Qué pasó?", "¿%s? Qué hora es… ya, dime."]) % n)
	elif en_mano in ["tomate", "flor"] and tareas.actual == "":
		_habla("¿Y %s?" % ("ese tomate" if en_mano == "tomate" else "esa flor"))
	elif charlas > 1:
		_habla(Frases.de(["Dime, %s.", "¿Qué pasó, %s?", "Acá estoy.", "Te escucho.", "¿Sí?"]).replace("%s", n))
	elif recuerdos.visitas > 1 and dias > 6.0:
		eclipse.pone_cara("sorpresa", 2.0)
		_habla("¡%s! Pasaron %d días. Ya te echaba de menos. ¿Cómo has estado?" % [n, roundi(dias)])
	elif not notas.is_empty() and randf() < 0.7:
		_habla("¡Volviste, %s! Anoté algo de la otra vez: «%s». ¿Cómo va eso?" % [n, notas[-1]])
	else:
		_habla(Frases.de(["¡Hola, %s! Llegaste justo: %s.", "¡%s! Qué gusto verte. Me pillas en lo mío: %s."]) % [n, Frases.yo(eclipse.haciendo)])

func _botones() -> void:
	var l := []
	if en_mano in ["tomate", "flor"] and tareas.actual == "":
		l.append(["Darle el tomate" if en_mano == "tomate" else "Darle la flor", _hace.bind("regalo", "")])
	if tareas.actual == "":
		l.append(["¿Te ayudo en algo?", _hace.bind("ayuda", "¿Te ayudo en algo?")])
	else:
		l.append(["Dejar la tarea", _hace.bind("deja", "Mejor lo dejamos para después")])
	if eclipse.sigue:
		l.append(["Quédate aquí", _hace.bind("queda", "Quédate aquí, nos vemos")])
	else:
		l.append(["Ven a mi casa", _hace.bind("invita", "¿Quieres venir a mi casa?")])
		l.append(["Acompáñame", _hace.bind("sigue", "Acompáñame un rato")])
	for x in [["Abrazo", "abraza", "Te doy un abrazo"], ["Chócala", "choca", "¡Chócala!"], ["Bailar", "baila", "¡Bailemos!"]]:
		l.append([x[0], _hace.bind(x[1], x[2])])
	p.pone_botones(l)

## Lo que se le pide con un botón se contesta al tiro, sin esperar a la IA
func _hace(q: String, dicho: String) -> void:
	if esperando:
		_corta_ia()
	var r := _accion(q)
	_habla(r[0])
	if dicho != "" and hay_ia():      # que después se acuerde
		puente.di({"que": "anota", "texto": dicho, "ahora": _ahora(), "respuesta": r[0]})
	_botones()
	p.escribe.grab_focus()

## Hace lo pedido y devuelve [lo que contesta sin IA, lo que tiene que saber la IA]
func _accion(q: String) -> Array:
	var noche := hora >= 23.4 or hora < 6.8
	if q in ["invita", "sigue", "baila", "ayuda"] and noche:
		eclipse.pone_cara("sueño", 8.0)
		eclipse.hace("niega", 1.2)
		return [Frases.de(Frases.CONTESTA["sueño"]), "Te piden algo, pero es muy tarde y tienes sueño: dile con cariño que mejor mañana."]
	match q:
		"ayuda":
			if tareas.actual != "":
				return ["Ya estamos en eso: " + tareas.queda().to_lower() + ".", "Ya están haciendo una tarea juntos."]
			var o := tareas.propone()
			if o == "":
				eclipse.pone_cara("cariño")
				return ["Por hoy ya hicimos todo, gracias a ti. Ahora toca descansar. ¿Nos sentamos un rato?", "Hoy ya hicieron juntos todo lo que había que hacer: dale las gracias y dile que ahora toca descansar."]
			tareas.empieza(o)
			eclipse.pone_cara("feliz")
			eclipse.hace("asiente", 1.2)
			cierra_en = 3.2
			return [Tareas.TEXTO[o][1], Tareas.TEXTO[o][2] + " Explícale en una o dos frases qué tiene que hacer."]
		"deja":
			tareas.limpia()
			eclipse.libre()
			return ["No hay problema. Otro día seguimos.", "Dejaron la tarea para otro día."]
		"invita", "sigue":
			if tareas.actual != "":
				tareas.limpia()
			eclipse.acompaña(true)
			eclipse.pone_cara("feliz")
			eclipse.hace("salta" if q == "invita" else "asiente", 1.4)
			cierra_en = 2.2
			return [Frases.de(Frases.CONTESTA[q]), "Te %s y aceptaste con gusto: ya van a salir caminando." % ("invitó a su casa" if q == "invita" else "pidió que lo acompañes")]
		"queda":
			eclipse.acompaña(false)
			cierra_en = 2.0
			return [Frases.de(Frases.CONTESTA["queda"]), "Te pide que te quedes, y vuelves a tus cosas."]
		"abraza":
			eclipse.hace("abraza", 3.2)
			eclipse.alegra(0.2)
			if suma("abrazo"):
				recorda("se dieron un abrazo")
			return [Frases.de(Frases.CONTESTA["abraza"]), "Se están dando un abrazo."]
		"regalo":
			var que := en_mano
			lleva("")
			eclipse.hace("salta", 1.4)
			eclipse.pone_cara("cariño", 8.0)
			eclipse.alegra(0.35)
			if suma("regalo"):
				recorda("te regaló %s de tu jardín" % ("un tomate" if que == "tomate" else "una flor"))
			return [Frases.de(Frases.CONTESTA["regalo"]), "Te acaba de dar %s." % ("un tomate" if que == "tomate" else "una flor")]
		"sienta":
			eclipse.pone_cara("feliz")
	if q in ["baila", "choca", "saluda", "salta"]:
		eclipse.hace(q, {"baila": 7.0, "choca": 1.5}.get(q, 2.2))
		eclipse.alegra(0.08)
		if q == "baila":
			if not sonidos.musica.playing:
				suena("tambor", 1.1)
			suma("baile")
		elif q == "choca":
			get_tree().create_timer(0.35).timeout.connect(func() -> void: suena("golpe", 2.2))
	return [Frases.de(Frases.CONTESTA.get(q, ["Bueno."])), {"baila": "Están bailando juntos.", "choca": "Chocaron las manos.", "sienta": "Se sientan un rato."}.get(q, "")]

func _manda(texto: String) -> void:
	texto = texto.strip_edges()
	if texto == "":
		return
	if esperando:
		_corta_ia()
	p.escribe.text = ""
	cierra_en = -1.0
	if recuerdos.nombre == "":
		recuerdos.nombre = _saca_nombre(texto)
		mia.letrero.text = recuerdos.nombre
		guarda()
		_empieza_ia()
		p.escribe.placeholder_text = "Escríbele algo a Eclipse"
		eclipse.pone_cara("feliz")
		_botones()
		_habla("Mucho gusto, %s. Siéntete en tu casa. Hablando de eso: la cúpula del otro lado del túnel está vacía, y me gustaría que fuera tuya. ¿Qué te trae por la Luna?" % recuerdos.nombre)
		return
	escribi += 1
	var q := Frases.pedido(texto)
	var r := _accion(q) if q != "" else ["", ""]
	if q != "":
		_botones()
	else:
		var c := Frases.cara_de(texto)
		if c == "triste":
			eclipse.pone_cara("triste", 6.0)
	if not hay_ia():
		_habla(r[0] if q != "" else _sin_ia(texto))
		return
	turno += 1
	esperando = true
	completo = false
	llego = ""
	espera = 0.0
	voces.clear()
	voz3d.stop()
	p.dice.text = ""
	letras = 0.0
	puente.di({"que": "habla", "n": turno, "texto": texto, "ahora": _ahora(r[1])})

func _corta_ia() -> void:
	puente.di({"que": "corta"})
	turno += 1
	esperando = false
	completo = true

static func _saca_nombre(t: String) -> String:
	for p in ["me llamo ", "mi nombre es ", "soy ", "dime ", "me dicen "]:
		var i := t.to_lower().find(p)
		if i >= 0:
			t = t.substr(i + p.length())
			break
	t = t.split(",")[0].split(".")[0].strip_edges()
	t = " ".join(t.split(" ", false).slice(0, 2)).left(24)
	return t.capitalize() if t == t.to_lower() else t

func _sin_ia(t: String) -> String:
	var q := t.to_lower()
	for k in Frases.SIN_IA:
		for x in k.split("|"):
			if x in q:
				return Frases.SIN_IA[k].format({"haciendo": Frases.yo(eclipse.haciendo), "hoy": Frases.hoy_yo(Frases.hoy()[0]), "animo": {"muy feliz": "¡Muy bien! Hoy ando contento.", "contento": "Bien, contento.", "tranquilo": "Tranquilo, como todo en la Luna.", "con sueño": "Con un poco de sueño."}.get(eclipse.como_esta(), "Más o menos hoy, pero mejor ahora que viniste.")})
	return "Me encantaría contestarte bien, pero todavía no tengo la IA encendida. Se pone en el menú (Esc), en «La IA y la voz»." if not recuerdos.has("sin_ia") else Frases.de(["Mmm, eso no lo sé.", "Cuéntame más.", "Eso me lo tendría que pensar con la IA encendida."])

## Lo que llega del puente
func _llega(d: Dictionary) -> void:
	match d.get("de", ""):
		"estado":
			estado = d
			if p.ajustes.visible:
				_ajustes()
		"habla":
			if int(d.get("n", 0)) != turno or not hablando:
				return
			if d.has("trozo"):
				esperando = false
				if llego == "":
					eclipse.gesto = ""
					letras = 0.0
				llego += str(d.trozo)
				p.dice.text = llego
			elif d.get("fin", false):
				esperando = false
				completo = true
				if str(d.get("texto", "")) == "":
					var e := str(d.get("error", ""))
					print("la IA no contestó: ", e)
					_habla("Uf, hoy la IA ya no me da más respuestas. Prueba más rato, o cámbiala en el menú." if "429" in e else "Perdón, se me fue la idea. ¿Me lo dices de nuevo?")
				else:
					var c := Frases.cara_de(str(d.texto))
					if c != "":
						eclipse.pone_cara(c)
						if c == "feliz" and "jaja" in str(d.texto).to_lower():
							eclipse.hace("ríe", 1.6)
		"voz":
			if hablando and int(d.n) == turno or int(d.n) == -1:
				voces.append(d)
				_otra_voz()
		"oye":
			_oye(d)
		"recuerda":
			var t := str(d.get("nota", ""))
			if t != "":
				if nota_mia >= 0 and nota_mia < recuerdos.notas.size():      # una sola frase por visita, aunque conversen varias veces
					recuerdos.notas[nota_mia] = t
				else:
					recuerdos.notas = (recuerdos.notas + [t]).slice(-12)
					nota_mia = recuerdos.notas.size() - 1
				guarda()
		"descarga":
			if d.get("fin", false):
				estado["bajando"] = "" if d.get("bien", false) else str(d.get("dice", "No se pudo descargar."))
				if estado.bajando == "" and not d.get("bien", false):
					estado.bajando = "No se pudo descargar."
				puente.di({"que": "estado"})
				if d.cual == "liviana" and d.get("bien", false) and recuerdos.nombre != "":
					_empieza_ia()
			elif d.has("p"):
				estado["bajando"] = "Descargando: %d %%" % int(d.p)
			if p.ajustes.visible:
				_ajustes()

func _habla(t: String) -> void:
	turno += 1
	completo = true
	esperando = false
	p.dice.text = t
	llego = t
	letras = 0.0
	p.dice.visible_characters = 0
	voces.clear()
	voz3d.stop()
	var c := Frases.cara_de(t)
	if c != "" and eclipse.cara_dura <= 0.0:
		eclipse.pone_cara(c)
	if con_voz():
		puente.di({"que": "calla"})
		puente.di({"que": "di", "n": turno, "texto": t})

func _escribe_de_a_poco(d: float) -> void:
	if not p.panel.visible:
		return
	p.quien.text = "Eclipse  ·  " + eclipse.como_esta()
	if esperando:      # mientras piensa, se nota que está pensando
		espera += d
		if espera > 0.5 and eclipse.gesto == "":
			eclipse.hace("piensa", 60.0)
		p.dice.visible_characters = -1
		p.dice.text = (PIENSA[turno % PIENSA.size()] if espera > 1.1 else ".".repeat(1 + int(espera * 4.0) % 3))
		return
	var total := p.dice.get_total_character_count()
	if letras >= total:
		if completo and cierra_en >= 0.0 and not voz3d.playing and p.escribe.text == "":
			cierra_en -= d
			if cierra_en < 0.0:
				_termina(false)
		return
	letras = minf(total, letras + d * (44.0 + maxf(0.0, total - letras - 60.0) * 0.5))
	var n := int(letras)
	if n > p.dice.visible_characters and not con_voz():
		if n / 3 != p.dice.visible_characters / 3:
			suena("blip", randf_range(0.92, 1.12))
		eclipse.voz = 1.0
	p.dice.visible_characters = n

func _termina(despide := true) -> void:
	hablando = false
	eclipse.hablando = false
	if eclipse.gesto == "piensa":
		eclipse.gesto = ""
	p.panel.visible = false
	if esperando:
		_corta_ia()
	if oyendo:
		puente.di({"que": "no-oye"})
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if hay_ia() and escribi >= 2:
		puente.di({"que": "recuerda"})
	if despide and recuerdos.nombre != "" and not eclipse.sigue and tareas.actual == "" and charlas % 2 == 1:
		eclipse.hace("saluda", 1.8)
		dice_eclipse(Frases.de(DESPIDE).format({"n": recuerdos.nombre}))
	if not suma("charla"):
		guarda()

# ---------------------------------------------------------------- la voz y el micrófono
func _otra_voz() -> void:
	if voz3d.playing or voces.is_empty():
		return
	var d: Dictionary = voces.pop_front()
	var s := AudioStreamWAV.load_from_file(d.wav)
	if not s or s.data.is_empty():
		return
	sobre = PackedFloat32Array()
	var paso := int(s.mix_rate / 30.0) * 2
	if s.format == AudioStreamWAV.FORMAT_16_BITS:
		for i in range(0, s.data.size() - paso, paso):
			var m := 0
			for j in range(0, paso, 32):
				m = maxi(m, absi(s.data.decode_s16(i + j)))
			sobre.append(m / 32768.0)
	voz3d.stream = s
	voz3d.pitch_scale = 0.87 if d.get("aguda", false) else 1.0
	voz3d.play()

func _suena_la_voz() -> void:
	if voz3d.playing and not sobre.is_empty():
		eclipse.voz = maxf(eclipse.voz, clampf(sobre[clampi(int(voz3d.get_playback_position() * 30.0), 0, sobre.size() - 1)] * 2.6, 0.0, 1.0))

func _escucha() -> void:
	if oyendo:
		puente.di({"que": "no-oye"})
		return
	oyendo = true
	voz3d.stop()
	voces.clear()
	p.micro.text = "Abriendo el micrófono…"
	puente.di({"que": "oye"})

func _oye(d: Dictionary) -> void:
	if d.has("listo"):
		p.micro.text = "Te escucho…"
	elif d.has("parcial"):
		p.escribe.text = str(d.parcial)
		p.escribe.caret_column = p.escribe.text.length()
	else:
		oyendo = false
		p.micro.text = "Hablarle (Tab)"
		if d.has("error"):
			p.escribe.placeholder_text = str(d.error)
		elif hablando and str(d.get("texto", "")) != "":
			_manda(str(d.texto))
		elif hablando:
			p.escribe.placeholder_text = "No te escuché. Prueba de nuevo o escríbelo"

# ---------------------------------------------------------------- recuerdos
func _nuevos() -> Dictionary:
	return {"nombre": "", "visitas": 0, "notas": [], "juntos": [], "amistad": 0, "tuerca": false, "voz": true, "musica": false, "ultima": 0}

func _lee() -> void:
	recuerdos = _nuevos()
	var r = JSON.parse_string(FileAccess.get_file_as_string("user://recuerdos.json")) if FileAccess.file_exists("user://recuerdos.json") else null
	if r is Dictionary:
		recuerdos.merge(r, true)
	recuerdos["antes"] = recuerdos.ultima
	if foto == "":
		recuerdos.visitas = int(recuerdos.visitas) + 1

func guarda() -> void:
	recuerdos.ultima = Time.get_unix_time_from_system()
	var f := FileAccess.open("user://recuerdos.json", FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(recuerdos, " "))

## Borra lo que sabe de la persona. La casa y los muebles se quedan.
func _borra_recuerdos() -> void:
	var casa: Dictionary = mia.datos
	recuerdos = _nuevos().merged({"visitas": 1, "casa": casa, "tuerca": recuerdos.tuerca, "voz": recuerdos.voz, "musica": recuerdos.musica, "antes": 0}, true)
	nota_mia = -1
	mia.letrero.text = "Tu casa"
	puente.di({"que": "empieza"})
	guarda()
	_abre_cuaderno()

func _abre_cuaderno() -> void:
	var s := "Visitas: %d\nMi visita se llama: %s\n" % [recuerdos.visitas, recuerdos.nombre if recuerdos.nombre != "" else "todavía no sé"]
	if recuerdos.nombre != "":
		s += "Nosotros: %s\n" % amistad()
	s += "\nHoy %s.\n" % " y ".join(Frases.hoy().map(Frases.hoy_yo))
	if not recuerdos.juntos.is_empty():
		s += "\nLo que hemos hecho juntos:\n– " + "\n– ".join(recuerdos.juntos.map(_en_yo)) + "\n"
	s += "\nLo que anoté de nuestras charlas:\n– " + "\n– ".join(recuerdos.notas) if not recuerdos.notas.is_empty() else "\nTodavía no anoto nada de nuestras charlas."
	p.llena(p.cuaderno, s, [["Borrar todo lo que recuerda", _borra_recuerdos], ["Cerrar", func() -> void: _cierra(p.cuaderno)]])
	_abre(p.cuaderno)

static func _en_yo(q: String) -> String:
	for c in [["regaron", "regamos"], ["cocinaron", "cocinamos"], ["arreglaron", "arreglamos"], ["encontraron", "encontramos"], ["se dieron", "nos dimos"], ["le regalaste", "le regalé"], ["te regaló", "me regaló"], ["de tu jardín", "de mi jardín"], ["visitaste", "visité"], ["te gustó", "me gustó"]]:
		q = q.replace(c[0], c[1])
	return q

# ---------------------------------------------------------------- menú y ajustes
func _hojas() -> void:
	p.manda.connect(_manda)
	p.sale.connect(_termina)
	p.micro.pressed.connect(_escucha)
	p.cuaderno = p.hoja("El cuaderno de Eclipse", [], 0.14, 0.86)
	p.menu = p.hoja("La casa de Eclipse", [])
	p.ajustes = p.hoja("La IA y la voz", [])

func _menu() -> void:
	p.llena(p.menu, "Caminar: W A S D   ·   Mirar: mouse   ·   Saltar: espacio\nUsar y hablar: E   ·   Cambiar un mueble: C   ·   Hablarle con la voz: Tab\n\nTu casa está al otro lado del túnel de vidrio: elige los muebles y los colores, e invita a Eclipse.\n\nEclipse vive con la hora de tu PC. La IA solo se usa cuando le hablas, y lo que recuerda queda en este PC: míralo o bórralo en su cuaderno, en el escritorio del taller.", [
		["Seguir", func() -> void: _cierra(p.menu)], ["La IA y la voz", _ajustes], ["Música: sí" if recuerdos.musica else "Música: no", func() -> void:
			recuerdos.musica = not recuerdos.musica
			sonidos.pone_musica(recuerdos.musica)
			guarda()
			_menu()], ["Pantalla completa", _agranda], ["Volver a la Tierra", _sale]])
	_abre(p.menu)

func _ajustes() -> void:
	p.menu.visible = false
	var ia := str(estado.get("ia", ""))
	var s := {"liviana": "Eclipse piensa con la IA de este juego. Corre en tu PC y no usa internet.", "pc": "Eclipse piensa con la IA que elegiste en la app Eclipse, en tu PC.", "api": "Eclipse piensa con tu servicio de internet («Mi API»). Lo que escribes sale de tu PC."}.get(ia, "Eclipse todavía no tiene una IA: contesta con frases preparadas.") as String
	var l := []
	if estado.get("motor", false):
		if not estado.get("liviana", false):
			s += "\n\nLa IA de este juego contesta más rápido y pesa %s. Se elige porque fue la que mejor conversó y contestó en nuestras pruebas en español." % estado.get("pesa", "")
			l.append(["Descargar la IA del juego", _baja.bind("liviana")])
		else:
			l.append(["Usar la IA de la app Eclipse", _cual.bind("mia")] if ia == "liviana" else ["Usar la IA de este juego", _cual.bind("liviana")])
			l.append(["Borrar la IA del juego", func() -> void: puente.di({"que": "borra"})])
	else:
		s += "\n\nPara tener una IA en el PC hace falta el motor de MoonOS: se instala en la app Eclipse, en «Modelo»."
	if estado.get("voz", false):
		s += "\n\nVoz: " + ("encendida." if recuerdos.voz else "apagada.")
		l.append(["Voz: sí" if recuerdos.voz else "Voz: no", func() -> void:
			recuerdos.voz = not recuerdos.voz
			puente.di({"que": "voz", "si": recuerdos.voz})
			voz3d.stop()
			guarda()
			_ajustes()])
		if not estado.get("propia", false):
			s += " Usa la de Luna, un poco más grave. También tiene una propia (63 MB)."
			l.append(["Descargar su voz", _baja.bind("voz")])
	else:
		s += "\n\nVoz: no encontré la voz de Luna en este PC."
	if str(estado.get("bajando", "")) != "":
		s += "\n\n" + str(estado.bajando)
	l.append(["Listo", func() -> void: _cierra(p.ajustes)])
	p.llena(p.ajustes, s, l)
	if not p.ajustes.visible:
		_abre(p.ajustes)

func _baja(cual: String) -> void:
	if str(estado.get("bajando", "")).begins_with("Descargando"):
		return
	estado["bajando"] = "Descargando: 0 %"
	puente.di({"que": "descarga", "cual": cual})
	_ajustes()

func _cual(q: String) -> void:
	puente.di({"que": "elige", "ia": q})
	if recuerdos.nombre != "":
		_empieza_ia()

func _abre(q: Control) -> void:
	q.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

func _cierra(q: Control) -> void:
	q.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _agranda() -> void:
	var w := get_window()
	w.mode = Window.MODE_WINDOWED if w.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN
