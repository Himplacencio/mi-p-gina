class_name Sonidos
extends Node
## Los sonidos y la música se dibujan con cuentas: no hay ningún archivo de audio.

const RITMO := 22050.0
var hechos := {}
var musica: AudioStreamPlayer
var hilo: Thread

static func onda(largo: float, f: Callable, gira := false) -> AudioStreamWAV:
	var n := int(largo * RITMO)
	var b := PackedByteArray()
	b.resize(n * 2)
	for i in n:
		b.encode_s16(i * 2, int(clampf(f.call(i / RITMO), -1.0, 1.0) * 32000.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = int(RITMO)
	s.data = b
	if gira:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = n
	return s

static func golpes(x: float, cuando: Array, f: float, cae: float) -> float:
	var s := 0.0
	for g in cuando:
		if x > g:
			s += (sin(TAU * f * (x - g)) + 0.4 * sin(TAU * f * 2.07 * (x - g))) * exp(-(x - g) * cae)
	return s

static func notas(x: float, lista: Array, cada: float, cae: float) -> float:
	var s := 0.0
	for i in lista.size():
		var q := x - i * cada
		if q > 0.0:
			s += (sin(TAU * lista[i] * q) + 0.25 * sin(TAU * lista[i] * 2.0 * q)) * exp(-q * cae) * minf(1.0, q * 300.0)
	return s

func _ready() -> void:
	var ruido := RandomNumberGenerator.new()
	ruido.seed = 3
	var lo := [0.0]
	for x in [
		["blip", -17.0, onda(0.07, func(t: float) -> float: return sin(TAU * 420.0 * t) * exp(-t * 55.0) * minf(1.0, t * 400.0) * 0.5)],
		["golpe", -6.0, onda(0.75, func(t: float) -> float: return golpes(t, [0.0, 0.2, 0.4], 150.0, 38.0) * 0.6)],
		["toma", -12.0, onda(0.25, func(t: float) -> float: return notas(t, [520.0, 780.0], 0.06, 22.0) * 0.4)],
		["listo", -10.0, onda(1.5, func(t: float) -> float: return notas(t, [523.25, 659.25, 783.99, 1046.5], 0.11, 4.0) * 0.25)],
		["agua", -15.0, onda(0.9, func(t: float) -> float:
			lo[0] = lerpf(lo[0], ruido.randf_range(-1.0, 1.0), 0.22)
			return lo[0] * sin(minf(1.0, t / 0.9) * PI) * 0.9)],
		["bip", -8.0, onda(0.42, func(t: float) -> float: return notas(t, [1318.5, 1760.0, 1568.0], 0.10, 16.0) * 0.3)],
		["resorte", -10.0, onda(0.5, func(t: float) -> float: return sin(TAU * (130.0 + 260.0 * t) * t) * exp(-t * 7.0) * 0.6)],
		["tambor", -7.0, onda(1.6, func(t: float) -> float: return golpes(t, [0.0, 0.4, 0.8, 1.0], 85.0, 16.0) * 0.6 + golpes(t, [0.2, 0.6, 1.2], 210.0, 26.0) * 0.4)],
	]:
		var p := AudioStreamPlayer.new()
		p.stream = x[2]
		p.volume_db = x[1]
		add_child(p)
		hechos[x[0]] = p
	musica = AudioStreamPlayer.new()
	musica.volume_db = -22.0
	add_child(musica)

func suena(n: String, tono := 1.0) -> void:
	hechos[n].pitch_scale = tono
	hechos[n].play()

## Una canción lenta de cuatro acordes. Se calcula una vez, en otro hilo.
func pone_musica(si: bool) -> void:
	if not si:
		musica.stop()
	elif musica.stream:
		musica.play()
	elif not hilo:
		hilo = Thread.new()
		hilo.start(func() -> void:
			var s := _cancion()
			(func() -> void:
				musica.stream = s
				musica.play()).call_deferred())

func _cancion() -> AudioStreamWAV:
	var pulso := 0.75
	var acordes := [[130.81, 261.63, 329.63, 392.0, 493.88], [110.0, 220.0, 261.63, 329.63, 392.0], [87.31, 174.61, 220.0, 261.63, 329.63], [98.0, 196.0, 246.94, 293.66, 329.63]]
	var cantan := [4, 2, 3, 1, 2, 3, 4, 3]
	var total := int(pulso * 32.0 * RITMO)
	var mezcla := PackedFloat32Array()
	mezcla.resize(total)
	for a in 8:
		var ac: Array = acordes[a % 4]
		for v in 5:      # el colchón
			var f: float = ac[v]
			for i in int(pulso * 4.6 * RITMO):
				var t := i / RITMO
				var e := minf(1.0, t * 1.6) * minf(1.0, maxf(0.0, pulso * 4.6 - t) * 1.6)
				var j := (int(a * 4 * pulso * RITMO) + i) % total
				mezcla[j] += sin(TAU * f * t + sin(TAU * 0.3 * t) * 0.6) * e * (0.09 if v else 0.15)
		for k in 8:      # la melodía, como una cajita de música
			if a % 2 == 1 and k in [1, 4, 6]:
				continue
			var f: float = ac[cantan[(k + a) % 8]] * 2.0
			for i in int(1.4 * RITMO):
				var t := i / RITMO
				var j := (int((a * 4 + k * 0.5) * pulso * RITMO) + i) % total
				mezcla[j] += (sin(TAU * f * t) + 0.3 * sin(TAU * f * 3.0 * t) * exp(-t * 9.0)) * exp(-t * 3.2) * minf(1.0, t * 200.0) * 0.09
	return onda(total / RITMO, func(t: float) -> float: return mezcla[mini(total - 1, int(round(t * RITMO)))] * 0.8, true)

func _exit_tree() -> void:
	if hilo and hilo.is_started():
		hilo.wait_to_finish()
