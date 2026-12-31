class_name Trabajos
extends Node3D
## Los trabajos de la plaza: repartir paquetes, reponer los estantes y atender la caja. Se pagan en monedas del juego.

const NOMBRES := {"reparto": "Repartir paquetes", "bodega": "Reponer los estantes", "caja": "Atender la caja"}
const CLIENTES := [["Tornasol", "4fb3a5", 2], ["Remache", "d2694f", 0], ["Lila", "b79bff", 1], ["Bujía", "e0a04a", 0], ["Óxido", "8a5a3c", 2]]
var c: Node3D
var actual := ""
var van := 0
var total := 0
var ganado := 0
var cosas: Array = []
var marca: Node3D
var destino := {}
var t := 0.0
var empezo := 0.0
var faltan: Array = []
var cliente: Vecino
var mesa: Node3D

func queda() -> String:
	match actual:
		"reparto": return ("Llevar el paquete a %s  ·  %d m" % [destino.nombre, roundi(c.visita.position.distance_to(donde()))]).replace(" a el ", " al ") if c.en_mano == "paquete" else "Buscar el paquete en el Correo"
		"bodega": return "%s  ·  %d de %d" % ["Poner la caja en el estante marcado" if c.en_mano == "caja" else "Sacar una caja de la bodega", van, total]
		"caja": return "Cliente %d de %d  ·  llevas %d" % [mini(van + 1, total), total, ganado]
	return ""

func donde() -> Vector3:
	return destino.vecino.position + Vector3(0, 0.9, 0) if destino.has("vecino") else destino.lugar

func empieza(q: String) -> void:
	deja()
	actual = q
	van = 0
	ganado = 0
	empezo = t
	match q:
		"reparto":
			var l := [{"nombre": "el buzón de Eclipse", "lugar": Vector3(1.55, 1.1, 2.6), "paga": 12, "tiempo": 45.0}, {"nombre": "tu casa", "lugar": Vector3(22.6, 1.1, 1.5), "paga": 20, "tiempo": 75.0},
				{"nombre": "Nona", "vecino": c.plaza.de("nona"), "paga": 8, "tiempo": 30.0}, {"nombre": "Pixel", "vecino": c.plaza.de("pixel"), "paga": 8, "tiempo": 30.0}, {"nombre": "el telescopio del jardín", "lugar": Vector3(6.2, 1.2, 8.7), "paga": 16, "tiempo": 55.0}]
			l = l.filter(func(x: Dictionary) -> bool: return x.nombre != destino.get("nombre", ""))
			destino = l.pick_random()
			c.lleva("paquete")
			c.dice(c.plaza.de("cobre"), "Este va para %s. Si llegas antes de %d segundos, hay propina." % [destino.nombre, int(destino.tiempo)])
			_marca(donde())
			cosas = [[donde(), 1.8, "Entregar el paquete", _entrega]]
		"bodega":
			total = 4
			faltan = Plaza.PRODUCTOS.keys().slice(0, 8)
			faltan.shuffle()
			c.dice(c.plaza.de("bulon"), "Saca una caja de acá y ponla donde está la marca. Son cuatro.")
			_bodega()
		"caja":
			total = 5
			var ch: Vecino = c.plaza.de("chispa")
			ch.position = Vector3(-27.05, 0.04, -6.35)
			c.visita.position = Vector3(-27.05, 0.05, -4.6)
			c.giro = Vector2(PI / 2.0, -0.18)
			c.dice(ch, "¡Gracias por cubrirme! Suma, cobra y da el vuelto justo.")
			_cliente()
	c.muestra_tarea()

func deja() -> void:
	if marca:
		marca.queue_free()
		marca = null
	if cliente:
		cliente.queue_free()
		cliente = null
	if mesa:
		mesa.queue_free()
		mesa = null
	if actual == "caja":
		c.plaza.de("chispa").position = Vector3(-27.05, 0.04, -4.6)
		if c.visita.position.x > -27.5 and Plaza.adentro(c.visita.position):
			c.visita.position = Vector3(-29.2, 0.05, -4.6)
		if c.p.elige.visible:
			c._cierra(c.p.elige)
	if c.en_mano in ["paquete", "caja"]:
		c.lleva("")
	cosas = []
	actual = ""
	total = 0

func _marca(p: Vector3) -> void:
	if marca:
		marca.queue_free()
	marca = Node3D.new()
	add_child(marca)
	var m := Piezas.mat(Color("ffb35c"), 1.6)
	Piezas.tubo(marca, 0.13, 0.0, 0.22, m, Vector3(0, 0.55, 0), Vector3.ZERO, false, 4)
	Piezas.aro(marca, 0.22, 0.26, m, Vector3(0, 0.02, 0))
	marca.position = p

