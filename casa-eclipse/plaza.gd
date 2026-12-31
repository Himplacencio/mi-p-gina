class_name Plaza
extends Node3D
## La plaza: el supermercado, el correo, el tablero de trabajos y los robots vecinos.

const CENTRO := Vector3(-30, 0, 0)
const RADIO := 12.0
const PUERTA := Vector3(-31, 0, -2.5)
const CAJA := Vector3(-27.9, 0.95, -4.6)
const BODEGA := Vector3(-34.9, 0.4, -3.7)
const CORREO := Vector3(-24.9, 0.9, 6.1)
const TABLERO := Vector3(-21.8, 1.3, 2.6)
## [nombre, precio, qué se siente al comerlo («» si no se come)]
const PRODUCTOS := {
	"pan": ["Pan", 4, "Crujiente por fuera. Todavía está tibio."],
	"sopa": ["Sopa en lata", 6, "No es como la de Eclipse, pero abriga."],
	"galletas": ["Galletas", 5, "De chispas. Te comiste tres sin darte cuenta."],
	"manzana": ["Manzana", 3, "Jugosa. Un pedazo salió flotando."],
	"cafe": ["Café", 5, "Ahora caminas un poco más rápido. O eso crees."],
	"jugo": ["Jugo", 4, "De naranja lunar. Fresquito."],
	"pizza": ["Pizza", 12, "El queso se estira más con poca gravedad."],
	"helado": ["Helado", 7, "Acá se derrite lentísimo. Es el lugar perfecto."],
	"peluche": ["Peluche de Tuerca", 25, ""],
	"libro": ["Libro de estrellas", 18, ""],
}
var vecinos: Array[Vecino] = []
var lugar := {}                ## dónde está cada producto
var hojas: Array[Node3D] = []
var luces: Array = []
var anda := 0.0
var estatua: Node3D

static func adentro(p: Vector3) -> bool:
	return p.x > -35.5 and p.x < -26.5 and p.z > -8.5 and p.z < -2.5

func armar() -> void:
	name = "Plaza"
	var az := RandomNumberGenerator.new()
	az.seed = 11
	for m in [[Vector3(-37.6, 0, 3.4), 3.2], [Vector3(-23.6, 0, -6.4), 2.6], [Vector3(-32.0, 0, 9.0), 2.2]]:
		Piezas.tubo(self, m[1], m[1] + 0.12, 0.05, Piezas.mat(Color("4c8748")), m[0] + Vector3(0, 0.02, 0), Vector3.ZERO, false, 36)
	Piezas.tubo(self, 3.7, 3.8, 0.04, Piezas.mat(Color("8f93a3")), Vector3(-30, 0.01, 2.4), Vector3.ZERO, false, 48)
	Piezas.tubo(self, 2.9, 2.9, 0.045, Piezas.mat(Color("b9a48c")), Vector3(-30, 0.012, 2.4), Vector3.ZERO, false, 48)
	Piezas.caja(self, Vector3(9.0, 0.03, 1.8), Piezas.mat(Color("8f93a3")), Vector3(-22.4, 0.005, 0.2))
	Piezas.caja(self, Vector3(3.0, 0.03, 2.4), Piezas.mat(Color("8f93a3")), Vector3(-31, 0.01, -1.6))
	# la estatua del centro
	Piezas.tubo(self, 0.55, 0.70, 0.55, Piezas.mat(Color("c9d2e4")), Vector3(-30, 0.28, 2.4), Vector3.ZERO, true)
	estatua = Node3D.new()
	estatua.position = Vector3(-30, 1.25, 2.4)
	add_child(estatua)
	Piezas.aro(estatua, 0.42, 0.54, Piezas.mat(Color("ffb35c"), 1.6), Vector3.ZERO, Vector3(90, 0, 0))
	Piezas.bola(estatua, 0.42, Piezas.mat(Color("14172b"), 0.0, 0.3))
	for a in [Vector3(-38.0, 0, 3.6), Vector3(-23.2, 0, -6.9), Vector3(-32.6, 0, 9.4)]:
		Piezas.tubo(self, 0.10, 0.18, 1.7, Piezas.mat(Color("80573a")), a + Vector3(0, 0.85, 0), Vector3.ZERO, true, 12)
		for i in 6:
			Piezas.bola(self, az.randf_range(0.5, 0.7), Piezas.mat(Color("7cc274") if i % 2 else Color("559a5e")), a + Vector3(cos(i * 2.4) * 0.5, 1.9 + (i % 3) * 0.3, sin(i * 2.4) * 0.5), Vector3(1, 0.85, 1), 14)
	for b in [[Vector3(-33.9, 0, 3.6), 90.0], [Vector3(-28.0, 0, 6.2), 200.0]]:
		var n := Node3D.new()
		n.position = b[0]
		n.rotation_degrees.y = b[1]
		add_child(n)
		Piezas.caja(n, Vector3(1.7, 0.08, 0.5), Piezas.mat(Color("b98552")), Vector3(0, 0.46, 0), Vector3.ZERO, true)
		Piezas.caja(n, Vector3(1.7, 0.42, 0.07), Piezas.mat(Color("b98552")), Vector3(0, 0.86, -0.24), Vector3(-10, 0, 0))
		for x in [-0.7, 0.7]:
			Piezas.caja(n, Vector3(0.08, 0.46, 0.46), Piezas.mat(Color("6b7286")), Vector3(x, 0.23, 0))
	for p in [Vector3(-26.6, 0, -0.8), Vector3(-34.2, 0, -0.6), Vector3(-26.6, 0, 5.0), Vector3(-33.6, 0, 5.9)]:
		Piezas.tubo(self, 0.04, 0.06, 2.3, Piezas.mat(Color("3a3f58")), p + Vector3(0, 1.15, 0))
		Piezas.bola(self, 0.15, Piezas.mat(Color("ffd79c"), 2.0), p + Vector3(0, 2.38, 0))
	for p in [Vector3(-27.4, 2.6, 2.6), Vector3(-33.2, 2.6, 2.6)]:
		luces.append(Piezas.luz(self, Color("ffcf9a"), 1.3, 8.0, p))
	_super(az)
	_correo()
	_tablero()
	Piezas.juntar(self, hojas + [estatua])
	_vecinos()

