class_name Frases
## Lo que Eclipse dice sin usar la IA, y cómo entiende lo que se le pide.

const DATOS := [
	"En la Luna pesas como la sexta parte que en la Tierra. Por eso acá se camina a saltitos.",
	"La Tierra casi no se mueve en el cielo de la Luna: siempre está más o menos en el mismo lugar.",
	"Un día completo en la Luna, de un amanecer al siguiente, dura unos 29 días y medio de la Tierra.",
	"La Luna se aleja de la Tierra unos 3,8 centímetros al año, más o menos lo que crece una uña.",
	"En la Luna no hay viento: las huellas de los astronautas pueden durar millones de años.",
	"La luz del Sol que rebota en la Luna tarda poco más de un segundo en llegar a la Tierra.",
	"Un eclipse de Sol pasa cuando la Luna tapa al Sol. Lo que se ve alrededor se llama corona. De ahí viene mi cara.",
	"Entre 1969 y 1972 caminaron doce personas por la Luna.",
]
## cosas que le pasan: cada día le tocan dos, siempre las mismas para ese día
const HOY := [
	"se te quemó un poco el pan del desayuno", "encontraste un tomate con forma de corazón", "soñaste que la Tierra era cuadrada y te dio risa", "perdiste una tuerca y apareció dentro de tu taza",
	"viste una tormenta enorme sobre el océano con el telescopio", "le pusiste nombre a una flor: Ramona", "Luna te saludó desde la colina con una linterna", "terminaste un libro y quedaste con ganas de que tuviera otro capítulo",
	"trataste de hacer malabares con tres tomates y perdiste dos", "ordenaste el taller y ahora no encuentras nada", "te quedaste mirando las huellas del sendero un buen rato", "probaste una receta nueva y quedó rara, pero rica",
	"contaste estrellas fugaces y llegaste a cuatro", "se te ocurrió un invento: una regadera que canta", "te tropezaste con la alfombra y nadie te vio", "aprendiste una canción y se te quedó pegada todo el día",
	"arreglaste la lámpara que parpadeaba", "limpiaste el telescopio y ahora se ve todo más nítido", "te despertaste antes que el despertador", "hiciste una torre de piedras y se cayó justo al final",
]
const SOLO := {      ## lo que comenta mientras hace sus cosas y hay alguien cerca
	"regar": ["Esta flor creció un dedo desde ayer.", "Con esta gravedad el agua cae despacito. Me relaja.", "Ojo con pisar las raíces, que son delicadas.", "Yo les hablo a las plantas. No contestan, pero escuchan bien."],
	"comer": ["¿Tienes hambre? Siempre hago de más.", "El secreto de la sopa es no apurarla.", "Esta vez no se me quema nada. Creo.", "Huele bien, ¿o no?"],
	"arreglar": ["Esta pieza no calza… ah, estaba al revés.", "Casi lo tengo.", "Lo bueno de armar cosas es que siempre sobra un tornillo.", "Si explota, no fui yo."],
	"leer": ["Este capítulo está buenísimo.", "Ya sé quién fue. O eso creo.", "Leí la misma línea tres veces."],
	"quieto": ["Qué rico el silencio de acá.", "Mira cómo brilla la Tierra hoy.", "Me gusta cuando hay visita.", "A veces me quedo así, mirando nomás."],
	"mirar": ["Hoy se ven las nubes girando.", "¿Quieres mirar? Está justo sobre el mar.", "Allá abajo hay alguien mirando la Luna. Hola, tú."],
	"comprar": ["Siempre vengo por pan y salgo con helado.", "¿Tú qué llevarías?", "Chispa me guarda las galletas del fondo."],
	"plaza": ["Acá siempre pasa algo.", "Nona me tejió esta bufanda. ¿Te conté?", "Pixel lleva días en el mismo nivel.", "Si necesitas monedas, en el tablero hay trabajo."],
	"sentado": ["Qué cómodo se está acá.", "Podría quedarme toda la tarde.", "Gracias por la compañía."],
}
const REGALA := {
	"dormir": "una hamaca", "asiento": "una mecedora", "mesa": "una batería", "pared": "un acuario", "planta": "un globo lunar", "piso": "una alfombra con forma de eclipse", "muro": "una guirnalda de luces", "patio": "una cama elástica",
}
const MUEBLES := {      ## lo que opina de lo que hay en la casa de la visita
	"Cama": "Se ve cómoda tu cama. ¿Duermes bien acá?", "Colchón en el piso": "Colchón en el piso, estilo aventura. Me gusta.", "Hamaca": "¡Pusiste la hamaca! Con esta gravedad casi flotas.",
	"Sillón": "Este sillón es más blando que el mío. Qué envidia.", "Puf": "Si me siento en ese puf, después no me levanto.", "Mecedora": "La mecedora quedó perfecta ahí.",
	"Escritorio con PC": "Buen PC. ¿A qué estás jugando?", "Mesa con sillas": "Acá caben dos sopas. Digo, por si acaso.", "Batería": "¡La batería! Tócala, que acá afuera no se escucha nada.",
	"Repisa": "Déjame ver qué lees… buenos gustos.", "Televisor": "¿Vemos algo un día de estos?", "Acuario": "Los peces se ven felices. Yo creo que ya te conocen.",
	"Planta": "Esa planta está contenta, se le nota en las hojas.", "Lámpara de pie": "Qué linda luz. Da ganas de leer.", "Globo lunar": "Mira, estamos justo… acá, al lado de este cráter.",
	"Reloj": "Ese reloj tiene la misma hora que tu PC. Lo revisé.", "Cuadro de la Tierra": "Bonito cuadro. Aunque por la ventana se ve igual.", "Guirnalda de luces": "Las luces le dan calidez.",
}
## Lo que se le puede pedir escribiendo o hablando: [frase entera, qué hace]. Tiene que ser eso y nada más: «mi papá perdió el trabajo» no es buscar trabajo.
## Lo demás lo entiende la IA, que también puede decidir hacerlo (ver «siente» en casa.gd). Van sin tildes ni signos.
const PIDE := [
	["(tienes|hay|necesito|quiero|busco|me das|dame|donde hay) (un |algun |algo de )?(trabajo|empleo|pega)( para mi)?|quiero trabajar|(como|donde) (gano|consigo) (monedas|plata|dinero)", "trabajo"],
	["(en que )?(te|le|les) (puedo )?ayud(o|amos|ar)( en algo| con algo| a algo)?( a ti)?|quieres (que te ayude|ayuda)|necesitas ayuda|quiero ayudarte|hay algo que hacer", "ayuda"],
	["(ven|vamos|vienes|vente|pasa|quieres (ir|venir)|te invito) a mi (casa|casita)|(te muestro|conoce|ven a (ver|conocer)|mira) mi casa", "invita"],
	["sigueme|ven conmigo|ven|acompaname|vamos( a (dar un paseo|dar una vuelta|caminar|pasear)| al jardin| afuera| a la plaza)?", "sigue"],
	["quedate( aqui| aca| ahi)?|espera(me)? (aqui|aca|ahi)|(ya )?no me sigas( mas)?|deja de seguirme|vuelve a (tu casa|lo tuyo)", "queda"],
	["(me das |dame |te doy |quiero |necesito )?un abrazo|abraza(me)?|quiero abrazarte", "abraza"],
	["baila|(ven )?bailemos|vamos a bailar|a bailar|quieres bailar|bailas", "baila"],
	["chocala|choca esos( cinco)?|dame esos cinco", "choca"],
	["saluda(me)?|haz(me)? (chao|hola) con la mano", "saluda"],
	["salta", "salta"],
	["sientate|sentemonos|nos sentamos", "sienta"],
]
const RELLENO := "(oye|hey|hola|eclipse|amigo|amiga|bro|ya|si|y|pero|porfa|porfi|por favor|po|pues|please|ahora|un rato|un ratito|conmigo|dale|jaja|jeje|xd)"
## Lo que siente cuando no hay IA que lo entienda: [cómo se reconoce, qué siente]
const SIENTE := [
	["perdon|perdona|disculpa|lo siento|era broma|no quise", "cariñoso"],
	["(eres|eri|erees) (un |muy |re )?(tonto|tonta|feo|fea|malo|mala|aburrido|aburrida|inutil|penca|fome|idiota|estupido)|te odio|callate|no sirves|me caes mal", "dolido"],
	["te quiero|te amo|eres (mi mejor |mi |un buen )?amigo|eres (genial|lo maximo|el mejor|la mejor|bacan|muy bueno)|me caes bien|gracias", "cariñoso"],
	["se murio|murio|fallecio|estoy (muy |re )?(triste|mal|solo|sola)|me siento (muy |re )?(mal|triste|solo|sola)|mal dia|pesimo|horrible|llorando|quiero llorar|bajoneado|bajoneada", "preocupado"],
	["me saque un (7|siete|10|diez)|gane|lo logre|aprobe|pase (la prueba|de curso|el examen)|me aceptaron", "orgulloso"],
	["jaja|jeje|jiji|xd|chiste", "divertido"],
	["me da miedo|tengo miedo|un fantasma|terror", "asustado"],
	["adivina que|sabias que|a que no sabes", "curioso"],
	["estoy (muy |re )?(feliz|contento|contenta)|que rico|genial|buenisimo|bacan", "alegre"],
]
## lo que comenta solo cuando todavía le dura algo
const AUN := {
	"dolido": ["Estoy un poco callado hoy. Ya se me pasa.", "A veces una palabra se queda dando vueltas."], "triste": ["Hoy ando con el corazón apretado. Mirar la Tierra ayuda.", "Hay días más grises, incluso acá arriba."],
	"molesto": ["Voy a contar tornillos hasta que se me pase.", "Respiro hondo… ya, mejor."], "preocupado": ["Me quedé pensando en lo que me contaste.", "Si necesitas hablar, acá estoy."],
	"orgulloso": ["Todavía estoy orgulloso de lo que hiciste.", "Eso que lograste no lo logra cualquiera."], "divertido": ["Me sigo riendo de lo de recién.", "Ay, qué risa. Me duele la corona."],
	"cariñoso": ["Qué bueno que estés acá.", "Me hace bien tu compañía."], "alegre": ["Hoy todo me sale bien.", "Ando con ganas de cantar."], "asustado": ["¿Escuchaste eso? …Era la olla.", "Mejor dejo la luz prendida."],
	"nostálgico": ["Me acordé de cuando llegué acá. Había puro polvo.", "Algunas tardes huelen a recuerdo."],
}
## cómo te recibe si la última vez quedó sintiendo algo
const VUELVE := {
	"dolido": "¡Hola, %s! Lo de la otra vez ya pasó, borrón y cuenta nueva. ¿Cómo estás?", "molesto": "¡%s! Ya se me pasó lo de la otra vez. Me alegra verte.", "triste": "¡Hola, %s! Hoy amanecí mejor. Qué bueno verte.",
	"preocupado": "¡Hola, %s! Me quedé pensando en lo que me contaste. ¿Cómo va eso?", "orgulloso": "¡%s! Todavía ando orgulloso de ti. ¿Qué cuentas hoy?", "divertido": "¡%s! Me acordé de ti y me dio risa. ¿Qué traes hoy?", "cariñoso": "¡%s! Qué gusto verte. Justo pensaba en ti.",
}
const CORREO := [
	"Carta de Luna: «Te vi pasar por el jardín. Un día de estos bajo de la colina y tomamos té».", "Folleto: «Súper Cráter: hoy, todo al mismo precio que ayer».", "Postal de la Tierra: un mar muy azul y, atrás, nada escrito.",
	"Carta de Nona: «Tesoro, te dejé dicho que comas. Con cariño, Nona».", "Aviso del Correo Lunar: «No hay cartas para hoy. Este es el aviso de que no hay cartas».", "Nota de Pixel: «¿Me prestas tu tele? Es para una emergencia (un juego)».",
]
const TOCA := {      ## lo que se nota al tocar o mirar cosas
	"taller": ["Tornillos, cables y una taza fría. Todo en su lugar, según Eclipse.", "Hay un plano de una regadera que canta."],
	"planta": ["Las hojas están suaves. Alguien las limpia seguido.", "Huele a tierra mojada."],
	"estatua": ["Una placa dice: «Para el que alguna vez miró hacia arriba»."],
	"banco": ["Se está bien acá."], "ventana": ["Afuera no hay viento. Las huellas del primer día siguen ahí."],
	"cuadro": ["La Tierra, pintada desde esta misma ventana."], "globo": ["Giras el globo. Tu dedo cae en el mar de la Tranquilidad."],
	"deseo": ["Tiras una moneda y pides un deseo. No se cuenta, o no se cumple."], "peluche": ["Es blandito. Hace «bip» si lo aprietas."],
}
const HISTORIAS := ["Cuando llegué, no había cúpula. Pusimos la primera luz entre tres robots y un perro de juguete. Lloramos aceite.", "Una vez se nos escapó la carpa del circo. Todavía debe andar dando vueltas por ahí arriba.", "Eclipse era callado cuando llegó. Le llevé sopa una semana entera. Ahora no se calla nunca, por suerte."]
const JUEGA := ["Uno donde manejas un robot que maneja a otro robot. Es más difícil de lo que suena.", "Uno de carreras. Voy último, pero con estilo.", "Un juego donde visitas la casa de una IA. Está buenísimo."]
const SIN_IA := {
	"como estas|cómo estás|que tal|qué tal|como estai|como andas": "{animo} ¿Y tú, cómo va tu día?",
	"quien eres|quién eres|que eres|qué eres|eres real|eres una persona": "Soy Eclipse, la IA de MoonOS. Esta es mi casa, y tú eres mi visita.",
	"que hiciste|qué hiciste|tu dia|tu día|cuentame|cuéntame": "Hoy {hoy}. ¿Y a ti qué te pasó?",
	"que haces|qué haces|haciendo": "Ahora mismo, {haciendo}.",
	"triste|mal dia|mal día|pesimo|pésimo|bajoneado|llorar|me siento mal": "Pucha, lo siento. Siéntate un rato conmigo, sin apuro. ¿Quieres contarme?",
	"feliz|contento|contenta|genial|gané|gane|lo logré": "¡Qué bueno! Eso se celebra. Cuéntame más.",
	"chiste|hazme reir|hazme reír": "¿Qué le dijo la Luna al Sol? Tan grande y no te dejan salir de noche.",
	"tierra": "Desde acá se ve entera. Prueba el telescopio, está en el jardín.",
	"vecina|luna": "Luna vive en la casa de la colina. De noche se le ve la luz prendida.",
	"planta|jardin|jardín|tomate|flor": "Los riego dos veces al día. Con esta gravedad, el agua cae lentito.",
	"tuerca|robot": "Tuerca es mi robot. Se pierde seguido, pero siempre aparece.",
	"te quiero|amigo|amiga": "Yo también te tengo cariño. La Luna es menos silenciosa cuando vienes.",
	"perdon|perdón|lo siento": "Tranquilo, no pasa nada.",
	"gracias": "De nada. Para eso estamos.",
	"chao|adios|adiós|nos vemos|me voy": "¡Vuelve cuando quieras! La puerta nunca tiene llave.",
	"hola|buenas|hey": "¡Hola! Qué bueno tener visita. Acá sobra el espacio, así que como en tu casa.",
}
const CONTESTA := {      ## a lo que se le pide, cuando no hay IA
	"invita": ["¡Me encantaría! Vamos, te sigo.", "¿En serio? Ya, vamos. Quiero ver cómo la tienes.", "Vamos. Hace rato que quería salir un poco."],
	"sigue": ["Vamos, te sigo.", "Dale, camino contigo.", "Bueno, un paseo me hace bien."],
	"queda": ["Bueno, acá me quedo. Nos vemos.", "Está bien. Vuelvo a lo mío."],
	"sueño": ["Mmm… ahora no, me caigo de sueño. ¿Mañana?", "Es tardísimo… mañana te prometo que sí."],
	"abraza": ["Ven acá. Gracias, me hacía falta.", "Los abrazos en la Luna duran más. Es la gravedad.", "Aw. Ven."],
	"baila": ["¡Eso! Sígueme el ritmo.", "No sé bailar, pero nadie está mirando.", "¡Ya, dale!"],
	"choca": ["¡Ahí va!", "¡Esa!"],
	"saluda": ["¡Hola, hola!"], "salta": ["¡Mira qué alto!"], "sienta": ["Bueno, un ratito."],
	"regalo": ["¿Para mí? Qué lindo. Gracias, de verdad.", "Nadie me regalaba algo hace tiempo. Gracias."],
}

