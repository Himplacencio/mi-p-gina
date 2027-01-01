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
	[16.0, "comprar", "super", "haces las compras en el Súper Cráter"],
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
	"sendero": [Vector3(0, 0, 5.5), 0.0, ["macetas_a", "macetas_b", "banca", "telescopio", "cruce", "cruce_b"]],
	"cruce": [Vector3(4.6, 0, 1.3), 90.0, ["entrada"]],
	"tunel_a": [Vector3(13.4, 0, 0), 90.0, ["cruce"]],
	"tunel_b": [Vector3(21.2, 0, 0), 90.0, ["tunel_a"]],
	"cruce_b": [Vector3(-4.6, 0, 1.3), -90.0, ["entrada"]],
	"tunel_c": [Vector3(-13.4, 0, 0), -90.0, ["cruce_b"]],
	"tunel_d": [Vector3(-18.2, 0, 0.1), -90.0, ["tunel_c"]],
	"plaza": [Vector3(-25.2, 0, 0.2), -90.0, ["tunel_d"]],
	"super_puerta": [Vector3(-31, 0, -1.2), 180.0, ["plaza"]],
	"super": [Vector3(-31.2, 0.04, -4.3), 180.0, ["super_puerta"]],
	"macetas_a": [Vector3(-3.7, 0, 5.4), -90.0, []],
	"macetas_b": [Vector3(3.7, 0, 5.4), 90.0, []],
	"banca": [Vector3(-3.6, 0, 9.4), 30.0, []],
	"telescopio": [Vector3(5.6, 0, 9.6), 150.0, []],
}
## Cómo se le nota el ánimo: [párpado de arriba, párpado de abajo, inclinación, sonrisa (-1 a 1), tamaño de los ojos, mejillas]
const CARAS := {
	"tranquilo": [0.0, 0.0, 0.0, 0.45, 1.0, 0.0],
	"feliz": [0.0, 0.62, 0.0, 1.0, 1.0, 0.6],
	"cariño": [0.0, 0.70, 0.0, 0.8, 1.0, 1.0],
	"triste": [0.30, 0.0, 0.55, -0.7, 1.0, 0.0],
	"sorpresa": [0.0, 0.0, 0.0, 0.0, 1.28, 0.0],
	"sueño": [0.52, 0.0, 0.0, 0.1, 1.0, 0.0],
	"pensando": [0.20, 0.10, -0.12, 0.0, 1.0, 0.0],
	"orgulloso": [0.08, 0.42, 0.0, 0.95, 1.0, 0.5],
	"curioso": [0.0, 0.0, -0.05, 0.4, 1.14, 0.0],
	"preocupado": [0.12, 0.0, 0.42, -0.3, 1.05, 0.0],
	"dolido": [0.26, 0.06, 0.48, -0.55, 0.94, 0.0],
	"molesto": [0.26, 0.05, -0.50, -0.5, 0.96, 0.0],
	"asustado": [0.0, 0.0, 0.38, -0.4, 1.24, 0.0],
	"avergonzado": [0.30, 0.18, 0.22, 0.15, 0.9, 1.0],
	"nostálgico": [0.32, 0.08, 0.26, 0.2, 1.0, 0.1],
}
## Lo que siente: [cara, cuánto le cambia el ánimo, cuántos segundos le dura, color de su corona, cuánto cambia su voz, gesto, cuánto baja la cabeza]
const EMOCIONES := {
	"alegre": ["feliz", 0.12, 90.0, Color(1.0, 0.82, 0.42), 1.035, "", -0.04], "divertido": ["feliz", 0.10, 60.0, Color(1.0, 0.86, 0.40), 1.045, "ríe", -0.04],
	"cariñoso": ["cariño", 0.18, 120.0, Color(1.0, 0.62, 0.62), 0.99, "", 0.0], "orgulloso": ["orgulloso", 0.16, 150.0, Color(1.0, 0.88, 0.55), 1.02, "asiente", -0.08],
	"curioso": ["curioso", 0.03, 30.0, Color(0.78, 0.95, 0.72), 1.015, "", 0.0], "sorprendido": ["sorpresa", 0.04, 12.0, Color(1.0, 0.95, 0.78), 1.05, "", -0.06],
	"preocupado": ["preocupado", -0.08, 150.0, Color(0.80, 0.78, 0.98), 0.975, "", 0.06], "triste": ["triste", -0.18, 150.0, Color(0.52, 0.66, 1.0), 0.95, "", 0.18],
	"dolido": ["dolido", -0.22, 240.0, Color(0.58, 0.62, 0.98), 0.955, "", 0.20], "molesto": ["molesto", -0.16, 120.0, Color(1.0, 0.45, 0.30), 0.985, "niega", 0.03],
	"asustado": ["asustado", -0.06, 40.0, Color(0.74, 0.60, 1.0), 1.05, "", 0.05], "avergonzado": ["avergonzado", -0.02, 45.0, Color(1.0, 0.66, 0.58), 1.0, "", 0.16],
	"nostálgico": ["nostálgico", -0.03, 120.0, Color(0.92, 0.74, 0.86), 0.97, "", 0.05],
}
var emocion := ""                   ## lo que siente ahora («» si está tranquilo)
var emocion_t := 0.0                ## cuánto le queda
var emocion_por := ""               ## lo que se lo causó
var tinte := Color(1.0, 0.78, 0.45)
var lugares := LUGARES.duplicate(true)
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
var vista: Array[ShaderMaterial] = []
var labios: Array[Node3D] = []
var boca: Node3D
var mejillas: Array[Node3D] = []
var brazos: Array[Node3D] = []
var halo: ShaderMaterial
var cosas := {}
var parpadeo := 2.0
var voz := 0.0
var gotas: CPUParticles3D
var cara := "tranquilo"
var cara_dura := 0.0
var rasgos := [0.0, 0.0, 0.0, 0.45, 1.0, 0.0]
var gesto := ""                     ## saluda, abraza, baila, asiente, niega, piensa, ríe, salta, choca, entrega
var gesto_t := 0.0
var gesto_dura := 0.0
var animo := 0.2                    ## de -1 (bajoneado) a 1 (feliz)
var base := 0.2                     ## cómo amaneció hoy
var sigue := false                  ## va con la visita
var encargo := {}                   ## algo que le pidieron: {lugar, postura, dura, fin}
var atento := 0.0
var paso := 1.25
var busca := 0.0
var puertas: Array[RID] = []

