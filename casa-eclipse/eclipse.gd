class_name Eclipse
extends Node3D
## Eclipse: se arma con formas simples y vive con una rutina de reglas. Acá no se usa la IA.

const ALTO_PISO := 0.12
## a qué hora empieza, qué hace, dónde, en qué postura y cómo se cuenta
const DIA := [
	[0.0, "dormir", "cama", "duermes"],
	[7.0, "regar", "macetas_a", "riegas las plantas del jardín"],
	[8.5, "comer", "cocina", "tomas desayuno"],
	[9.5, "arreglar", "taller", "arreglas un robot en tu taller"],
	[12.0, "regar", "macetas_b", "revisas los tomates del jardín"],
	[13.0, "comer", "cocina", "preparas el almuerzo"],
	[14.5, "leer", "sillon", "lees un libro en tu sillón"],
	[17.0, "pasear", "sendero", "paseas por el jardín"],
	[18.5, "arreglar", "taller", "terminas un invento en tu taller"],
	[20.0, "comer", "cocina", "cocinas algo rico para la cena"],
	[21.0, "mirar", "telescopio", "miras la Tierra por el telescopio"],
	[23.5, "dormir", "cama", "duermes"],
]
## [lugar, hacia dónde mira en grados (0 = +Z), vecinos]
const LUGARES := {
	"cama": [Vector3(-1.35, ALTO_PISO, -5.7), -90.0, ["centro"]],
	"sillon": [Vector3(1.55, ALTO_PISO, -2.75), 215.0, ["centro"]],
	"taller": [Vector3(0.35, ALTO_PISO, -6.35), 180.0, ["centro"]],
	"cocina": [Vector3(-1.95, ALTO_PISO, -2.9), -90.0, ["centro"]],
	"centro": [Vector3(0, ALTO_PISO, -4.0), 0.0, ["puerta"]],
	"puerta": [Vector3(0, ALTO_PISO, 0.2), 0.0, ["entrada"]],
	"entrada": [Vector3(0, 0, 2.2), 0.0, ["sendero"]],
	"sendero": [Vector3(0, 0, 5.5), 0.0, ["macetas_a", "macetas_b", "banca", "telescopio"]],
	"macetas_a": [Vector3(-3.7, 0, 5.4), -90.0, []],
	"macetas_b": [Vector3(3.7, 0, 5.4), 90.0, []],
	"banca": [Vector3(-3.6, 0, 9.4), 30.0, []],
	"telescopio": [Vector3(5.6, 0, 9.6), 150.0, []],
}
var hora := 12.0
var haciendo := "descansas"
var postura := "quieto"
var hablando := false
var visita: Node3D
var enseguida := ""                 ## lugar donde está o al que va
var camino: Array[Vector3] = []
var grafo := AStar3D.new()
var ids := {}
var t := 0.0
var paseo := 0.0
var cuerpo: Node3D
var cabeza: Node3D
var ojos: Array[Node3D] = []
var brazos: Array[Node3D] = []
var halo: ShaderMaterial
var cosas := {}
var parpadeo := 2.0
var voz := 0.0
var gotas: CPUParticles3D

func _ready() -> void:
	_armar()
	for n in LUGARES:
		ids[n] = ids.size()
		grafo.add_point(ids[n], LUGARES[n][0])
	for n in LUGARES:
		for v in LUGARES[n][2]:
			grafo.connect_points(ids[n], ids[v])

