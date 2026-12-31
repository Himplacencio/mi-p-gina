class_name MiCasa
extends Node3D
## La casa de la persona, en su propia cúpula. Todo se puede cambiar: muebles, colores de la casa y de cada mueble.

const CENTRO := Vector3(30, 0, 0)      ## el centro de su cúpula
const RADIO := 10.0
const R := 3.5                         ## la casa
const COLORES := ["d2694f", "e0a04a", "f3c987", "5fa85a", "4fb3a5", "4b78c2", "7a5cb0", "ff9ecb", "f0ece4", "3a3f58"]
## lugar: [nombre, dónde (desde el centro de la casa), giro, muebles (el tercero es regalo de Eclipse), hacia dónde se marca]
const PUESTOS := {
	"dormir": ["Tu lugar para dormir", Vector3(-2.0, 0, -1.3), 0.0, ["Cama", "Colchón en el piso", "Hamaca"]],
	"asiento": ["Tu asiento", Vector3(1.75, 0, 1.0), -120.0, ["Sillón", "Puf", "Mecedora"]],
	"mesa": ["Tu mesa", Vector3(0.45, 0, -2.45), 0.0, ["Escritorio con PC", "Mesa con sillas", "Batería"]],
	"pared": ["Tu rincón", Vector3(2.55, 0, -1.25), -64.0, ["Repisa", "Televisor", "Acuario"]],
	"planta": ["Tu esquina", Vector3(-1.85, 0, 1.55), 0.0, ["Planta", "Lámpara de pie", "Globo lunar"]],
	"piso": ["Tu alfombra", Vector3(0, 0, 0.0), 0.0, ["Alfombra redonda", "Alfombra estrella", "Alfombra eclipse"]],
	"muro": ["Tu muro", Vector3(-3.36, 1.55, 0.35), 90.0, ["Reloj", "Cuadro de la Tierra", "Guirnalda de luces"]],
	"patio": ["Tu patio", Vector3(-3.6, 0, 5.6), 30.0, ["Mesa de picnic", "Fuente", "Cama elástica"]],
}
const PINTURAS := {"paredes": ["Paredes", "e9dfcf"], "techo": ["Techo", "3f7f8c"], "puerta": ["Puerta", "e0a04a"]}
var datos := {"muebles": {"dormir": [0, 5], "piso": [0, 2]}, "pinturas": {}, "regalos": []}
var casa: Node3D
var puerta: Node3D
var pintura := {}
var nodos := {}
var marcas := {}
var manecillas: Array = []
var girando: Array = []
var letrero: Label3D
var luces: Array = []

func _init() -> void:
	name = "MiCasa"

func lugar(p: Vector3) -> Vector3:
	return casa.to_global(p + Vector3(0, 0.12, 0))

func adentro(p: Vector3) -> bool:
	return Vector2(p.x - casa.position.x, p.z - casa.position.z).length() < R

func armar() -> void:
	casa = Node3D.new()
	casa.position = CENTRO + Vector3(1.2, 0, -2.2)
	casa.rotation_degrees.y = -48.0
	add_child(casa)
	for k in PINTURAS:      # materiales propios: al pintar se cambia el color y listo
		pintura[k] = (Piezas.mat(Color("eeeeee")) as StandardMaterial3D).duplicate()
	puerta = Piezas.casita(casa, R, pintura["paredes"], Piezas.mat(Color("8a6a4c")), pintura["techo"], pintura["puerta"])
	Piezas.tubo(casa, 0.32, 0.32, 0.03, Piezas.mat(Color("ffd9a0"), 1.6), Vector3(0, 3.02, 0))
	for x in [-1.05, 1.05]:
		luces.append(Piezas.bola(casa, 0.10, Piezas.mat(Color("ffce8a"), 2.6), Vector3(x, 1.88, R + 0.42)))
	Piezas.luz(casa, Color("ffd6a0"), 1.6, 6.5, Vector3(0, 2.3, 0.1))
	luces.append(Piezas.luz(casa, Color("ffbe7a"), 1.4, 6.0, Vector3(0, 2.3, R + 1.2)))
	_jardin()
	for k in PUESTOS:
		var m := Node3D.new()
		m.position = PUESTOS[k][1] + Vector3(0, 0.12 if k != "patio" else 0.0, 0)
		m.rotation_degrees.y = PUESTOS[k][2]
		casa.add_child(m)
		nodos[k] = m
		var a := Piezas.aro(m, 0.30, 0.36, Piezas.mat(Color(1.0, 0.8, 0.5, 0.75), 0.9), Vector3(0, 0.03, 0) if k != "muro" else Vector3(0, 0, 0.05), Vector3.ZERO if k != "muro" else Vector3(90, 0, 0))
		a.set_meta("marca", true)
		marcas[k] = a
	pinta()
	Piezas.juntar(self, [puerta] + nodos.values())
	for k in PUESTOS:
		pone(k)

