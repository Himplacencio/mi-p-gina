class_name Tareas
extends Node3D
## Las cosas que se hacen juntos: regar, cocinar, buscar piezas para Tuerca y encontrar a Tuerca cuando se pierde. Son reglas, sin IA.

const TEXTO := {      ## [cómo se llama arriba, qué dice Eclipse al pedirlo, qué sabe la IA, cómo queda en los recuerdos, qué dice al final]
	"regar": ["Regar las plantas con una gota", "¡Sí, por favor! Hay seis plantas con sed: son las que tienen una gota. Toma mi regadera, yo parto por este lado.", "Tu visita se ofreció a ayudarte y aceptaste: van a regar juntos las seis plantas con sed y ya tiene la regadera.", "regaron las plantas del jardín", "¡Listo! Mira cómo se pararon altiro. Solo me habría tomado el doble."],
	"cocinar": ["Sacar tres tomates maduros", "¡Qué bueno! Voy a hacer sopa. ¿Me traes tres tomates maduros del jardín? Son los que brillan. Yo pongo la olla.", "Tu visita se ofreció a ayudarte y aceptaste: te va a traer tres tomates del jardín para hacer sopa juntos.", "cocinaron una sopa de tomate", "Quedó buenísima. Y no se quemó nada, así que fuiste tú."],
	"piezas": ["Buscar las tres piezas de Tuerca", "¡Sí! Quiero que Tuerca, mi robot, vuelva a andar, y me faltan tres piezas: una batería, una rueda y una antena. Se me cayeron por el jardín, y creo que una quedó cerca de tu casa.", "Tu visita se ofreció a ayudarte y aceptaste: va a buscar las tres piezas que faltan para arreglar a Tuerca, tu robot. Una quedó cerca de su casa.", "arreglaron a Tuerca, el robot", "¡Funciona! Tuerca, saluda. Esto lo arreglamos entre los dos, así que también es tu amigo."],
	"busca": ["Encontrar a Tuerca", "¡Uf, sí! Tuerca se perdió otra vez. Si te quedas en silencio vas a escuchar su pitido.", "Tu visita se ofreció a ayudarte y aceptaste: va a buscar a Tuerca, tu robot, que se perdió y hace un pitido.", "encontraron a Tuerca", "¡Ahí estás, pillo! Gracias por traerlo. Le voy a poner un cascabel."],
}
const SECAS := [Vector3(-4.35, 1.15, 4.3), Vector3(-4.35, 1.15, 5.4), Vector3(-4.35, 1.15, 6.5), Vector3(4.35, 1.55, 4.3), Vector3(4.35, 1.55, 5.4), Vector3(4.35, 1.55, 6.5)]
const MADUROS := [Vector3(4.42, 0.95, 4.5), Vector3(4.40, 0.80, 5.6), Vector3(4.42, 1.05, 6.7)]
const PIEZAS := [["la batería", Vector3(7.6, 0.2, 9.6)], ["la rueda", Vector3(-8.7, 0.2, 9.4)], ["la antena", Vector3(24.2, 0.25, -4.6)]]
const ESCONDITES := [Vector3(-8.6, 0.05, 8.2), Vector3(8.6, 0.05, 3.4), Vector3(-6.2, 0.05, -4.8), Vector3(5.9, 0.05, -5.6), Vector3(24.3, 0.05, 5.6), Vector3(-1.6, 0.05, 12.6), Vector3(33.8, 0.05, 5.2)]
var c: Node3D                  ## la escena
var actual := ""
var van := 0
var total := 0
var cosas: Array = []
var marcas: Array[Node3D] = []
var en_mano: Node3D
var t := 0.0
var turno_de_el := 0.0

func dia() -> Dictionary:
	var hoy := Time.get_date_string_from_system()
	var d: Dictionary = c.recuerdos.get("dia", {})
	if d.get("fecha", "") != hoy:
		d = {"fecha": hoy, "hechas": []}
		c.recuerdos["dia"] = d
	return d