func _paga(cuanto: int, dice: String, q: String, vecino: String) -> void:
	deja()
	c.monedas(cuanto)
	c.suena("listo")
	c.dice(c.plaza.de(vecino), dice)
	c.recuerdos.trabajos[q] = int(c.recuerdos.trabajos.get(q, 0)) + 1
	c.recuerdos["ultimo_trabajo"] = {"reparto": "repartió paquetes para el Correo Lunar", "bodega": "ordenó los estantes del Súper Cráter", "caja": "atendió la caja del Súper Cráter"}[q]
	c.muestra_tarea()
	c.aviso_suelto("Ganaste %d monedas." % cuanto)
	c.guarda()

func _entrega() -> void:
	var rapido: bool = t - empezo < destino.tiempo
	if destino.has("vecino"):
		destino.vecino.hace("salta", 1.4)
	_paga(destino.paga + (5 if rapido else 0), "¡Entregado y a tiempo! Hay propina. ¿Otro?" if rapido else "Entregado. Lento, pero seguro. ¿Otro?", "reparto", "cobre")

func _bodega() -> void:
	c.muestra_tarea()
	if van >= total:
		_paga(18, "Derechitos. Muy bien. Toma.", "bodega", "bulon")
	elif c.en_mano == "caja":
		var p: Vector3 = c.plaza.lugar[faltan[van]]
		_marca(p)
		cosas = [[p, 1.9, "Poner la caja", func() -> void:
			van += 1
			c.lleva("")
			c.suena("golpe", 1.6)
			_bodega()]]
	else:
		_marca(Plaza.BODEGA + Vector3(0.1, 0.35, 0.05))
		cosas = [[Plaza.BODEGA + Vector3(0, 0.3, 0), 1.9, "Sacar una caja", func() -> void:
			c.lleva("caja")
			c.suena("toma")
			_bodega()]]

func _cliente() -> void:
	if van >= total:
		var p := ganado + 5
		_paga(p, "¡Qué manera de atender! Te ganaste %d." % p if ganado >= 12 else "Gracias. Con práctica sale más rápido.", "caja", "chispa")
		return
	c.muestra_tarea()
	if cliente:
		cliente.queue_free()
	if mesa:
		mesa.queue_free()
	var q: Array = CLIENTES[(van + int(empezo)) % CLIENTES.size()]
	cliente = Vecino.new("pixel", Vector3(-29.0, 0.04, -4.6), 90.0)
	cliente.datos = {"nombre": q[0], "color": q[1], "cabeza": q[2], "tono": 1.0, "oficio": "cliente", "gusta": ""}
	cliente.quien = "cliente"
	add_child(cliente)
	cliente.visita = c.visita
	cliente.hace("saluda", 1.4)
	mesa = Node3D.new()
	mesa.position = Plaza.CAJA + Vector3(0, 0.03, 0)
	add_child(mesa)
	var ids := Plaza.PRODUCTOS.keys().slice(0, 8)
	ids.shuffle()
	var lista := []
	var suma := 0
	for i in 2 + mini(1, van / 2):
		lista.append("%s %d" % [str(Plaza.PRODUCTOS[ids[i]][0]).to_lower(), Plaza.PRODUCTOS[ids[i]][1]])
		suma += int(Plaza.PRODUCTOS[ids[i]][1])
		Plaza.producto(mesa, ids[i], Vector3(-0.05, 0, -0.55 + i * 0.35), 90.0)
	var paga := 10 if suma < 10 else (20 if suma < 20 else 50)
	var bien := paga - suma
	var otros := [bien]
	for x in [1, -1, 2, 10, -2, 5]:
		if otros.size() < 4 and bien + x > 0 and bien + x < paga:
			otros.append(bien + x)
	otros.shuffle()
	var l := []
	for x in otros:
		l.append(["%d" % x, false, _vuelto.bind(x, bien)])
	c.p.pone_elige("%s lleva: %s.  Paga con %d." % [q[0], ", ".join(lista), paga], [["El vuelto", l]], [["Dejar el turno", func() -> void:
		deja()
		c.muestra_tarea()]])
	c._abre(c.p.elige)

func _vuelto(x: int, bien: int) -> void:
	if x == bien:
		ganado += 3
		c.suena("listo", 1.3)
		cliente.hace("salta", 1.0)
		c.p.suelta(Frases.de(["%s: Justo. ¡Gracias!", "%s: Perfecto, que tengas buen día.", "%s: ¡Qué rápido!"]) % cliente.datos.nombre)
	else:
		c.suena("golpe", 0.8)
		c.p.suelta("%s: Mmm, eran %d. No pasa nada." % [cliente.datos.nombre, bien])
	van += 1
	_cliente()

func _process(d: float) -> void:
	t += d
	if marca:
		if actual == "reparto":
			marca.position = donde()
			cosas[0][0] = donde()
		marca.rotation.y = t * 2.0
		marca.get_child(0).position.y = 0.55 + sin(t * 3.0) * 0.06
	if actual == "reparto" and not c.p.tarea.has_meta("suelto"):
		c.p.tarea.text = queda()