func _cartel(t: String, donde: Vector3, giro: float, grande: float, color := Color("fff3dc")) -> Label3D:
	var l := Label3D.new()
	l.text = t
	l.font_size = 96
	l.pixel_size = grande
	l.outline_size = 0
	l.modulate = color
	l.position = donde
	l.rotation_degrees.y = giro
	add_child(l)
	return l

func _super(az: RandomNumberGenerator) -> void:
	var pared := Piezas.mat(Color("e6ebf5"))
	var rojo := Piezas.mat(Color("d8644c"))
	var piso := Piezas.mat(Color("dfe3ee"))
	var gris := Piezas.mat(Color("8a93a8"), 0.0, 0.5, 0.3)
	Piezas.caja(self, Vector3(9, 0.04, 6), piso, Vector3(-31, 0.02, -5.5))
	for x in 5:
		for z in 3:
			Piezas.caja(self, Vector3(0.88, 0.042, 0.95), Piezas.mat(Color("cdd4e4")), Vector3(-34.6 + x * 1.8 + (z % 2) * 0.9, 0.021, -7.6 + z * 2.0))
	Piezas.caja(self, Vector3(9.2, 3.1, 0.2), pared, Vector3(-31, 1.55, -8.5), Vector3.ZERO, true)
	for x in [-35.5, -26.5]:
		Piezas.caja(self, Vector3(0.2, 3.1, 6), pared, Vector3(x, 1.55, -5.5), Vector3.ZERO, true)
	for x in [-34.05, -27.95]:      # vitrinas del frente
		Piezas.caja(self, Vector3(2.9, 0.75, 0.2), rojo, Vector3(x, 0.375, -2.5), Vector3.ZERO, true)
		var v := Piezas.caja(self, Vector3(2.8, 1.45, 0.04), Piezas.mat(Color(0.7, 0.85, 1.0, 0.12), 0.0, 0.05), Vector3(x, 1.5, -2.5), Vector3.ZERO, true)
		v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for x in [-35.4, -32.55, -29.45, -26.6]:
		Piezas.caja(self, Vector3(0.14, 3.1, 0.24), gris, Vector3(x, 1.55, -2.5))
	Piezas.caja(self, Vector3(9.2, 0.9, 0.24), rojo, Vector3(-31, 2.70, -2.5))
	Piezas.caja(self, Vector3(9.6, 0.16, 6.6), gris, Vector3(-31, 3.18, -5.4))
	Piezas.caja(self, Vector3(9.0, 0.02, 6.0), piso, Vector3(-31, 3.09, -5.5))
	Piezas.caja(self, Vector3(8.6, 0.05, 0.9), rojo, Vector3(-31, 2.36, -2.0), Vector3(10, 0, 0))
	_cartel("SÚPER CRÁTER", Vector3(-31, 2.80, -2.36), 0, 0.0050)
	for x in [-33.2, -28.8]:
		for z in [-4.2, -6.8]:
			Piezas.caja(self, Vector3(1.6, 0.04, 0.22), Piezas.mat(Color("ffffff"), 1.8), Vector3(x, 3.05, z))
	for x in [-33.2, -28.8]:
		Piezas.luz(self, Color("fff4e2"), 1.5, 6.5, Vector3(x, 2.7, -5.4))
	for i in 2:      # la puerta de vidrio que se corre
		var h := Node3D.new()
		h.position = Vector3(-31 + (i - 0.5) * 1.5, 1.1, -2.5)
		add_child(h)
		Piezas.caja(h, Vector3(1.44, 2.18, 0.04), Piezas.mat(Color(0.7, 0.9, 1.0, 0.18), 0.0, 0.05)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for y in [-1.07, 1.07]:
			Piezas.caja(h, Vector3(1.48, 0.05, 0.07), gris, Vector3(0, y, 0))
		Piezas.caja(h, Vector3(0.05, 2.18, 0.07), gris, Vector3((0.5 - i) * 1.44, 0, 0))
		hojas.append(h)
	# estantes con lo que se vende
	var ids := PRODUCTOS.keys()
	for e in 2:
		var cx := -33.35 + e * 3.95
		Piezas.caja(self, Vector3(3.7, 2.0, 0.06), gris, Vector3(cx, 1.0, -8.36))
		Piezas.caja(self, Vector3(3.7, 0.16, 0.50), gris, Vector3(cx, 0.08, -8.12), Vector3.ZERO, true)
		for y in [0.62, 1.10, 1.58]:
			Piezas.caja(self, Vector3(3.7, 0.04, 0.46), Piezas.mat(Color("f3f5fa")), Vector3(cx, y, -8.12))
		for j in 4:
			var id: String = ids[e * 4 + j]
			var x := cx - 1.36 + j * 0.91
			for f in 4:
				for q in 3:
					producto(self, id, Vector3(x + (q - 1) * 0.24, [0.16, 0.64, 1.12, 1.60][f], -8.08 + az.randf_range(-0.02, 0.02)), az.randf_range(-12, 12))
			_precio(id, Vector3(x, 1.045, -7.875), 0)
			lugar[id] = Vector3(x, 1.2, -8.0)
	Piezas.caja(self, Vector3(1.9, 0.80, 0.70), Piezas.mat(Color("b07a45")), Vector3(-31.2, 0.40, -5.6), Vector3.ZERO, true)
	for j in 2:
		var id: String = ids[8 + j]
		for q in 4:
			producto(self, id, Vector3(-31.68 + j * 0.95 + (q % 2) * 0.32 - 0.16, 0.80, -5.74 + (q / 2) * 0.28), az.randf_range(-20, 20))
		_precio(id, Vector3(-31.68 + j * 0.95, 0.70, -5.24), 0)
		lugar[id] = Vector3(-31.68 + j * 0.95, 0.95, -5.5)
	# la caja
	Piezas.caja(self, Vector3(0.7, 0.92, 1.9), rojo, CAJA * Vector3(1, 0, 1) + Vector3(0, 0.46, 0), Vector3.ZERO, true)
	Piezas.caja(self, Vector3(0.78, 0.05, 2.0), Piezas.mat(Color("2c3146")), CAJA)
	Piezas.caja(self, Vector3(0.26, 0.24, 0.34), gris, CAJA + Vector3(0.1, 0.14, 0.62))
	Piezas.caja(self, Vector3(0.02, 0.20, 0.30), Piezas.mat(Color("7fd6ff"), 1.0), CAJA + Vector3(-0.03, 0.30, 0.62), Vector3(0, 0, 14))
	_cartel("CAJA", CAJA + Vector3(-0.36, -0.42, 0), -90, 0.0030)
	# ropa y muebles, en la pared de la derecha de la entrada
	Piezas.tubo(self, 0.02, 0.02, 1.5, gris, Vector3(-35.05, 1.35, -5.9), Vector3(90, 0, 0))
	for j in 6:
		Piezas.capsula(self, 0.10, 0.62, Piezas.mat(Color(MiCasa.COLORES[j])), Vector3(-35.05, 1.0, -6.5 + j * 0.24)).scale = Vector3(1.5, 1, 0.55)
	_cartel("ROPA", Vector3(-35.38, 1.72, -5.9), 90, 0.0034, Color("3a3f58"))
	# cajas de la bodega
	for q in [[Vector3(0, 0, 0), 0.7], [Vector3(0.1, 0.62, 0.05), 0.55], [Vector3(-0.05, 0, 0.72), 0.55]]:
		Piezas.caja(self, Vector3.ONE * q[1], Piezas.mat(Color("c29a63")), BODEGA + q[0] + Vector3(0, q[1] / 2.0 - 0.4, 0), Vector3(0, q[1] * 30.0, 0), true)

func _precio(id: String, donde: Vector3, giro: float) -> void:
	_cartel("%s  %d" % [PRODUCTOS[id][0], PRODUCTOS[id][1]], donde, giro, 0.00088 if PRODUCTOS[id][0].length() < 14 else 0.00066, Color("fff0c0"))

static func producto(p: Node, id: String, donde: Vector3, giro := 0.0, g := 1.0) -> Node3D:
	var n := Node3D.new()
	n.position = donde
	n.rotation_degrees.y = giro
	n.scale = Vector3.ONE * g
	p.add_child(n)
	var c := func(q: String, b := 0.0) -> Material: return Piezas.mat(Color(q), b)
	match id:
		"pan": Piezas.bola(n, 0.09, c.call("c98a4b"), Vector3(0, 0.055, 0), Vector3(1.25, 0.65, 0.8), 12)
		"sopa":
			Piezas.tubo(n, 0.055, 0.055, 0.15, c.call("d8443a"), Vector3(0, 0.075, 0), Vector3.ZERO, false, 14)
			Piezas.tubo(n, 0.057, 0.057, 0.05, c.call("f6ead6"), Vector3(0, 0.075, 0), Vector3.ZERO, false, 14)
		"galletas":
			Piezas.caja(n, Vector3(0.15, 0.20, 0.07), c.call("4b78c2"), Vector3(0, 0.10, 0))
			Piezas.bola(n, 0.045, c.call("d9a35c"), Vector3(0, 0.11, 0.035), Vector3(1, 1, 0.3), 10)
		"manzana":
			Piezas.bola(n, 0.065, c.call("d8342c"), Vector3(0, 0.062, 0), Vector3(1, 0.92, 1), 12)
			Piezas.tubo(n, 0.006, 0.006, 0.04, c.call("7a5230"), Vector3(0, 0.135, 0), Vector3.ZERO, false, 6)
		"cafe":
			Piezas.tubo(n, 0.055, 0.042, 0.13, c.call("f6ead6"), Vector3(0, 0.065, 0), Vector3.ZERO, false, 14)
			Piezas.tubo(n, 0.058, 0.058, 0.02, c.call("7a5230"), Vector3(0, 0.138, 0), Vector3.ZERO, false, 14)
		"jugo":
			Piezas.caja(n, Vector3(0.09, 0.16, 0.07), c.call("f3a033"), Vector3(0, 0.08, 0))
			Piezas.tubo(n, 0.006, 0.006, 0.07, c.call("ffffff"), Vector3(0.02, 0.19, 0), Vector3(0, 0, -14), false, 6)
		"pizza":
			Piezas.caja(n, Vector3(0.24, 0.035, 0.24), c.call("e9d9c0"), Vector3(0, 0.02, 0))
			Piezas.tubo(n, 0.095, 0.10, 0.015, c.call("e9b949"), Vector3(0, 0.045, 0), Vector3.ZERO, false, 16)
			for i in 4:
				Piezas.tubo(n, 0.02, 0.02, 0.01, c.call("c2402f"), Vector3(cos(i * 1.6) * 0.05, 0.056, sin(i * 1.6) * 0.05), Vector3.ZERO, false, 8)
		"helado":
			Piezas.tubo(n, 0.045, 0.006, 0.12, c.call("d9a35c"), Vector3(0, 0.06, 0), Vector3.ZERO, false, 12)
			Piezas.bola(n, 0.052, c.call("ff9ecb"), Vector3(0, 0.145, 0), Vector3.ONE, 12)
			Piezas.bola(n, 0.042, c.call("fff3dc"), Vector3(0, 0.205, 0), Vector3.ONE, 12)
		"peluche":
			Piezas.caja(n, Vector3(0.13, 0.10, 0.11), c.call("a7b2c8"), Vector3(0, 0.07, 0))
			Piezas.caja(n, Vector3(0.12, 0.09, 0.10), c.call("b9c4d8"), Vector3(0, 0.175, 0))
			for x in [-0.026, 0.026]:
				Piezas.bola(n, 0.013, c.call("23263a"), Vector3(x, 0.18, 0.051), Vector3.ONE, 8)
		"libro":
			Piezas.caja(n, Vector3(0.15, 0.03, 0.20), c.call("2c3363"), Vector3(0, 0.02, 0))
			Piezas.bola(n, 0.03, c.call("ffd166", 0.8), Vector3(0, 0.036, 0), Vector3(1, 0.1, 1), 10)
	return n

func _correo() -> void:
	var azul := Piezas.mat(Color("4b78c2"))
	var c := CORREO * Vector3(1, 0, 1)
	Piezas.caja(self, Vector3(2.2, 0.9, 0.6), azul, c + Vector3(0, 0.45, 0), Vector3.ZERO, true)
	Piezas.caja(self, Vector3(2.35, 0.06, 0.75), Piezas.mat(Color("f3f5fa")), c + Vector3(0, 0.92, 0))
	for x in [-1.1, 1.1]:
		Piezas.caja(self, Vector3(0.08, 2.3, 0.08), azul, c + Vector3(x, 1.15, 0.2))
	Piezas.caja(self, Vector3(2.6, 0.10, 2.0), azul, c + Vector3(0, 2.35, 0.55), Vector3(-6, 0, 0))
	Piezas.caja(self, Vector3(2.4, 0.36, 0.06), Piezas.mat(Color("f3f5fa")), c + Vector3(0, 2.10, -0.18))
	_cartel("CORREO LUNAR", c + Vector3(0, 2.10, -0.22), 180, 0.0028, Color("2c3363"))
	for q in [Vector3(-0.75, 0.95, 0.05), Vector3(-0.45, 0.95, 0.10), Vector3(0.8, 0.95, 0.0)]:
		paquete(self, c + q)

static func paquete(p: Node, donde: Vector3) -> Node3D:
	var n := Node3D.new()
	n.position = donde
	p.add_child(n)
	Piezas.caja(n, Vector3(0.26, 0.20, 0.22), Piezas.mat(Color("c29a63")), Vector3(0, 0.10, 0))
	Piezas.caja(n, Vector3(0.05, 0.205, 0.225), Piezas.mat(Color("d8443a")), Vector3(0, 0.10, 0))
	return n

func _tablero() -> void:
	var t := TABLERO
	for z in [-0.7, 0.7]:
		Piezas.tubo(self, 0.04, 0.04, 1.9, Piezas.mat(Color("80573a")), Vector3(t.x, 0.95, t.z + z), Vector3.ZERO, true)
	Piezas.caja(self, Vector3(0.06, 1.0, 1.5), Piezas.mat(Color("b07a45")), t)
	_cartel("TRABAJOS", t + Vector3(0.04, 0.36, 0), 90, 0.0030, Color("2a1a10"))
	for q in [[-0.45, "CAJA", "ff9ecb"], [0.0, "BODEGA", "ffd9a0"], [0.45, "REPARTO", "a9c8ff"]]:
		Piezas.caja(self, Vector3(0.01, 0.42, 0.36), Piezas.mat(Color(q[2])), t + Vector3(0.036, -0.10, -q[0]))
		_cartel(q[1], t + Vector3(0.044, -0.02, -q[0]), 90, 0.00085, Color("2a1a10"))
		_cartel("se paga\nen el día", t + Vector3(0.044, -0.16, -q[0]), 90, 0.0008, Color("4a3527"))

func _vecinos() -> void:
	for q in [["chispa", Vector3(-27.05, 0.04, -4.6), -90.0, []], ["bulon", Vector3(-34.4, 0.04, -4.9), 60.0, []], ["cobre", Vector3(-24.9, 0, 7.0), 180.0, []],
			["pixel", Vector3(-32.6, 0, 5.2), 0.0, [Vector3(-32.6, 0, 5.2), Vector3(-27.0, 0, 4.4), Vector3(-26.4, 0, 1.2), Vector3(-30.2, 0, -0.9)]],
			["nona", Vector3(-33.4, 0, 1.6), 0.0, [Vector3(-31, 0, -0.9), Vector3(-31, 0.04, -3.9), Vector3(-33.4, 0.04, -6.9), Vector3(-31, 0.04, -3.9), Vector3(-31, 0, -0.9), Vector3(-33.4, 0, 1.6)]]]:
		var v := Vecino.new(q[0], q[1], q[2], q[3])
		add_child(v)
		vecinos.append(v)

func de(q: String) -> Vecino:
	for v in vecinos:
		if v.quien == q:
			return v
	return null

func _process(d: float) -> void:
	estatua.rotation.y += d * 0.4
	var pasa := false
	for p in vecinos.map(func(v: Vecino) -> Vector3: return v.position) + [get_parent().visita.position, get_parent().eclipse.position]:
		pasa = pasa or p.distance_to(PUERTA) < 1.9
	anda = move_toward(anda, 1.0 if pasa else 0.0, d * 1.8)
	for i in 2:
		hojas[i].position.x = -31 + (i - 0.5) * (1.5 + smoothstep(0.0, 1.0, anda) * 2.7)
