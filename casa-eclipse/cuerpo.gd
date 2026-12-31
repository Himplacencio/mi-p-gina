class_name Cuerpo
extends Node3D
## El cuerpo de la persona: se ve al mirar hacia abajo, camina con ella y da sombra.

var traje: StandardMaterial3D
var piernas: Array = []      ## [cadera, rodilla]
var brazos: Array[Node3D] = []
var t := 0.0
var sentado := 0.0

func _init(color: Color) -> void:
	traje = (Piezas.mat(Color("ffffff"), 0.0, 0.8) as StandardMaterial3D).duplicate()
	traje.albedo_color = color
	var blanco := Piezas.mat(Color("e9ecf5"), 0.0, 0.6)
	var bota := Piezas.mat(Color("3a3f58"))
	var naranjo := Piezas.mat(Color("f08a3c"))
	Piezas.capsula(self, 0.155, 0.56, traje, Vector3(0, 0.82, 0.25)).scale = Vector3(1.16, 1, 0.82)
	Piezas.caja(self, Vector3(0.17, 0.11, 0.04), blanco, Vector3(0, 0.93, 0.125), Vector3(8, 0, 0))
	for x in [-0.05, 0.0, 0.05]:
		Piezas.bola(self, 0.014, Piezas.mat([Color("ff5a3c"), Color("ffd166"), Color("6fe3ff")][int(x * 20.0) + 1], 1.6), Vector3(x, 0.955, 0.102), Vector3.ONE, 8)
	Piezas.tubo(self, 0.175, 0.175, 0.05, naranjo, Vector3(0, 0.66, 0.235), Vector3.ZERO, false, 20).scale = Vector3(1, 1, 0.86)
	Piezas.caja(self, Vector3(0.26, 0.36, 0.14), blanco, Vector3(0, 0.93, 0.44))
	for x in [-0.095, 0.095]:
		var cadera := Node3D.new()
		cadera.position = Vector3(x, 0.60, 0.17)
		add_child(cadera)
		Piezas.capsula(cadera, 0.082, 0.36, traje, Vector3(0, -0.13, 0))
		var rodilla := Node3D.new()
		rodilla.position = Vector3(0, -0.28, 0)
		cadera.add_child(rodilla)
		Piezas.capsula(rodilla, 0.072, 0.32, traje, Vector3(0, -0.12, 0))
		Piezas.tubo(rodilla, 0.082, 0.082, 0.03, naranjo, Vector3(0, -0.16, 0))
		Piezas.capsula(rodilla, 0.078, 0.27, bota, Vector3(0, -0.245, -0.06), Vector3(90, 0, 0))
		piernas.append([cadera, rodilla])
	for x in [-0.23, 0.23]:
		var b := Node3D.new()
		b.position = Vector3(x, 1.03, 0.23)
		add_child(b)
		Piezas.capsula(b, 0.058, 0.44, traje, Vector3(0, -0.19, 0))
		Piezas.tubo(b, 0.066, 0.066, 0.03, naranjo, Vector3(0, -0.36, 0))
		Piezas.bola(b, 0.066, blanco, Vector3(0, -0.43, 0), Vector3(0.9, 1.1, 1.0))
		brazos.append(b)
	var casco := Piezas.bola(self, 0.21, blanco, Vector3(0, 1.36, 0.20))
	casco.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY

func anima(d: float, rapidez: float, en_el_aire: bool, posado: bool, acostado: bool, ocupa_mano: bool) -> void:
	t += d * rapidez * 2.7
	sentado = move_toward(sentado, 1.0 if posado else 0.0, d * 3.0)
	var k := minf(1.0, d * 12.0)
	for i in 2:
		var s := sin(t + i * PI) * minf(1.0, rapidez / 2.0)
		var cadera := s * 0.62
		var rodilla := maxf(0.0, cos(t + i * PI)) * -0.7 * minf(1.0, rapidez / 2.0)
		if en_el_aire:
			cadera = 0.5 if i else -0.2
			rodilla = -0.8
		if posado:
			cadera = 1.5
			rodilla = 0.0 if acostado else -1.45
		piernas[i][0].rotation.x = lerpf(piernas[i][0].rotation.x, cadera, k)
		piernas[i][1].rotation.x = lerpf(piernas[i][1].rotation.x, rodilla, k)
		var brazo := Vector3(-s * 0.55 + (0.35 if en_el_aire else 0.0), 0, (0.10 if i else -0.10) * (4.0 if en_el_aire else 1.0))
		if posado:
			brazo = Vector3(0.75, 0, 0.05 if i else -0.05)
		brazos[i].rotation = brazos[i].rotation.lerp(brazo, k)
	brazos[1].visible = not ocupa_mano
