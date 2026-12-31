class_name Vecino
extends Node3D
## Un robot de la plaza: trabaja o pasea por una ruta fija, y se le puede conversar.

const GENTE := {
	"chispa": {"nombre": "Chispa", "color": "ff9ecb", "cabeza": 0, "tono": 1.18, "gusta": "helado", "oficio": "cajera del Súper Cráter",
		"es": "Eres Chispa, la robot cajera del supermercado Súper Cráter. Eres rápida, coqueta con los precios y te sabes la vida de todos. Te encanta el helado, aunque te congela los circuitos.",
		"hola": ["¡Bienvenido al Súper Cráter! Lo que saques lo pagas acá conmigo.", "¡Hola, hola! Hoy las galletas están recién horneadas.", "¿Encontraste todo?"], "dice": ["La fila más corta de toda la Luna, la mía.", "Cuento el vuelto con los ojos cerrados. Bueno, no tengo párpados.", "Si buscas trabajo, a veces necesito que alguien me cubra en la caja."]},
	"bulon": {"nombre": "Bulón", "color": "f08a3c", "cabeza": 1, "tono": 0.72, "gusta": "pan", "oficio": "bodeguero del Súper Cráter",
		"es": "Eres Bulón, el robot bodeguero del supermercado Súper Cráter. Eres grandote, lento, muy buena persona y hablas poco. Te preocupa que los estantes estén derechos.",
		"hola": ["Hola. Cuidado con las cajas.", "Ah, hola. Estaba ordenando.", "Buenas."], "dice": ["Las latas van adelante. Siempre adelante.", "Me duele un tornillo. Mañana llueve. Ah, no: acá no llueve.", "Si me ayudas con los estantes, te pago."]},
	"cobre": {"nombre": "Cobre", "color": "4b78c2", "cabeza": 2, "tono": 0.95, "gusta": "cafe", "oficio": "encargado del Correo Lunar",
		"es": "Eres Cobre, el robot del Correo Lunar. Eres puntual, orgulloso de no haber perdido nunca un paquete, y tomas demasiado café. Una vez entregaste una carta en medio de una lluvia de estrellas.",
		"hola": ["Correo Lunar, buenos días, tardes o noches.", "Tengo paquetes esperando. ¿Te animas?", "Hola. Llegas a tiempo, y eso me gusta."], "dice": ["Nunca se me ha perdido un paquete. Se me atrasó uno, en 2024. Todavía lo pienso.", "El túnel largo es el atajo. Es el único que hay.", "Un café y salgo."]},
	"pixel": {"nombre": "Pixel", "color": "5fa85a", "cabeza": 0, "tono": 1.32, "gusta": "pizza", "oficio": "vecino que vive pegado a su consola",
		"es": "Eres Pixel, un robot joven de la plaza que ama los videojuegos y usa MoonOS. Hablas con entusiasmo, eres medio despistado y siempre estás a punto de pasar un nivel.",
		"hola": ["¡Ey! Espera, estoy por pasar el nivel… ya, perdí. ¿Qué tal?", "¡Hola! ¿A qué juegas tú?", "¡Eh! Justo necesitaba un descanso."], "dice": ["Llevo tres días en el mismo jefe.", "Con esta gravedad los controles vuelan.", "¿Tienes pizza? Pregunto nomás."]},
	"nona": {"nombre": "Nona", "color": "7a5cb0", "cabeza": 1, "tono": 1.05, "gusta": "galletas", "oficio": "la vecina más antigua de la Luna",
		"es": "Eres Nona, una robot abuelita, la vecina más antigua de la Luna. Eres cariñosa, cuentas historias de cuando llegaron los primeros robots y le das consejos a todo el mundo. Tejes bufandas: la de Eclipse la hiciste tú.",
		"hola": ["¡Hola, tesoro! ¿Comiste algo hoy?", "Ay, qué bueno verte. Ven, cuéntame.", "Hola, corazón. Yo acá, comprando lana."], "dice": ["La bufanda de Eclipse la tejí yo. Me demoré un día lunar entero.", "En mis tiempos, el túnel se cruzaba saltando.", "Come algo, que se te ve flaquito el casco."]},
}
const GRACIAS := ["¡Gracias! Qué detalle.", "¿Para mí? Gracias, de verdad.", "¡Uy, gracias!"]
var quien := ""
var datos := {}
var ruta: Array = []
var va := 0
var espera := 0.0
var hablando := false
var visita: Node3D
var cabeza: Node3D
var cuerpo: Node3D
var ojos: Array[Node3D] = []
var brazos: Array[Node3D] = []
var boca: Node3D
var letrero: Label3D
var t := 0.0
var voz := 0.0
var cara_dura := 0.0
var gesto := ""
var gesto_fin := 0.0
var postura := "quieto"
var mira_a := 0.0