func propone() -> String:
	var robot := "busca" if c.recuerdos.get("tuerca", false) else "piezas"
	var orden := ["regar", "cocinar", robot]
	var toca := Eclipse.toca(c.hora)[0] as String
	var primero: String = {"regar": "regar", "comer": "cocinar", "arreglar": robot}.get(toca, "")
	if primero != "":
		orden.erase(primero)
		orden.push_front(primero)
	for o in orden:
		if o not in dia().hechas:
			return o
	return ""

func queda() -> String:
	return TEXTO[actual][0] + ("  %d de %d" % [van, total] if total > 0 else "") if actual != "" else ""

func _marca(donde: Vector3, color: Color, forma := "gota") -> Node3D:
	var n := Node3D.new()
	n.position = donde
	n.set_meta("y", donde.y)
	add_child(n)
	var m := Piezas.mat(color, 1.1)
	if forma == "gota":
		Piezas.bola(n, 0.065, m, Vector3.ZERO, Vector3.ONE, 14)
		Piezas.tubo(n, 0.0, 0.058, 0.13, m, Vector3(0, 0.085, 0), Vector3.ZERO, false, 14)
	elif forma == "tomate":
		Piezas.bola(n, 0.085, m, Vector3.ZERO, Vector3(1, 0.9, 1), 16)
		Piezas.bola(n, 0.03, Piezas.mat(Color("5fa85a")), Vector3(0, 0.075, 0), Vector3(1.4, 0.5, 1.4), 8)
	else:
		Piezas.caja(n, Vector3(0.16, 0.16, 0.16), Piezas.mat(Color("a7b2c8"), 0.0, 0.4, 0.5), Vector3.ZERO, Vector3(20, 35, 0))
		Piezas.bola(n, 0.05, m, Vector3(0, 0.02, 0.08))
		Piezas.aro(n, 0.20, 0.23, m, Vector3(0, -0.12, 0))
	marcas.append(n)
	return n

func _saca(n: Node3D) -> void:
	marcas.erase(n)
	n.queue_free()
	cosas = cosas.filter(func(x: Array) -> bool: return x.size() < 6 or x[5] != n)

func empieza(que: String) -> void:
	limpia()
	actual = que
	van = 0
	var e: Eclipse = c.eclipse
	match que:
		"regar":
			total = 6
			c.lleva("regadera")
			for p in SECAS:
				var n := _marca(p, Color("6fc8ff"))
				cosas.append([p * Vector3(1, 0, 1) + Vector3(0, 0.8, 0), 1.5, "Regar", _riega.bind(n), null, n])
			var lado: float = signf(c.visita.position.x)
			e.encarga("macetas_a" if lado >= 0.0 else "macetas_b", "regar")
			turno_de_el = 9.0
		"cocinar":
			total = 3
			for p in MADUROS:
				var n := _marca(p, Color("ff5a3c"), "tomate")
				cosas.append([p, 1.4, "Sacar el tomate", _tomate.bind(n), null, n])
			e.encarga("cocina", "comer")
		"piezas":
			total = 3
			for p in PIEZAS:
				var n := _marca(p[1] + Vector3(0, 0.15, 0), Color("6fe3ff"), "pieza")
				cosas.append([p[1], 1.6, "Recoger " + p[0], _pieza.bind(n, p[0]), null, n])
			e.encarga("taller", "arreglar")
		"busca":
			total = 0
			var donde: Vector3 = ESCONDITES.pick_random()
			c.tuerca.esconde(donde)
			cosas.append([donde + Vector3(0, 0.25, 0), 1.7, "¡Te encontré, Tuerca!", _encontrado])
			e.encarga("entrada", "quieto")
	c.muestra_tarea()

func limpia() -> void:
	for n in marcas:
		n.queue_free()
	marcas.clear()
	cosas.clear()
	actual = ""
	total = 0
	c.lleva("")
	c.muestra_tarea()

func _riega(n: Node3D) -> void:
	if not c.riega():
		return
	await get_tree().create_timer(0.9).timeout
	if n in marcas:
		_saca(n)
		_suma()