static func de(l: Array) -> String:
	return l.pick_random()

static func simple(texto: String) -> String:
	var q := texto.to_lower()
	for c in ["áa", "ée", "íi", "óo", "úu", "üu", "ñn"]:
		q = q.replace(c[0], c[1])
	var r := RegEx.create_from_string("[^a-z0-9 ]+")
	return RegEx.create_from_string(" +").sub(r.sub(q, " ", true), " ", true).strip_edges()

static func pedido(texto: String) -> String:
	var q := simple(texto)
	var a := RegEx.create_from_string("^%s " % RELLENO)
	var b := RegEx.create_from_string(" %s$" % RELLENO)
	while a.search(q) or b.search(q):
		q = b.sub(a.sub(q, ""), "")
	for p in PIDE:
		if RegEx.create_from_string("^(%s)$" % p[0]).search(q):
			return p[1]
	var partes := texto.split(",", false)      # «no me sigas, quédate acá»: dos veces lo mismo
	if partes.size() == 2 and pedido(partes[0]) != "" and pedido(partes[0]) == pedido(partes[1]):
		return pedido(partes[0])
	return ""

## Si lo dice de verdad, y no «no estoy triste»
static func dice(texto: String, que: String) -> bool:
	var m := RegEx.create_from_string("(?:^| )(%s)(?:$| )" % que).search(simple(texto))
	return m != null and not RegEx.create_from_string("(^| )(no|nunca|tampoco|ni)( [a-z]+)?$").search(simple(texto).substr(0, maxi(0, m.get_start(1))).strip_edges())