func _jardin() -> void:
	var az := RandomNumberGenerator.new()
	az.seed = 5
	for m in [[Vector3(25.4, 0, 5.2), 2.9], [Vector3(24.6, 0, -4.6), 2.7], [Vector3(35.6, 0, 4.4), 3.2]]:
		Piezas.tubo(self, m[1], m[1] + 0.12, 0.05, Piezas.mat(Color("4c8748")), m[0] + Vector3(0, 0.02, 0), Vector3.ZERO, false, 36)
	var frente := casa.to_global(Vector3(0, 0, R + 0.9))
	for i in 7:
		var p := Vector3(20.9, 0, 0).lerp(frente, i / 6.0)
		Piezas.tubo(self, 0.42, 0.45, 0.07, Piezas.mat(Color("8f93a3")), p + Vector3(0, 0.03, sin(i * 2.0) * 0.12), Vector3(0, i * 37, 0), false, 9)
	for p in [Vector3(35.8, 0, 6.2), Vector3(23.4, 0, -5.4)]:      # arbolitos
		Piezas.tubo(self, 0.09, 0.16, 1.5, Piezas.mat(Color("80573a")), p + Vector3(0, 0.75, 0), Vector3.ZERO, true, 12)
		for i in 5:
			Piezas.bola(self, az.randf_range(0.45, 0.62), Piezas.mat(Color("7cc274") if i % 2 else Color("68b06a")), p + Vector3(cos(i * 2.4) * 0.42, 1.65 + (i % 3) * 0.28, sin(i * 2.4) * 0.42), Vector3(1, 0.85, 1), 14)
	Piezas.caja(self, Vector3(0.08, 1.05, 0.08), Piezas.mat(Color("80573a")), Vector3(22.6, 0.52, 1.5))      # tu buzón
	Piezas.caja(self, Vector3(0.46, 0.24, 0.30), Piezas.mat(Color("4fb3a5")), Vector3(22.6, 1.12, 1.5))
	letrero = Label3D.new()
	letrero.font_size = 60
	letrero.pixel_size = 0.0021
	letrero.outline_size = 0
	letrero.modulate = Color("10261f")
	letrero.position = Vector3(22.365, 1.12, 1.5)
	letrero.rotation_degrees.y = -90
	add_child(letrero)
	for p in [Vector3(22.0, 0.4, -1.5), Vector3(25.6, 0.4, 1.9)]:
		Piezas.tubo(self, 0.035, 0.05, 0.42, Piezas.mat(Color("6b7286")), p - Vector3(0, 0.19, 0))
		luces.append(Piezas.bola(self, 0.10, Piezas.mat(Color("ffd79c"), 2.0), p + Vector3(0, 0.10, 0), Vector3(1, 0.8, 1), 14))

func pinta() -> void:
	for k in PINTURAS:
		(pintura[k] as StandardMaterial3D).albedo_color = Color(str(datos.pinturas.get(k, PINTURAS[k][1])))

## los muebles que ya se pueden usar en un lugar: los dos primeros siempre, el tercero cuando Eclipse lo regala
func puede(k: String, i: int) -> bool:
	return i < 2 or k in datos.regalos

func pone(k: String) -> void:
	var n: Node3D = nodos[k]
	for h in n.get_children():
		if not h.has_meta("marca"):
			n.remove_child(h)
			h.queue_free()
	if k == "muro":
		manecillas.clear()
	girando = girando.filter(func(x: Node3D) -> bool: return is_instance_valid(x) and x.is_inside_tree())
	var d: Array = datos.muebles.get(k, [])
	marcas[k].visible = d.is_empty()
	if d.is_empty():
		return
	var m := Node3D.new()
	n.add_child(m)
	_mueble(m, k, int(d[0]), Piezas.mat(Color(COLORES[int(d[1]) % COLORES.size()])))

func nombre(k: String) -> String:
	var d: Array = datos.muebles.get(k, [])
	return "" if d.is_empty() else PUESTOS[k][3][int(d[0])]

