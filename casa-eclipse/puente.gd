class_name Puente
extends Node
## Conversa con hablar.py, que queda abierto mientras dura la visita: una línea de JSON por mensaje, para allá y para acá.

signal llega(d: Dictionary)
var tubo: FileAccess
var pid := -1
var hilo: Thread

func abre() -> void:
	var ruta := OS.get_user_data_dir() + "/hablar.py"
	var f := FileAccess.open(ruta, FileAccess.WRITE)
	f.store_string(FileAccess.get_file_as_string("res://hablar.py"))
	f.close()
	var r := OS.execute_with_pipe("python3", PackedStringArray(["-u", ruta, OS.get_executable_path().get_base_dir()]))
	if r.is_empty():
		return
	tubo = r.stdio
	pid = r.pid
	hilo = Thread.new()
	hilo.start(_escucha)

func _escucha() -> void:
	while true:
		var l := tubo.get_line()
		if l == "":
			if tubo.get_error() != OK or not OS.is_process_running(pid):
				return
			continue
		var d = JSON.parse_string(l)
		if d is Dictionary:
			(func() -> void: llega.emit(d)).call_deferred()

func di(d: Dictionary) -> void:
	if tubo and OS.is_process_running(pid):
		tubo.store_line(JSON.stringify(d))
		tubo.flush()

func cierra() -> void:
	if not tubo:
		return
	di({"que": "sal"})
	var fin := Time.get_ticks_msec() + 2500      # apaga la IA y la voz que encendió
	while OS.is_process_running(pid) and Time.get_ticks_msec() < fin:
		OS.delay_msec(20)
	if OS.is_process_running(pid):
		OS.kill(pid)
	if hilo.is_started():
		hilo.wait_to_finish()
	tubo = null

func _exit_tree() -> void:
	cierra()