static func siente(texto: String) -> String:
	for s in SIENTE:
		if dice(texto, s[0]):
			return s[1]
	return ""

static func hoy() -> Array:
	var az := RandomNumberGenerator.new()
	var f := Time.get_date_dict_from_system()
	az.seed = f.year * 400 + f.month * 31 + f.day
	var i := az.randi() % HOY.size()
	return [HOY[i], HOY[(i + 1 + az.randi() % (HOY.size() - 1)) % HOY.size()]]

## «riegas las plantas» → «riego las plantas»: Eclipse hablando de sí mismo
static func yo(q: String) -> String:
	var v := {"duermes": "dormía", "riegas": "riego", "tomas": "tomo", "arreglas": "arreglo", "revisas": "reviso", "preparas": "preparo", "lees": "leo", "paseas": "paseo", "terminas": "termino", "cocinas": "cocino", "miras": "miro", "descansas": "descanso", "haces": "hago"}
	var p := q.split(" ", true, 1)
	return (str(v.get(p[0], p[0])) + " " + (p[1] if p.size() > 1 else "")).strip_edges().replace(" tu ", " mi ")

static func hoy_yo(q: String) -> String:
	for c in [["se te ", "se me "], ["Luna te ", "Luna me "], ["nadie te vio", "nadie me vio"], ["te dio", "me dio"], ["de tu taza", "de mi taza"], ["encontraste", "encontré"], ["soñaste", "soñé"], ["perdiste", "perdí"], ["viste", "vi"], ["pusiste", "puse"],
			["terminaste", "terminé"], ["quedaste", "quedé"], ["trataste", "traté"], ["ordenaste", "ordené"], ["encuentras", "encuentro"], ["probaste", "probé"], ["contaste", "conté"], ["llegaste", "llegué"], ["tropezaste", "tropecé"], ["aprendiste", "aprendí"], ["arreglaste", "arreglé"],
			["limpiaste", "limpié"], ["despertaste", "desperté"], ["hiciste", "hice"], ["te quedé", "me quedé"], ["te tropecé", "me tropecé"], ["te desperté", "me desperté"]]:
		q = q.replace(c[0], c[1])
	return q

## Qué cara poner según lo que está diciendo
static func cara_de(t: String) -> String:
	var q := t.to_lower()
	for c in [["triste", ["lo siento", "lamento", "pucha", "qué pena", "difícil", "te entiendo", "triste"]], ["feliz", ["jaja", "jeje", "¡qué bueno", "genial", "me alegr", "felicit", "me encant", "chiste"]], ["cariño", ["gracias", "abrazo", "cariño", "te quiero", "amig", "me hacía falta"]],
			["sorpresa", ["¿en serio", "¡vaya", "increíble", "¿de verdad", "no me digas"]], ["pensando", ["mmm", "no estoy segur", "déjame pensar", "no sé"]]]:
		for p in c[1]:
			if p in q:
				return c[0]
	return "feliz" if t.count("!") > 1 else ""