func _tomate(n: Node3D) -> void:
	_saca(n)
	c.lleva("tomate")
	c.suena("toma")
	_suma()
	if van == total:
		total = 0
		cosas.append([Vector3(-3.0, 0.9, -2.9), 1.4, "Echar los tomates a la olla", _olla])
		c.muestra_tarea("Llevar los tomates a la olla de Eclipse")

func _olla() -> void:
	cosas.clear()
	c.lleva("")
	c.suena("agua")
	c.muestra_tarea("La sopa se está haciendo…")
	c.dice_eclipse(["Ahora, paciencia. La sopa no se apura.", "Revuelve tú, que yo soy de los que queman."].pick_random())
	var v := Piezas.gotas(self, 30, 1.6, Vector3(-3.15, 1.25, -3.35), Color(0.9, 0.92, 1.0, 0.35), 0.05)
	v.direction = Vector3.UP
	v.gravity = Vector3(0, 0.1, 0)
	marcas.append(v)
	await get_tree().create_timer(6.0).timeout
	if actual != "cocinar":
		return
	c.muestra_tarea("Probar la sopa")
	cosas.append([Vector3(-3.0, 0.9, -2.9), 1.4, "Probar la sopa", func() -> void:
		c.suena("toma")
		termina()])

func _pieza(n: Node3D, cual: String) -> void:
	_saca(n)
	c.suena("toma")
	c.aviso_suelto("Encontraste %s." % cual)
	_suma()
	if van == total:
		total = 0
		cosas.append([Vector3(0.35, 0.95, -7.0), 1.7, "Darle las piezas a Eclipse", _arma])
		c.muestra_tarea("Llevar las piezas al taller de Eclipse")

func _arma() -> void:
	cosas.clear()
	c.muestra_tarea("Eclipse está armando a Tuerca…")
	c.dice_eclipse("A ver… esto va aquí, esto gira… sujeta esa parte, por favor.")
	c.eclipse.encarga("taller", "arreglar", 6.0, func() -> void:
		c.recuerdos["tuerca"] = true
		c.tuerca.despierta(Vector3(0.9, 0.12, -5.9), c.eclipse)
		c.suena("bip")
		termina())

func _encontrado() -> void:
	cosas.clear()
	c.suena("bip")
	c.tuerca.perdido = false
	c.tuerca.sigue_a = c.visita
	c.muestra_tarea("Llevar a Tuerca con Eclipse")

func _suma() -> void:
	van += 1
	if actual == "regar" and van >= total:
		termina()
	else:
		c.muestra_tarea()

func termina() -> void:
	var que := actual
	limpia()
	dia().hechas.append(que)
	c.recuerdos["amistad"] = int(c.recuerdos.get("amistad", 0)) + 2
	c.recorda(TEXTO[que][3])
	var e: Eclipse = c.eclipse
	e.libre()
	e.alegra(0.4)
	e.hace(["salta", "choca"].pick_random(), 2.2)
	c.suena("listo")
	c.dice_eclipse(TEXTO[que][4])
	var k := ""      # y un regalo para la casa de la visita
	for p in Frases.REGALA:
		if p not in c.mia.datos.regalos:
			k = p
			break
	if k != "":
		await get_tree().create_timer(6.5).timeout
		c.regalo(k)
	c.guarda()

func _process(d: float) -> void:
	t += d
	for n in marcas:
		if n.has_meta("y"):
			n.position.y = float(n.get_meta("y")) + sin(t * 2.6 + n.position.z) * 0.05
			n.rotation.y = t * 1.4
	if actual == "regar" and c.eclipse.camino.is_empty() and not c.hablando:      # él también riega, por su lado
		turno_de_el -= d
		if turno_de_el <= 0.0:
			turno_de_el = 8.0
			for n in marcas:
				if signf(n.position.x) == signf(c.eclipse.position.x):
					_saca(n)
					_suma()
					break
	elif actual == "busca" and c.tuerca.sigue_a == c.visita and c.tuerca.position.distance_to(c.eclipse.position) < 3.0:
		c.tuerca.sigue_a = c.eclipse
		c.tuerca.huella.clear()
		termina()