func _armar() -> void:
	var noche := Piezas.mat(Color("1c2140"))
	var negro := Piezas.mat(Color("07080f"), 0.0, 0.55)
	var crema := Piezas.mat(Color("fff1d6"), 2.2)
	var naranjo := Piezas.mat(Color("f08a3c"))
	cuerpo = Node3D.new()
	add_child(cuerpo)
	Piezas.capsula(cuerpo, 0.235, 0.72, noche, Vector3(0, 0.50, 0))
	Piezas.bola(cuerpo, 0.25, noche, Vector3(0, 0.36, 0), Vector3(1.04, 0.9, 1.0))
	for x in [-0.12, 0.12]:
		Piezas.bola(cuerpo, 0.10, Piezas.mat(Color("2c3363")), Vector3(x, 0.07, 0.05), Vector3(1.0, 0.7, 1.4))
	Piezas.aro(cuerpo, 0.13, 0.245, naranjo, Vector3(0, 0.83, 0), Vector3(6, 0, 0))
	Piezas.caja(cuerpo, Vector3(0.10, 0.26, 0.035), naranjo, Vector3(0.12, 0.69, 0.215), Vector3(-10, 14, 8))
	Piezas.bola(cuerpo, 0.045, Piezas.mat(Color("ffb35c"), 1.6), Vector3(-0.06, 0.60, 0.222), Vector3(1, 1, 0.4))
	for lado in [-1.0, 1.0]:
		var b := Node3D.new()
		b.position = Vector3(0.24 * lado, 0.72, 0)
		cuerpo.add_child(b)
		Piezas.capsula(b, 0.068, 0.36, noche, Vector3(0, -0.15, 0))
		Piezas.bola(b, 0.082, negro, Vector3(0, -0.34, 0))
		brazos.append(b)
	cabeza = Node3D.new()
	cabeza.position = Vector3(0, 1.13, 0)
	cuerpo.add_child(cabeza)
	Piezas.bola(cabeza, 0.31, negro, Vector3.ZERO, Vector3.ONE, 40)
	for x in [-0.105, 0.105]:
		ojos.append(Piezas.bola(cabeza, 0.05, crema, Vector3(x, 0.015, 0.282), Vector3(0.8, 1.35, 0.45)))
	halo = ShaderMaterial.new()
	halo.shader = load("res://halo.gdshader")
	var q := QuadMesh.new()
	q.size = Vector2(1.55, 1.55)
	Piezas.pon(cabeza, q, halo)
	Piezas.luz(cabeza, Color("ffb878"), 0.55, 3.2, Vector3(0, 0.1, 0.5)).light_specular = 0.0
	# lo que lleva en las manos según lo que hace
	var gris := Piezas.mat(Color("9aa6bd"), 0.0, 0.4, 0.6)
	var regadera := Node3D.new()
	regadera.position = Vector3(0, -0.40, 0.05)
	brazos[1].add_child(regadera)
	Piezas.tubo(regadera, 0.085, 0.10, 0.17, Piezas.mat(Color("4fb3a5")), Vector3.ZERO)
	Piezas.tubo(regadera, 0.018, 0.026, 0.24, Piezas.mat(Color("4fb3a5")), Vector3(0, 0.03, 0.17), Vector3(55, 0, 0))
	gotas = CPUParticles3D.new()
	gotas.amount = 26
	gotas.lifetime = 0.7
	gotas.position = Vector3(0, 0.10, 0.28)
	gotas.direction = Vector3(0, 0, 1)
	gotas.spread = 12.0
	gotas.initial_velocity_min = 0.5
	gotas.initial_velocity_max = 0.8
	gotas.gravity = Vector3(0, -2.4, 0)
	var g := SphereMesh.new()
	g.radius = 0.011
	g.height = 0.022
	g.radial_segments = 6
	g.rings = 3
	g.material = Piezas.mat(Color(0.6, 0.85, 1.0), 0.6)
	gotas.mesh = g
	regadera.add_child(gotas)
	cosas["regar"] = regadera
	var libro := Node3D.new()
	libro.position = Vector3(0, 0.62, 0.36)
	libro.rotation_degrees = Vector3(-35, 0, 0)
	cuerpo.add_child(libro)
	for l in [-1, 1]:
		Piezas.caja(libro, Vector3(0.17, 0.23, 0.018), Piezas.mat(Color("a8475a")), Vector3(0.085 * l, 0, 0), Vector3(0, -14 * l, 0))
		Piezas.caja(libro, Vector3(0.155, 0.21, 0.02), Piezas.mat(Color("f6ecd8")), Vector3(0.083 * l, 0, 0.010), Vector3(0, -14 * l, 0))
	cosas["leer"] = libro
	var llave := Node3D.new()
	llave.position = Vector3(0, -0.40, 0.06)
	llave.rotation_degrees = Vector3(70, 0, 0)
	brazos[1].add_child(llave)
	Piezas.caja(llave, Vector3(0.035, 0.26, 0.02), gris)
	Piezas.aro(llave, 0.025, 0.055, gris, Vector3(0, 0.14, 0), Vector3(90, 0, 0))
	cosas["arreglar"] = llave
	var taza := Node3D.new()
	taza.position = Vector3(0, -0.40, 0.05)
	brazos[1].add_child(taza)
	Piezas.tubo(taza, 0.055, 0.045, 0.10, Piezas.mat(Color("e9d9c0")))
	cosas["comer"] = taza

## la actividad que toca a esta hora: [nombre, lugar, cómo se cuenta]
static func toca(h: float) -> Array:
	var r: Array = DIA[0]
	for d in DIA:
		if h >= d[0]:
			r = d
	return [r[1], r[2], r[3]]

func ubicar(h: float) -> void:
	hora = h
	var a := toca(h)
	enseguida = a[1]
	position = LUGARES[a[1]][0]
	_llega()

func ir(lugar: String) -> void:
	if lugar == enseguida:
		return
	var desde := ids[enseguida] as int
	if not camino.is_empty() or enseguida == "":
		desde = grafo.get_closest_point(position)
	enseguida = lugar
	camino.clear()
	for p in grafo.get_point_path(desde, ids[lugar]):
		camino.append(p)
	postura = "caminar"

func despertar() -> void:
	if postura == "dormir":
		postura = "quieto"
		position = LUGARES["cama"][0]

func _llega() -> void:
	var a := toca(hora)
	postura = a[0] if enseguida == a[1] else "quieto"
	haciendo = a[2]
	if postura == "pasear":
		postura = "quieto"
	rotation_degrees.y = LUGARES[enseguida][1]
	if postura == "dormir":
		position = Vector3(-1.86, 0.66, -5.55)
		rotation_degrees.y = 90.0