func _mueble(m: Node3D, k: String, i: int, c: Material) -> void:
	var madera := Piezas.mat(Color("b07a45"))
	var oscura := Piezas.mat(Color("7a5230"))
	var crema := Piezas.mat(Color("f6ead6"))
	var gris := Piezas.mat(Color("6b7286"))
	match [k, i]:
		["dormir", 0]:
			Piezas.caja(m, Vector3(1.1, 0.28, 1.95), madera, Vector3(0, 0.16, 0), Vector3.ZERO, true)
			Piezas.caja(m, Vector3(1.02, 0.18, 1.87), crema, Vector3(0, 0.38, 0))
			Piezas.caja(m, Vector3(1.08, 0.12, 1.25), c, Vector3(0, 0.44, 0.33))
			Piezas.caja(m, Vector3(1.1, 0.8, 0.09), oscura, Vector3(0, 0.42, -0.97))
			Piezas.bola(m, 0.26, crema, Vector3(0, 0.52, -0.66), Vector3(1.35, 0.36, 0.8))
		["dormir", 1]:
			Piezas.caja(m, Vector3(1.05, 0.16, 1.9), crema, Vector3(0, 0.09, 0), Vector3.ZERO, true)
			Piezas.caja(m, Vector3(1.10, 0.10, 1.2), c, Vector3(0.03, 0.17, 0.32), Vector3(0, 4, 0))
			Piezas.bola(m, 0.24, c, Vector3(-0.1, 0.24, -0.68), Vector3(1.35, 0.38, 0.8))
		["dormir", 2]:
			for z in [-1.05, 1.05]:
				Piezas.tubo(m, 0.045, 0.06, 1.5, oscura, Vector3(0, 0.75, z), Vector3(-10 * signf(z), 0, 0), true)
			for j in 14:
				var q := (j - 6.5) / 7.0
				Piezas.caja(m, Vector3(0.78 - q * q * 0.45, 0.02, 0.17), c if j % 2 else crema, Vector3(0, 0.55 + q * q * 0.72, q * 1.06), Vector3(-rad_to_deg(atan(1.36 * q)), 0, 0))
		["asiento", 0]:
			Piezas.caja(m, Vector3(1.25, 0.26, 0.66), c, Vector3(0, 0.24, 0.05), Vector3.ZERO, true)
			Piezas.caja(m, Vector3(1.25, 0.66, 0.20), c, Vector3(0, 0.62, -0.32), Vector3(-10, 0, 0), true)
			for x in [-0.68, 0.68]:
				Piezas.capsula(m, 0.12, 0.80, c, Vector3(x, 0.44, 0.02), Vector3(90, 0, 0))
			Piezas.bola(m, 0.18, crema, Vector3(-0.38, 0.52, -0.12), Vector3(1, 1, 0.45))
		["asiento", 1]:
			Piezas.bola(m, 0.52, c, Vector3(0, 0.26, 0), Vector3(1, 0.62, 1))
			Piezas.bola(m, 0.36, c, Vector3(0, 0.52, -0.26), Vector3(1, 0.8, 0.6))
		["asiento", 2]:
			for x in [-0.32, 0.32]:
				for j in 6:
					var a := (j - 2.5) * 0.19
					Piezas.caja(m, Vector3(0.05, 0.05, 0.22), oscura, Vector3(x, 0.95 - cos(a) * 0.92, sin(a) * 0.95), Vector3(-rad_to_deg(a), 0, 0))
				Piezas.caja(m, Vector3(0.05, 0.42, 0.05), oscura, Vector3(x, 0.24, 0.25))
				Piezas.caja(m, Vector3(0.05, 1.1, 0.05), oscura, Vector3(x, 0.60, -0.28), Vector3(-14, 0, 0))
				Piezas.caja(m, Vector3(0.06, 0.04, 0.60), oscura, Vector3(x, 0.66, 0.0))
			Piezas.caja(m, Vector3(0.62, 0.08, 0.60), c, Vector3(0, 0.44, 0.0))
			for j in 5:
				Piezas.caja(m, Vector3(0.58, 0.08, 0.03), c, Vector3(0, 0.58 + j * 0.13, -0.27 - j * 0.033), Vector3(-14, 0, 0))
		["mesa", 0]:
			Piezas.caja(m, Vector3(1.55, 0.06, 0.68), madera, Vector3(0, 0.74, 0), Vector3.ZERO, true)
			for x in [-0.7, 0.7]:
				Piezas.caja(m, Vector3(0.06, 0.72, 0.58), oscura, Vector3(x, 0.36, 0), Vector3.ZERO, true)
			Piezas.caja(m, Vector3(0.78, 0.46, 0.04), Piezas.mat(Color("14161f")), Vector3(-0.1, 1.12, -0.18))
			Piezas.caja(m, Vector3(0.74, 0.42, 0.01), Piezas.mat(Color("2a2f63"), 0.8), Vector3(-0.1, 1.12, -0.155))
			Piezas.bola(m, 0.09, Piezas.mat(Color("ffb35c"), 1.8), Vector3(-0.1, 1.13, -0.15), Vector3(1, 1, 0.05))
			Piezas.bola(m, 0.08, Piezas.mat(Color("101224")), Vector3(-0.075, 1.14, -0.146), Vector3(1, 1, 0.05))
			Piezas.tubo(m, 0.04, 0.12, 0.13, Piezas.mat(Color("14161f")), Vector3(-0.1, 0.83, -0.2))
			Piezas.caja(m, Vector3(0.46, 0.025, 0.15), Piezas.mat(Color("23263a")), Vector3(-0.12, 0.785, 0.14))
			Piezas.caja(m, Vector3(0.43, 0.012, 0.12), c, Vector3(-0.12, 0.80, 0.14))
			Piezas.caja(m, Vector3(0.20, 0.44, 0.42), Piezas.mat(Color("191c2b")), Vector3(0.58, 0.99, -0.05))
			for y in [0.88, 1.05]:
				Piezas.aro(m, 0.055, 0.075, Piezas.mat(Color("7fd6ff"), 2.0), Vector3(0.58, y, 0.165), Vector3(90, 0, 0))
			Piezas.tubo(m, 0.20, 0.20, 0.06, c, Vector3(-0.1, 0.46, 0.62))
			Piezas.tubo(m, 0.03, 0.16, 0.44, gris, Vector3(-0.1, 0.22, 0.62))
		["mesa", 1]:
			Piezas.tubo(m, 0.52, 0.52, 0.05, madera, Vector3(0, 0.74, 0.1), Vector3.ZERO, true, 32)
			Piezas.tubo(m, 0.05, 0.22, 0.72, oscura, Vector3(0, 0.36, 0.1), Vector3.ZERO, true)
			for x in [-0.82, 0.82]:
				Piezas.tubo(m, 0.21, 0.19, 0.07, c, Vector3(x, 0.45, 0.1), Vector3.ZERO, true)
				Piezas.tubo(m, 0.04, 0.15, 0.42, oscura, Vector3(x, 0.21, 0.1))
			Piezas.tubo(m, 0.08, 0.05, 0.14, c, Vector3(0, 0.84, 0.1))
			for j in 4:
				Piezas.bola(m, 0.045, Piezas.mat([Color("ff8f6b"), Color("ffd166"), Color("b79bff"), Color("ff9ecb")][j]), Vector3(cos(j * 1.6) * 0.06, 0.98 + (j % 2) * 0.05, 0.1 + sin(j * 1.6) * 0.06), Vector3.ONE, 10)
		["mesa", 2]:
			Piezas.tubo(m, 0.34, 0.34, 0.42, c, Vector3(0, 0.36, 0.0), Vector3(90, 0, 0), true)
			Piezas.tubo(m, 0.315, 0.315, 0.43, crema, Vector3(0, 0.36, 0.0), Vector3(90, 0, 0))
			for p in [[Vector3(-0.22, 0.82, 0.02), 0.17], [Vector3(0.20, 0.82, 0.02), 0.15], [Vector3(0.62, 0.52, 0.18), 0.22], [Vector3(-0.60, 0.60, 0.18), 0.19]]:
				Piezas.tubo(m, p[1], p[1], 0.19, c, p[0], Vector3(12, 0, 0))
				Piezas.tubo(m, p[1] * 0.95, p[1] * 0.95, 0.2, crema, p[0], Vector3(12, 0, 0))
			for x in [-0.78, 0.74]:
				Piezas.tubo(m, 0.015, 0.015, 1.15, gris, Vector3(x, 0.58, -0.22))
				Piezas.tubo(m, 0.03, 0.24, 0.03, Piezas.mat(Color("e9b949"), 0.0, 0.3, 0.8), Vector3(x, 1.16, -0.22), Vector3(12, 0, 6))
			Piezas.tubo(m, 0.18, 0.18, 0.08, oscura, Vector3(0, 0.48, 0.62))
			Piezas.tubo(m, 0.03, 0.15, 0.44, gris, Vector3(0, 0.22, 0.62))
		["pared", 0]:
			Piezas.caja(m, Vector3(1.1, 1.7, 0.05), oscura, Vector3(0, 0.85, -0.14), Vector3.ZERO, true)
			for x in [-0.55, 0.55]:
				Piezas.caja(m, Vector3(0.05, 1.7, 0.32), madera, Vector3(x, 0.85, 0), Vector3.ZERO, true)
			var az := RandomNumberGenerator.new()
			az.seed = 8
			for f in 5:
				Piezas.caja(m, Vector3(1.1, 0.04, 0.32), madera, Vector3(0, 0.05 + f * 0.41, 0))
				var x := -0.5
				while f < 4 and x < 0.36:
					var an := az.randf_range(0.035, 0.07)
					var al := az.randf_range(0.22, 0.32)
					if az.randf() > 0.25:
						Piezas.caja(m, Vector3(an, al, 0.2), c if az.randf() > 0.6 else Piezas.mat(Color(COLORES[az.randi() % 9])), Vector3(x + an / 2.0, 0.07 + f * 0.41 + al / 2.0, 0.02))
					x += an + 0.007
			Piezas.bola(m, 0.12, c, Vector3(0.25, 1.83, 0))
		["pared", 1]:
			Piezas.caja(m, Vector3(1.3, 0.42, 0.40), madera, Vector3(0, 0.21, 0), Vector3.ZERO, true)
			Piezas.caja(m, Vector3(1.2, 0.72, 0.05), Piezas.mat(Color("14161f")), Vector3(0, 0.90, -0.04))
			Piezas.caja(m, Vector3(1.14, 0.66, 0.01), Piezas.mat(Color("1c2f5e"), 0.7), Vector3(0, 0.90, -0.008))
			Piezas.bola(m, 0.20, Piezas.mat(Color("f0ece4"), 0.8), Vector3(0.22, 0.98, -0.005), Vector3(1, 1, 0.03))
			for j in 4:
				Piezas.caja(m, Vector3(1.14, 0.05 + 0.03 * j, 0.012), Piezas.mat(Color("3a6b5a").lerp(Color("14261f"), j / 4.0), 0.4), Vector3(0, 0.74 - j * 0.045, -0.006 + j * 0.001))
			Piezas.caja(m, Vector3(0.34, 0.06, 0.22), c, Vector3(-0.3, 0.45, 0.04))
			Piezas.capsula(m, 0.035, 0.18, c, Vector3(0.28, 0.46, 0.10), Vector3(0, 0, 90))
		["pared", 2]:
			Piezas.caja(m, Vector3(1.2, 0.55, 0.46), madera, Vector3(0, 0.275, 0), Vector3.ZERO, true)
			Piezas.caja(m, Vector3(1.08, 0.60, 0.40), Piezas.mat(Color(0.35, 0.75, 1.0, 0.28), 0.25, 0.05), Vector3(0, 0.87, 0)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			Piezas.caja(m, Vector3(1.08, 0.06, 0.40), Piezas.mat(Color("e2cf9f")), Vector3(0, 0.59, 0))
			Piezas.caja(m, Vector3(1.14, 0.05, 0.46), Piezas.mat(Color("23263a")), Vector3(0, 1.19, 0))
			for j in 5:
				Piezas.bola(m, 0.05, Piezas.mat(Color("5fa85a")), Vector3(-0.42 + j * 0.2, 0.72 + (j % 2) * 0.05, -0.1), Vector3(0.5, 2.4 + (j % 3), 0.5), 8)
			for j in 4:
				var eje := Node3D.new()
				eje.position = Vector3(-0.05 + 0.1 * (j % 2), 0.76 + j * 0.085, 0)
				m.add_child(eje)
				var pez := Node3D.new()
				pez.position = Vector3(0, 0, 0.12)
				eje.add_child(pez)
				var tinte: Material = c if j % 2 == 0 else Piezas.mat(Color("ffb35c"), 0.5)
				Piezas.bola(pez, 0.05, tinte, Vector3.ZERO, Vector3(1.5, 0.8, 0.45), 10)
				Piezas.bola(pez, 0.032, tinte, Vector3(-0.085, 0, 0), Vector3(0.7, 1.2, 0.3), 8)
				eje.scale = Vector3(3.0, 1, 1)
				pez.scale = Vector3(1.0 / 3.0, 1, 1)
				eje.set_meta("vel", 0.35 + j * 0.13)
				girando.append(eje)
		["planta", 0]:
			Piezas.maceta(m, Vector3.ZERO, 1.35, c)
		["planta", 1]:
			Piezas.tubo(m, 0.16, 0.18, 0.04, gris, Vector3(0, 0.02, 0))
			Piezas.tubo(m, 0.018, 0.018, 1.5, gris, Vector3(0, 0.76, 0))
			Piezas.tubo(m, 0.13, 0.26, 0.30, c, Vector3(0, 1.58, 0))
			Piezas.bola(m, 0.09, Piezas.mat(Color("ffe2b0"), 2.4), Vector3(0, 1.45, 0))
			Piezas.luz(m, Color("ffc98a"), 0.8, 3.4, Vector3(0.2, 1.4, -0.2))
		["planta", 2]:
			Piezas.tubo(m, 0.10, 0.26, 0.55, c, Vector3(0, 0.275, 0))
			Piezas.aro(m, 0.37, 0.40, Piezas.mat(Color("e9b949"), 0.0, 0.3, 0.8), Vector3(0, 0.95, 0), Vector3(90, 0, 23))
			var g := Node3D.new()
			g.position = Vector3(0, 0.95, 0)
			m.add_child(g)
			Piezas.bola(g, 0.34, Piezas.mat(Color("d9d9e2"), 0.35), Vector3.ZERO, Vector3.ONE, 32)
			for j in 12:
				var d := Vector3(cos(j * 2.4), (j - 5.5) / 6.5, sin(j * 2.4)).normalized()
				Piezas.bola(g, 0.05 + 0.03 * (j % 3), Piezas.mat(Color("a9a9b8"), 0.2), d * 0.315, Vector3.ONE, 10)
			g.set_meta("vel", 0.25)
			girando.append(g)
		["piso", 0]:
			for q in [[1.45, c], [1.20, crema], [0.95, c]]:
				Piezas.tubo(m, q[0], q[0], 0.02, q[1], Vector3(0, 0.012 + (1.45 - q[0]) * 0.02, 0), Vector3.ZERO, false, 48)
		["piso", 1]:
			Piezas.estrella(m, 1.6, 0.85, 0.02, c, Vector3(0, 0.012, 0))
			Piezas.estrella(m, 1.1, 0.58, 0.02, crema, Vector3(0, 0.020, 0))
		["piso", 2]:
			for q in [[1.5, "ffcf8a"], [1.35, "f08a3c"], [1.12, "1c2140"]]:
				Piezas.tubo(m, q[0], q[0], 0.02, Piezas.mat(Color(q[1])) if q[1] != "f08a3c" else c, Vector3(0, 0.012 + (1.5 - q[0]) * 0.02, 0), Vector3.ZERO, false, 48)
		["muro", 0]:
			Piezas.tubo(m, 0.30, 0.30, 0.05, c, Vector3(0, 0, 0.02), Vector3(90, 0, 0), false, 32)
			Piezas.tubo(m, 0.26, 0.26, 0.052, crema, Vector3(0, 0, 0.022), Vector3(90, 0, 0), false, 32)
			for j in 12:
				Piezas.caja(m, Vector3(0.012, 0.04 if j % 3 else 0.06, 0.01), oscura, Vector3(sin(j * TAU / 12.0) * 0.215, cos(j * TAU / 12.0) * 0.215, 0.05), Vector3(0, 0, -j * 30.0))
			for q in [[0.13, 0.022], [0.19, 0.014]]:
				var eje := Node3D.new()
				eje.position = Vector3(0, 0, 0.056)
				m.add_child(eje)
				Piezas.caja(eje, Vector3(q[1], q[0], 0.008), oscura, Vector3(0, q[0] / 2.0, 0))
				manecillas.append(eje)
		["muro", 1]:
			Piezas.caja(m, Vector3(1.0, 0.70, 0.04), c, Vector3(0, 0, 0.02))
			Piezas.caja(m, Vector3(0.90, 0.60, 0.045), Piezas.mat(Color("0b0e1e")), Vector3(0, 0, 0.022))
			Piezas.bola(m, 0.21, Piezas.mat(Color("3f86d8"), 0.35), Vector3(0.08, 0.02, 0.045), Vector3(1, 1, 0.04))
			for q in [Vector3(0.02, 0.08, 0.054), Vector3(0.14, -0.04, 0.054), Vector3(0.13, 0.12, 0.053)]:
				Piezas.bola(m, 0.065, Piezas.mat(Color("6fbb62"), 0.3), q, Vector3(1.2, 0.8, 0.04))
			for j in 9:
				Piezas.bola(m, 0.007, Piezas.mat(Color("ffffff"), 2.0), Vector3(-0.40 + 0.1 * j, sin(j * 2.3) * 0.25, 0.048), Vector3.ONE, 6)
		["muro", 2]:
			for j in 9:
				var x := (j - 4) * 0.17
				Piezas.bola(m, 0.05, Piezas.mat([Color("ffd08a"), Color("ff9e6b"), Color("b79bff")][j % 3], 2.4), Vector3(x, 0.32 + x * x * 0.55, 0.10 + x * x * 0.24), Vector3.ONE, 10)
			for j in 3:
				Piezas.caja(m, Vector3(0.24, 0.28, 0.01), c if j == 1 else crema, Vector3((j - 1) * 0.32, 0.02, 0.05), Vector3(0, 0, (j - 1) * 6.0))
				Piezas.caja(m, Vector3(0.19, 0.18, 0.012), Piezas.mat([Color("4b78c2"), Color("ffb35c"), Color("5fa85a")][j]), Vector3((j - 1) * 0.32, 0.045, 0.051), Vector3(0, 0, (j - 1) * 6.0))
		["patio", 0]:
			Piezas.caja(m, Vector3(1.5, 0.07, 0.7), c, Vector3(0, 0.72, 0), Vector3.ZERO, true)
			for z in [-0.62, 0.62]:
				Piezas.caja(m, Vector3(1.5, 0.06, 0.28), madera, Vector3(0, 0.42, z), Vector3.ZERO, true)
			for x in [-0.55, 0.55]:
				Piezas.caja(m, Vector3(0.07, 0.80, 0.07), madera, Vector3(x, 0.38, 0.28), Vector3(28, 0, 0))
				Piezas.caja(m, Vector3(0.07, 0.80, 0.07), madera, Vector3(x, 0.38, -0.28), Vector3(-28, 0, 0))
			Piezas.tubo(m, 0.10, 0.07, 0.10, crema, Vector3(0.3, 0.80, 0))
		["patio", 1]:
			Piezas.tubo(m, 0.95, 1.0, 0.36, c, Vector3(0, 0.18, 0), Vector3.ZERO, true, 32)
			Piezas.tubo(m, 0.84, 0.84, 0.02, Piezas.mat(Color("6fc8ff"), 0.35, 0.1), Vector3(0, 0.36, 0), Vector3.ZERO, false, 32)
			Piezas.tubo(m, 0.10, 0.16, 0.85, crema, Vector3(0, 0.60, 0))
			Piezas.tubo(m, 0.36, 0.12, 0.13, crema, Vector3(0, 1.03, 0))
			var g := Piezas.gotas(m, 60, 1.6, Vector3(0, 1.12, 0))
			g.direction = Vector3.UP
			g.spread = 24.0
			g.initial_velocity_min = 1.2
			g.initial_velocity_max = 1.5
			g.gravity = Vector3(0, -1.9, 0)
		["patio", 2]:
			Piezas.tubo(m, 1.15, 1.15, 0.03, Piezas.mat(Color("191c2b")), Vector3(0, 0.40, 0), Vector3.ZERO, true, 36)
			Piezas.aro(m, 1.08, 1.30, c, Vector3(0, 0.40, 0))
			for j in 6:
				Piezas.tubo(m, 0.035, 0.035, 0.40, gris, Vector3(cos(j * TAU / 6.0) * 1.16, 0.20, sin(j * TAU / 6.0) * 1.16))

func _process(d: float) -> void:
	for g in girando:
		if is_instance_valid(g):
			g.rotation.y += d * float(g.get_meta("vel"))
	if manecillas.size() == 2:
		var h := Time.get_time_dict_from_system()
		manecillas[0].rotation.z = -TAU * (fmod(h.hour, 12.0) + h.minute / 60.0) / 12.0
		manecillas[1].rotation.z = -TAU * h.minute / 60.0