func _init(q: String, donde: Vector3, giro: float, camina: Array = []) -> void:
	quien = q
	datos = GENTE[q]
	position = donde
	rotation_degrees.y = giro
	mira_a = deg_to_rad(giro)
	ruta = camina
	t = randf() * 9.0

func _ready() -> void:
	arma(self, Color(datos.color), int(datos.cabeza), 1.18 if quien == "bulon" else (0.88 if quien == "nona" else 1.0))
	letrero = Label3D.new()
	letrero.text = datos.nombre
	letrero.font_size = 48
	letrero.pixel_size = 0.0022
	letrero.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	letrero.position = Vector3(0, 1.72, 0)
	letrero.visible = false
	add_child(letrero)
	if quien == "nona":
		Piezas.tubo(cuerpo, 0.21, 0.24, 0.10, Piezas.mat(Color("ffd166")), Vector3(0, 0.94, 0))
	elif quien == "pixel":
		Piezas.caja(cuerpo, Vector3(0.24, 0.12, 0.04), Piezas.mat(Color("23263a")), Vector3(0, 0.76, 0.36))
		Piezas.caja(cuerpo, Vector3(0.12, 0.09, 0.045), Piezas.mat(Color("7fd6ff"), 1.4), Vector3(0, 0.765, 0.36))
	elif quien == "cobre":
		Piezas.tubo(cabeza, 0.20, 0.20, 0.07, Piezas.mat(Color("2c3363")), Vector3(0, 0.24, 0))
		Piezas.caja(cabeza, Vector3(0.30, 0.02, 0.14), Piezas.mat(Color("2c3363")), Vector3(0, 0.21, 0.22))

func arma(_p: Node, color: Color, tipo: int, g: float) -> void:
	var c := Piezas.mat(color, 0.0, 0.5, 0.15)
	var gris := Piezas.mat(Color("a7b2c8"), 0.0, 0.4, 0.5)
	var negro := Piezas.mat(Color("101224"), 0.0, 0.25)
	cuerpo = Node3D.new()
	cuerpo.scale = Vector3.ONE * g
	add_child(cuerpo)
	Piezas.bola(cuerpo, 0.17, Piezas.mat(Color("23263a")), Vector3(0, 0.17, 0))
	Piezas.tubo(cuerpo, 0.10, 0.19, 0.14, gris, Vector3(0, 0.36, 0))
	Piezas.tubo(cuerpo, 0.24, 0.19, 0.48, c, Vector3(0, 0.66, 0), Vector3.ZERO, false, 28)
	Piezas.caja(cuerpo, Vector3(0.20, 0.13, 0.02), gris, Vector3(0, 0.72, 0.215))
	Piezas.bola(cuerpo, 0.024, Piezas.mat(Color("ffb35c"), 2.0), Vector3(-0.05, 0.72, 0.228), Vector3.ONE, 10)
	Piezas.bola(cuerpo, 0.024, Piezas.mat(Color("7fd6ff"), 2.0), Vector3(0.05, 0.72, 0.228), Vector3.ONE, 10)
	Piezas.tubo(cuerpo, 0.07, 0.09, 0.09, gris, Vector3(0, 0.94, 0))
	for x in [-0.27, 0.27]:
		var b := Node3D.new()
		b.position = Vector3(x, 0.84, 0)
		cuerpo.add_child(b)
		Piezas.bola(b, 0.065, gris)
		Piezas.capsula(b, 0.042, 0.34, c, Vector3(0, -0.17, 0))
		Piezas.bola(b, 0.06, gris, Vector3(0, -0.36, 0))
		brazos.append(b)
	cabeza = Node3D.new()
	cabeza.position = Vector3(0, 1.16, 0)
	cuerpo.add_child(cabeza)
	if tipo == 0:
		Piezas.caja(cabeza, Vector3(0.44, 0.34, 0.36), c)
	elif tipo == 1:
		Piezas.bola(cabeza, 0.23, c, Vector3(0, 0.02, 0), Vector3(1.05, 0.95, 0.95))
	else:
		Piezas.tubo(cabeza, 0.20, 0.20, 0.40, c, Vector3(0, 0.02, 0))
	var z: float = [0.182, 0.200, 0.202][tipo]
	Piezas.caja(cabeza, Vector3(0.32, 0.20, 0.06), negro, Vector3(0, 0.01, z - 0.012))
	for x in [-0.075, 0.075]:
		ojos.append(Piezas.bola(cabeza, 0.032, Piezas.mat(Color("bff3ff"), 2.2), Vector3(x, 0.035, z + 0.020), Vector3(1, 1.25, 0.3), 14))
	boca = Piezas.caja(cabeza, Vector3(0.10, 0.02, 0.01), Piezas.mat(Color("bff3ff"), 2.0), Vector3(0, -0.048, z + 0.021))
	Piezas.tubo(cabeza, 0.008, 0.008, 0.14, gris, Vector3(0.12, 0.26, 0))
	Piezas.bola(cabeza, 0.028, Piezas.mat(Color("ff8a5c"), 2.0), Vector3(0.12, 0.34, 0), Vector3.ONE, 10)

