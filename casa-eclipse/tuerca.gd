class_name Tuerca
extends Node3D
## Tuerca, el robot chico de Eclipse. Apagado está en la mesa del taller; una vez arreglado sigue a Eclipse, y a veces se pierde.

var vivo := false
var perdido := false
var sigue_a: Node3D
var huella: Array[Vector3] = []
var t := 0.0
var cabeza: Node3D
var ruedas: Array[Node3D] = []
var luz: Node3D
var ojos: Array[Node3D] = []
var pita := 0.0
var bip: AudioStreamPlayer3D

func _ready() -> void:
	var gris := Piezas.mat(Color("a7b2c8"), 0.0, 0.4, 0.5)
	var naranjo := Piezas.mat(Color("f08a3c"))
	Piezas.caja(self, Vector3(0.24, 0.18, 0.20), gris, Vector3(0, 0.17, 0))
	Piezas.caja(self, Vector3(0.16, 0.06, 0.01), naranjo, Vector3(0, 0.16, 0.102))
	for x in [-0.14, 0.14]:
		ruedas.append(Piezas.tubo(self, 0.075, 0.075, 0.05, Piezas.mat(Color("23263a")), Vector3(x, 0.075, 0), Vector3(0, 0, 90)))
	cabeza = Node3D.new()
	cabeza.position = Vector3(0, 0.34, 0)
	add_child(cabeza)
	Piezas.caja(cabeza, Vector3(0.20, 0.14, 0.16), gris)
	Piezas.caja(cabeza, Vector3(0.17, 0.09, 0.01), Piezas.mat(Color("101224")), Vector3(0, 0, 0.081))
	for x in [-0.04, 0.04]:
		ojos.append(Piezas.bola(cabeza, 0.018, Piezas.mat(Color("6fe3ff"), 2.4), Vector3(x, 0.005, 0.088), Vector3(1, 1.3, 0.4), 10))
	Piezas.tubo(cabeza, 0.006, 0.006, 0.10, gris, Vector3(0.05, 0.12, 0))
	luz = Piezas.bola(cabeza, 0.02, Piezas.mat(Color("ff8a5c"), 2.4), Vector3(0.05, 0.175, 0), Vector3.ONE, 10)
	bip = AudioStreamPlayer3D.new()
	bip.unit_size = 5.0
	bip.max_distance = 26.0
	add_child(bip)

func despierta(donde: Vector3, a: Node3D) -> void:
	vivo = true
	perdido = false
	sigue_a = a
	position = donde
	huella.clear()

func esconde(donde: Vector3) -> void:
	vivo = true
	perdido = true
	sigue_a = null
	huella.clear()
	position = donde

func _process(d: float) -> void:
	t += d
	for o in ojos:
		o.visible = vivo
		o.scale.y = 0.15 if fmod(t, 3.7) < 0.12 else 1.3
	luz.visible = not vivo or fmod(t, 1.0) < 0.6
	if not vivo:
		luz.visible = false
		cabeza.rotation = Vector3(0.35, 0, 0.12)
		return
	cabeza.rotation = Vector3(sin(t * 0.9) * 0.08, sin(t * 0.6) * 0.5, sin(t * 1.3) * 0.05)
	if perdido:
		pita -= d
		if pita <= 0.0:
			pita = 2.6
			bip.pitch_scale = randf_range(0.95, 1.1)
			bip.play()
		return
	if not sigue_a:
		return
	var p := sigue_a.global_position      # sigue las pisadas: por donde pasó el otro, él también puede pasar
	if huella.is_empty() or huella[-1].distance_to(p) > 0.30:
		huella.append(p)
		if huella.size() > 80:
			huella.pop_front()
	if Vector2(p.x - position.x, p.z - position.z).length() > 0.95 and not huella.is_empty():
		var v := huella[0] - position
		if v.length() < 0.16:
			huella.pop_front()
		else:
			var paso := minf(v.length(), d * clampf(huella.size() * 0.42, 0.9, 4.2))
			position += v.normalized() * paso
			rotation.y = lerp_angle(rotation.y, atan2(v.x, v.z), minf(1.0, d * 8.0))
			for r in ruedas:
				r.rotate_object_local(Vector3.UP, -paso / 0.075)
	elif huella.size() > 3:
		huella = [huella[-1]]