func _ready() -> void:
	_armar()
	for n in lugares:
		ids[n] = ids.size()
		grafo.add_point(ids[n], lugares[n][0])
	for n in lugares:
		for v in lugares[n][2]:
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
		var v := ShaderMaterial.new()
		v.shader = load("res://ojo.gdshader")
		vista.append(v)
		ojos.append(Piezas.bola(cabeza, 0.05, v, Vector3(x, 0.015, 0.282), Vector3(0.8, 1.35, 0.45)))
		var m := Piezas.bola(cabeza, 0.045, Piezas.mat(Color("ff8a5c"), 0.7), Vector3(x * 1.75, -0.075, 0.248), Vector3(1.0, 0.6, 0.3), 12)
		m.visible = false
		mejillas.append(m)
	for i in 9:
		labios.append(Piezas.bola(cabeza, 0.0105, crema, Vector3.ZERO, Vector3.ONE, 8))
	boca = Piezas.bola(cabeza, 0.034, crema, Vector3(0, -0.105, 0.286), Vector3(1.1, 0.5, 0.35), 14)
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
	gotas = Piezas.gotas(regadera, 26, 0.7, Vector3(0, 0.10, 0.28))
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
	var regalo := Node3D.new()
	regalo.position = Vector3(0, 0.60, 0.40)
	cuerpo.add_child(regalo)
	Piezas.caja(regalo, Vector3(0.26, 0.22, 0.24), Piezas.mat(Color("b79bff")))
	Piezas.caja(regalo, Vector3(0.05, 0.225, 0.245), naranjo)
	Piezas.caja(regalo, Vector3(0.265, 0.225, 0.05), naranjo)
	for x in [-1, 1]:
		Piezas.aro(regalo, 0.025, 0.05, naranjo, Vector3(0.05 * x, 0.14, 0), Vector3(90, 0, 25 * x))
	cosas["entrega"] = regalo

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
	position = lugares[a[1]][0]
	_llega()