func como_esta() -> String:
	return datos.oficio

func pone_cara(_c: String, dura := 4.0) -> void:
	cara_dura = dura

func hace(g: String, dura := 2.0) -> void:
	gesto = g
	gesto_fin = t + dura

func alegra(_x: float) -> void:
	hace("salta", 1.4)

func _process(d: float) -> void:
	t += d
	if gesto != "" and t > gesto_fin:
		gesto = ""
	var cerca := visita and visita.global_position.distance_to(global_position) < 3.0
	letrero.visible = cerca and not hablando
	var anda := false
	if hablando:
		var v := visita.global_position - global_position
		rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), minf(1.0, d * 6.0))
	elif ruta.is_empty():
		rotation.y = lerp_angle(rotation.y, mira_a, minf(1.0, d * 3.0))
	else:
		espera -= d
		var v: Vector3 = ruta[va] - position
		var tapa := visita and (visita.global_position - global_position).length() < 1.0 and (visita.global_position - global_position).dot(v) > 0.0
		if v.length() < 0.10:
			if espera <= 0.0:
				espera = randf_range(1.5, 7.0)
				va = (va + 1) % ruta.size()
		elif espera <= 0.0 and not tapa:
			anda = true
			position += v.normalized() * minf(v.length(), d * (0.65 if quien == "nona" else 1.0))
			rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), minf(1.0, d * 7.0))
	cuerpo.position.y = lerpf(cuerpo.position.y, absf(sin(t * 5.0)) * (0.05 if anda else 0.0) + (absf(sin(t * 6.0)) * 0.2 if gesto in ["salta", "baila"] else sin(t * 1.6) * 0.006), minf(1.0, d * 12.0))
	cuerpo.rotation.z = lerpf(cuerpo.rotation.z, sin(t * 6.6) * 0.16 if gesto == "baila" else 0.0, minf(1.0, d * 9.0))
	var mira := Vector3(0, sin(t * 0.6) * 0.3, 0)
	if cerca and not anda:
		var l := global_basis.inverse() * (visita.global_position + Vector3(0, 1.3, 0) - cabeza.global_position)
		if absf(atan2(l.x, l.z)) < 1.5:
			mira = Vector3(clampf(-atan2(l.y, Vector2(l.x, l.z).length()), -0.4, 0.4), clampf(atan2(l.x, l.z), -1.1, 1.1), sin(t * 0.9) * 0.05)
	cabeza.rotation = cabeza.rotation.lerp(mira, minf(1.0, d * 6.0))
	var b := Vector3(-0.9 if quien == "pixel" else 0.0, 0, 0)
	brazos[0].rotation = brazos[0].rotation.lerp(b + Vector3(sin(t * 5.0) * 0.4 if anda and quien != "pixel" else -voz * 0.5, 0.45 if quien == "pixel" else 0.0, -0.12), minf(1.0, d * 9.0))
	brazos[1].rotation = brazos[1].rotation.lerp(Vector3(0, 0, 2.5 + sin(t * 9.0) * 0.3) if gesto == "saluda" else (Vector3(-2.2, 0, 0) if gesto == "choca" else b + Vector3(-sin(t * 5.0) * 0.4 if anda and quien != "pixel" else -voz * 0.9, -0.45 if quien == "pixel" else 0.0, 0.12)), minf(1.0, d * 9.0))
	voz = maxf(0.0, voz - d * 3.0)
	cara_dura -= d
	for o in ojos:
		o.scale.y = 0.12 if fmod(t, 4.1) < 0.12 else (0.55 if cara_dura > 0.0 else 1.25)
	boca.scale = Vector3(1.4 if cara_dura > 0.0 else 1.0, 1.0 + voz * 3.0, 1)