func girar_a(donde: Vector3, d: float, rapidez := 6.0) -> void:
	var v := donde - global_position
	if Vector2(v.x, v.z).length() > 0.05:
		rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), minf(1.0, d * rapidez))

func _process(d: float) -> void:
	t += d
	var a := toca(hora)
	if not hablando:
		if a[0] == "pasear":
			paseo -= d
			if paseo <= 0.0 and camino.is_empty():
				paseo = randf_range(9.0, 18.0)
				ir(["macetas_a", "banca", "telescopio", "macetas_b", "sendero", "entrada"].pick_random())
		elif enseguida != a[1]:
			despertar()
			ir(a[1])
		elif camino.is_empty() and postura == "quieto":
			_llega()
	if hablando and visita:
		if postura != "dormir":
			girar_a(visita.global_position, d)
	elif not camino.is_empty():
		var meta := camino[0]
		var v := meta - position
		v.y = 0
		if v.length() < 0.07:
			camino.pop_front()
			if camino.is_empty():
				_llega()
		else:
			girar_a(position + v, d, 8.0)
			position += v.normalized() * minf(v.length(), 1.25 * d)
			position.y = lerpf(position.y, meta.y, minf(1.0, d * 6.0))
	_animar(d)

func _animar(d: float) -> void:
	var anda := not hablando and not camino.is_empty()
	var p := "hablar" if hablando and postura != "dormir" else ("caminar" if anda else postura)
	for k in cosas:
		cosas[k].visible = k == p or (k == "leer" and hablando and postura == "leer" and false)
	gotas.emitting = p == "regar"
	var b0 := Vector3(0, 0, -0.16)
	var b1 := Vector3(0, 0, 0.16)
	var alto := sin(t * 1.7) * 0.008
	var inclina := 0.0
	var acostado := 0.0
	var mira := Vector3(sin(t * 0.5) * 0.05, sin(t * 0.33) * 0.22, 0)
	match p:
		"caminar":      # en la Luna se avanza a saltitos
			var s := absf(sin(t * 4.2))
			alto = s * 0.16
			inclina = 0.10
			b0.x = sin(t * 4.2) * 0.7
			b1.x = -sin(t * 4.2) * 0.7
			mira = Vector3.ZERO
		"regar":
			b1.x = -1.05 + sin(t * 1.3) * 0.12
			mira = Vector3(0.28, sin(t * 0.6) * 0.15, 0)
			inclina = 0.08
		"arreglar":
			b0.x = -1.15
			b1.x = -1.25 + maxf(0.0, sin(t * 5.0)) * 0.45
			mira = Vector3(0.30, 0, sin(t * 0.8) * 0.06)
		"leer":
			alto -= 0.02
			b0 = Vector3(-1.1, 0.35, 0.0)
			b1 = Vector3(-1.1, -0.35, 0.0)
			mira = Vector3(0.32, sin(t * 0.7) * 0.10, 0)
		"comer":
			b1.x = -1.0 - maxf(0.0, sin(t * 0.8)) * 0.95
			b1.z = -0.15 * maxf(0.0, sin(t * 0.8))
		"mirar":
			b0.x = -1.3
			b1.x = -1.3
			mira = Vector3(-0.18, 0, 0)
			inclina = 0.06
		"dormir":
			acostado = -PI / 2.0
			alto = sin(t * 0.9) * 0.012
			mira = Vector3.ZERO
		"hablar":
			mira = Vector3(-0.10 + sin(t * 1.1) * 0.04, sin(t * 0.7) * 0.08, sin(t * 0.9) * 0.07)
			b0.x = -0.25 - voz * 0.5 * (0.5 + 0.5 * sin(t * 3.1))
			b1.x = -0.35 - voz * 0.9 * (0.5 + 0.5 * sin(t * 2.3))
	var k := minf(1.0, d * 9.0)
	cuerpo.position.y = lerpf(cuerpo.position.y, alto, k)
	cuerpo.rotation.x = lerpf(cuerpo.rotation.x, inclina + acostado, 1.0 if acostado != 0.0 else k)
	cabeza.rotation = cabeza.rotation.lerp(mira, k * 0.6)
	brazos[0].rotation = brazos[0].rotation.lerp(b0, k)
	brazos[1].rotation = brazos[1].rotation.lerp(b1, k)
	voz = maxf(0.0, voz - d * 1.5)
	parpadeo -= d
	if parpadeo < -0.13:
		parpadeo = randf_range(1.8, 5.0)
	var abre := 0.08 if p == "dormir" or parpadeo < 0.0 else 1.0
	for o in ojos:
		o.scale.y = lerpf(o.scale.y, 1.35 * abre * (1.0 - voz * 0.18), minf(1.0, d * 26.0))
	halo.set_shader_parameter("fuerza", (0.45 if p == "dormir" else 1.0) + sin(t * 1.4) * 0.06 + voz * 0.45)