## Los lugares de la casa de la visita, para saber llegar
func conoce(mia: MiCasa) -> void:
	var giro := mia.casa.rotation_degrees.y
	lugares["mi_frente"] = [mia.casa.to_global(Vector3(0, 0, MiCasa.R + 1.35)), giro + 180.0, ["tunel_b"]]
	lugares["mi_puerta"] = [mia.lugar(Vector3(0, 0, MiCasa.R + 0.1)), giro + 180.0, ["mi_frente"]]
	lugares["mi_centro"] = [mia.lugar(Vector3(0, 0, 0.9)), giro, ["mi_puerta"]]

func _cerca_de(p: Vector3) -> int:
	return grafo.get_closest_point(p)

func ir(lugar: String) -> void:
	if lugar == enseguida:
		return
	var desde := ids[enseguida] as int if ids.has(enseguida) else -1
	if not camino.is_empty() or desde < 0:
		desde = _cerca_de(position)
	enseguida = lugar
	camino.clear()
	for p in grafo.get_point_path(desde, ids[lugar]):
		camino.append(p)
	postura = "caminar"

func despertar() -> void:
	if postura == "dormir":
		postura = "quieto"
		position = lugares["cama"][0]

func encarga(lugar: String, pose: String, dura := 0.0, fin := Callable()) -> void:
	despertar()
	sigue = false
	encargo = {"lugar": lugar, "postura": pose, "dura": dura, "fin": fin}
	if enseguida == lugar and camino.is_empty():
		_llega()
	else:
		ir(lugar)

func libre() -> void:
	encargo = {}
	if postura != "dormir":
		postura = "quieto"

func acompaña(si: bool) -> void:
	despertar()
	encargo = {}
	sigue = si
	camino.clear()
	enseguida = ""
	postura = "quieto"

func pone_cara(c: String, dura := 5.0) -> void:
	cara = c
	cara_dura = dura

func hace(g: String, dura := 1.8) -> void:
	gesto = g
	gesto_t = 0.0
	gesto_dura = dura

func alegra(cuanto: float) -> void:
	animo = clampf(animo + cuanto, -1.0, 1.0)

## el ánimo en palabras, para contárselo a la IA
func siente(e: String, por := "") -> void:
	if e not in EMOCIONES:      # tranquilo: lo que le dolía se le va pasando, no se borra de golpe
		if emocion in ["dolido", "triste", "molesto", "preocupado"]:
			emocion_t -= 60.0
		if emocion_t <= 0.0 or emocion not in ["dolido", "triste", "molesto", "preocupado"]:
			emocion = ""
		cara_dura = 0.0
		return
	var x: Array = EMOCIONES[e]
	if e != emocion:
		hace(x[5], 1.6) if x[5] != "" and gesto in ["", "piensa"] else null
	emocion = e
	emocion_t = x[2]
	emocion_por = por
	alegra(x[1])
	pone_cara(x[0], minf(x[2], 14.0))

## La voz también cambia un poco: más rápida y aguda si está contento, más lenta si está triste
func tono() -> float:
	return EMOCIONES[emocion][4] if emocion != "" else 1.0

func como_esta() -> String:
	if emocion != "" and postura != "dormir":
		return emocion
	if postura == "dormir" or hora < 6.5 or hora > 23.4:
		return "con sueño"
	return "muy feliz" if animo > 0.65 else ("contento" if animo > 0.3 else ("tranquilo" if animo > -0.1 else ("un poco bajoneado" if animo > -0.5 else "triste")))

func _llega() -> void:
	if not encargo.is_empty():
		postura = encargo.postura
		rotation_degrees.y = lugares[encargo.lugar][1]
		encargo["llego"] = true
		return
	var a := toca(hora)
	postura = a[0] if enseguida == a[1] else "quieto"
	haciendo = a[2]
	if postura == "pasear":
		postura = "quieto"
	rotation_degrees.y = lugares[enseguida][1]
	if postura == "dormir":
		position = Vector3(-1.86, 0.66, -5.55)
		rotation_degrees.y = 90.0

func girar_a(donde: Vector3, d: float, rapidez := 6.0) -> void:
	var v := donde - global_position
	if Vector2(v.x, v.z).length() > 0.05:
		rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), minf(1.0, d * rapidez))

func _anda(d: float) -> void:
	var meta := camino[0]
	var v := meta - position
	v.y = 0
	if v.length() < 0.09:
		camino.pop_front()
		if camino.is_empty() and not sigue:
			_llega()
	else:
		girar_a(position + v, d, 8.0)
		position += v.normalized() * minf(v.length(), paso * d)
		position.y = lerpf(position.y, meta.y, minf(1.0, d * 6.0))

func _libre_hasta(p: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(position + Vector3(0, 0.55, 0), p + Vector3(0, 0.55, 0))
	q.exclude = [visita.get_rid()] + puertas      # las puertas se le abren
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()

## Va al lado de la visita: derecho si no hay nada entremedio y, si no, por los lugares que conoce
func _acompaña(d: float) -> void:
	var v := visita.global_position
	var lejos := Vector2(v.x - position.x, v.z - position.z).length()
	paso = 1.3 if lejos < 2.6 else (2.3 if lejos < 5.0 else 3.2)
	if lejos < 1.45:
		camino.clear()
		postura = "quieto"
		girar_a(v, d, 4.0)
		return
	busca -= d
	if busca <= 0.0:
		busca = 0.35
		camino.clear()
		if lejos < 7.0 and _libre_hasta(v):
			camino.append(v - (v - position).normalized() * 1.2)
			camino[0].y = 0.12 if v.y > 0.09 else 0.0
		else:
			var mio := _cerca_de(position)
			for p in grafo.get_point_path(mio, _cerca_de(v)):
				camino.append(p)
			while camino.size() > 1 and (_libre_hasta(camino[1]) or position.distance_to(camino[1]) < camino[0].distance_to(camino[1])):
				camino.pop_front()
	if not camino.is_empty():
		postura = "caminar"
		_anda(d)
	else:
		postura = "quieto"

func _process(d: float) -> void:
	t += d
	animo = move_toward(animo, base, d * 0.0008)
	if emocion != "" and not hablando:      # conversando no se le va pasando solo
		emocion_t -= d
		if emocion_t <= 0.0:
			emocion = ""
	paso = 1.25
	var a := toca(hora)
	if hablando:
		if visita and postura != "dormir":
			girar_a(visita.global_position, d)
	elif sigue and visita:
		_acompaña(d)
	elif not encargo.is_empty():
		if not camino.is_empty():
			paso = 1.7
			_anda(d)
		elif encargo.get("llego", false) and encargo.dura > 0.0:
			encargo.dura -= d
			if encargo.dura <= 0.0:
				var f: Callable = encargo.fin
				encargo = {}
				postura = "quieto"
				if f.is_valid():
					f.call()
	else:
		if a[0] == "pasear":
			paseo -= d
			if paseo <= 0.0 and camino.is_empty():
				paseo = randf_range(9.0, 18.0)
				ir(["macetas_a", "banca", "telescopio", "macetas_b", "sendero", "entrada", "plaza"].pick_random())
		elif enseguida != a[1]:
			despertar()
			ir(a[1])
		elif camino.is_empty() and postura == "quieto":
			_llega()
		if not camino.is_empty():
			_anda(d)
	_animar(d)

func _animar(d: float) -> void:
	var anda := not hablando and not camino.is_empty()
	var p := "hablar" if hablando and postura not in ["dormir", "sentado"] else ("caminar" if anda else postura)
	if gesto != "":
		gesto_t += d
		if gesto_t > gesto_dura:
			gesto = ""
	for k in cosas:
		cosas[k].visible = (k == p and gesto == "") or k == gesto
	gotas.emitting = p == "regar" and gesto == ""
	var b0 := Vector3(0, 0, -0.16)
	var b1 := Vector3(0, 0, 0.16)
	var alto := sin(t * 1.7) * 0.008
	var inclina := 0.0
	var ladea := 0.0
	var acostado := 0.0
	var gira := 0.0
	var mira := Vector3(sin(t * 0.5) * 0.05, sin(t * 0.33) * 0.22, 0)
	match p:
		"caminar":      # en la Luna se avanza a saltitos
			var r := 4.2 * (0.7 + paso * 0.24)
			alto = absf(sin(t * r)) * 0.16
			inclina = 0.06 + paso * 0.035
			b0.x = sin(t * r) * 0.7
			b1.x = -sin(t * r) * 0.7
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
		"sentado":
			b0 = Vector3(-0.55, 0, -0.10)
			b1 = Vector3(-0.55, 0, 0.10)
			inclina = -0.10
		"dormir":
			acostado = -PI / 2.0
			alto = sin(t * 0.9) * 0.012
			mira = Vector3.ZERO
		"hablar":
			mira = Vector3(-0.10 + sin(t * 1.1) * 0.04, sin(t * 0.7) * 0.08, sin(t * 0.9) * 0.07)
			b0.x = -0.25 - voz * 0.5 * (0.5 + 0.5 * sin(t * 3.1))
			b1.x = -0.35 - voz * 0.9 * (0.5 + 0.5 * sin(t * 2.3))
	# levanta la vista cuando llega alguien, aunque esté ocupado: mira un rato y vuelve a lo suyo
	var cuanto := 0.0
	if visita and p not in ["dormir", "hablar"]:
		var v := (visita.global_position + Vector3(0, 1.35, 0)) - cabeza.global_position
		if v.length() < 4.2:
			cuanto = 1.0 if p in ["quieto", "sentado"] else (0.85 if fmod(t, 9.0) < 3.6 else 0.0)
			var l := global_basis.inverse() * v
			var hacia := atan2(l.x, l.z)
			if absf(hacia) > 1.5:
				cuanto = 0.0
			mira = mira.lerp(Vector3(clampf(-atan2(l.y, Vector2(l.x, l.z).length()), -0.5, 0.5) - inclina, clampf(hacia, -1.15, 1.15), 0.05), atento)
	atento = move_toward(atento, cuanto, d * 2.2)
	var g := minf(1.0, minf(gesto_t * 5.0, (gesto_dura - gesto_t) * 5.0)) if gesto != "" else 0.0
	match gesto:
		"saluda":
			b1 = b1.lerp(Vector3(0, 0, 2.55 + sin(t * 9.0) * 0.28), g)
			ladea = 0.05 * g
		"choca":
			b1 = b1.lerp(Vector3(-2.2, 0, 0.1), g)
		"abraza":
			b0 = b0.lerp(Vector3(-1.35, 0.45, -0.35 + sin(t * 3.0) * 0.05), g)
			b1 = b1.lerp(Vector3(-1.35, -0.45, 0.35 - sin(t * 3.0) * 0.05), g)
			inclina += 0.14 * g
		"entrega":
			b0 = b0.lerp(Vector3(-1.25, 0.35, 0), g)
			b1 = b1.lerp(Vector3(-1.25, -0.35, 0), g)
		"piensa":
			b1 = b1.lerp(Vector3(-2.15, -0.55, 0), g)
			mira = mira.lerp(Vector3(-0.22, 0.30 + sin(t * 0.9) * 0.08, 0.14), g)
		"ríe":
			alto += absf(sin(t * 11.0)) * 0.035 * g
			mira.x = lerpf(mira.x, -0.28, g)
			b0 = b0.lerp(Vector3(-0.8, 0.5, -0.1), g)
			b1 = b1.lerp(Vector3(-0.8, -0.5, 0.1), g)
		"salta":
			alto += absf(sin(gesto_t * 4.6)) * 0.42 * g
			b0 = b0.lerp(Vector3(0, 0, -2.6), g)
			b1 = b1.lerp(Vector3(0, 0, 2.6), g)
		"asiente":
			mira.x += sin(gesto_t * 9.0) * 0.20 * g
		"niega":
			mira.y += sin(gesto_t * 8.0) * 0.32 * g
		"baila":
			var c := gesto_t * TAU * 1.05
			alto += absf(sin(c)) * 0.11 * g
			ladea = sin(c) * 0.20 * g
			gira = sin(c * 0.25) * 1.4 * g
			b0 = b0.lerp(Vector3(sin(c) * 0.9, 0, -1.3 - cos(c) * 0.8), g)
			b1 = b1.lerp(Vector3(-sin(c) * 0.9, 0, 1.3 - cos(c) * 0.8), g)
			mira = Vector3(0, 0, -sin(c) * 0.22 * g)
	if emocion != "" and p != "dormir":      # se le nota también en la cabeza y en los hombros
		mira.x += EMOCIONES[emocion][6]
		inclina += maxf(0.0, EMOCIONES[emocion][6]) * 0.3
	var k := minf(1.0, d * 9.0)
	cuerpo.position.y = lerpf(cuerpo.position.y, alto, minf(1.0, d * 14.0))
	cuerpo.rotation.x = lerpf(cuerpo.rotation.x, inclina + acostado, 1.0 if acostado != 0.0 else k)
	cuerpo.rotation.z = lerpf(cuerpo.rotation.z, ladea, k)
	cuerpo.rotation.y = lerpf(cuerpo.rotation.y, gira, k)
	cabeza.rotation = cabeza.rotation.lerp(mira, k * 0.6)
	brazos[0].rotation = brazos[0].rotation.lerp(b0, k)
	brazos[1].rotation = brazos[1].rotation.lerp(b1, k)
	_gesticula(d, p)

func _gesticula(d: float, p: String) -> void:
	cara_dura -= d
	var c := cara
	if cara_dura <= 0.0 and emocion != "" and p != "dormir":
		c = EMOCIONES[emocion][0] if EMOCIONES[emocion][0] != "sorpresa" else "curioso"
	elif cara_dura <= 0.0:
		c = "sueño" if como_esta() == "con sueño" else ("feliz" if animo > 0.75 else ("triste" if animo < -0.45 else "tranquilo"))
	if gesto in ["ríe", "salta", "baila", "saluda", "choca"]:
		c = "feliz"
	elif gesto in ["abraza", "entrega"]:
		c = "cariño"
	elif gesto == "piensa":
		c = "pensando"
	for i in 6:
		rasgos[i] = lerpf(rasgos[i], CARAS[c][i], minf(1.0, d * 8.0))
	voz = maxf(0.0, voz - d * 3.0)
	parpadeo -= d
	if parpadeo < -0.13:
		parpadeo = randf_range(1.8, 5.0)
	var cierra := p == "dormir" or parpadeo < 0.0
	for i in 2:
		var x := -0.105 if i == 0 else 0.105
		ojos[i].scale.y = lerpf(ojos[i].scale.y, 1.35 * (0.08 if cierra else rasgos[4]), minf(1.0, d * 26.0))
		ojos[i].scale.x = 0.8 * lerpf(1.0, rasgos[4], 0.7)
		vista[i].set_shader_parameter("arriba", rasgos[0])
		vista[i].set_shader_parameter("abajo", rasgos[1])
		vista[i].set_shader_parameter("ladeo", rasgos[2] * (1.0 if x > 0.0 else -1.0) * -1.0)
		mejillas[i].visible = rasgos[5] > 0.05
		mejillas[i].scale = Vector3(1.0, 0.6, 0.3) * rasgos[5]
	var habla := voz > 0.06
	boca.visible = habla or c == "sorpresa"
	boca.scale = Vector3(0.95 - voz * 0.2, 0.28 + voz * 0.95 if habla else 0.8, 0.35)
	for i in 9:
		var u := (i - 4) / 4.0
		var y: float = -0.112 + (u * u - 0.45) * 0.034 * rasgos[3]
		var x := u * 0.058
		labios[i].position = Vector3(x, y, sqrt(0.0961 - x * x - y * y) + 0.002)
		labios[i].visible = not boca.visible and p != "dormir"
	halo.set_shader_parameter("fuerza", (0.45 if p == "dormir" else 0.92 + animo * 0.16) + sin(t * 1.4) * 0.06 + voz * 0.35 + rasgos[5] * 0.2)
	tinte = tinte.lerp(EMOCIONES[emocion][3] if emocion != "" and p != "dormir" else Color(1.0, 0.78, 0.45).lerp(Color(0.62, 0.74, 1.0), clampf(-animo, 0.0, 1.0) * 0.7), minf(1.0, d * 1.6))
	halo.set_shader_parameter("dentro", tinte)
