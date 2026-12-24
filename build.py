"""Genera index.html (español) y en/index.html (inglés) desde plantilla.html.

Uso:  python build.py
Los textos de cada idioma, las actividades y el punto de encuentro están abajo.
Para cambiar una frase o un dato se cambia aquí y se vuelve a ejecutar.
"""
import datetime
import html as H
import json
import pathlib
import re
from urllib.parse import quote

from PIL import Image

RAIZ = pathlib.Path(__file__).parent
PLANTILLA = (RAIZ / "plantilla.html").read_text(encoding="utf-8")

# ---------------------------------------------------------------- DATOS QUE SE CAMBIAN AQUÍ
WHATSAPP = "34653658779"          # número de WhatsApp de Salty Boat (con prefijo, sin +)
WHATSAPP_VISIBLE = "+34 653 658 779"

TEMPORADA = ("2027-03-15", "2027-10-15")   # primer y último día que se puede reservar
MAX_PERSONAS = 11                 # máximo de personas a bordo

# Punto de encuentro: Astilleros Cabanellas, Muelle Nuevo s/n, Port de Pollença
LUGAR_LAT, LUGAR_LON = 39.90382, 3.08397
LUGAR_MAPS = "Astilleros Cabanellas, Port de Pollença"   # lo que se busca en Google Maps al pulsar «Cómo llegar»

# Los precios y los horarios no se muestran por ahora: el precio es «a consultar».
# Últimos que hubo en la web (dic 2026), por si vuelven: delfines 700 €; mañana, mediodía y tarde 400 € hasta
# 7 personas y +50 € por persona extra; sunset 650 €. Horarios: 06–09, 09:30–12:30, 13–16, 16:30–19:30.

# id y foto de cada actividad
ACTIVIDADES = [
    dict(id="delfines", foto="delfin"),
    dict(id="manana", foto="cap-formentor"),
    dict(id="mediodia", foto="formentor-aereo"),
    dict(id="tarde", foto="sant-vicenc"),
    dict(id="sunset", foto="sunset"),
]

# icono de cada tarjeta (dibujo de línea, 24x24)
ICONOS = {
    "delfines": '<path d="M8.5 14c.6-4.6 3.6-8 8-9-1.2 3-1.2 6 .3 9"/><path d="M2 15c1.7 0 1.7 1.4 3.3 1.4S7 15 8.7 15s1.6 1.4 3.3 1.4 1.7-1.4 3.3-1.4 1.7 1.4 3.4 1.4S20.300 15 22 15"/><path d="M5 19.500c1.200 0 1.200 1 2.300 1s1.200-1 2.400-1 1.100 1 2.300 1 1.200-1 2.300-1 1.200 1 2.400 1 1.100-1 2.300-1"/>',
    "manana": '<path d="M2 18h20"/><path d="M6.500 18a5.500 5.500 0 0 1 11 0"/><path d="M12 4v4"/><path d="M9.500 6.500 12 4l2.500 2.500"/><path d="m4.200 10.200 1.500 1.500M19.800 10.200l-1.500 1.500"/><path d="M7 21.500h10"/>',
    "mediodia": '<circle cx="12" cy="12" r="4.200"/><path d="M12 2.500v2.500M12 19v2.500M2.500 12H5M19 12h2.500M5.300 5.300 7 7M17 17l1.700 1.700M18.700 5.300 17 7M7 17l-1.700 1.700"/>',
    "tarde": '<path d="M12 3v12"/><path d="M12 4.500 19 15h-7z"/><path d="M12 7 6.500 15H12"/><path d="M4 17.500h16l-2 3.500H6z"/>',
    "sunset": '<path d="M2 14h20"/><path d="M6.500 14a5.500 5.500 0 0 1 11 0"/><path d="M12 3v3M4.600 6.600l1.800 1.800M19.400 6.600l-1.800 1.800"/><path d="M6 17.500h12M9 21h6"/>',
}

# destinos: id, duración (clave de texto) y fotos (archivo, texto alternativo ES, EN). Con más de una foto salen flechas.
DESTINOS = [
    dict(id="figuera", dur="dia", fotos=[
        ("cala-figuera", "Cala Figuera, entre acantilados, con agua turquesa", "Cala Figuera between cliffs, with turquoise water"),
        ("cala-figuera-2", "Cala Figuera vista desde arriba", "Cala Figuera seen from above"),
        ("cala-figuera-3", "Orilla de Cala Figuera con una barca varada", "The shore of Cala Figuera with a small boat ashore")]),
    dict(id="murta", dur="dia", fotos=[
        ("cala-murta", "Cala Murta, rodeada de pinos", "Cala Murta, surrounded by pine trees"),
        ("cala-murta-2", "Entrada de Cala Murta desde la orilla", "The mouth of Cala Murta from the shore")]),
    dict(id="formentor", dur="h3", fotos=[
        ("playa-formentor", "Playa de Formentor desde el aire, con una persona en paddle surf", "Formentor beach from the air, with a paddle boarder"),
        ("playa-formentor-2", "Playa de Formentor, con arena clara y pinos", "Formentor beach, with pale sand and pine trees"),
        ("playa-formentor-3", "Orilla de la playa de Formentor y la bahía al fondo", "The shore of Formentor beach with the bay beyond")]),
    dict(id="calo", dur="h23", fotos=[
        ("formentor-aereo", "Costa de Formentor vista desde arriba, con veleros fondeados", "Formentor coast from above, with anchored sailboats")]),
    dict(id="fortaleza", dur="h23", fotos=[
        ("fortaleza-aerea", "La Fortaleza desde el aire, sobre la Punta de l'Avançada", "La Fortaleza from the air, on Punta de l'Avançada"),
        ("fortaleza", "La Punta de l'Avançada y la bahía de Pollença desde la montaña", "Punta de l'Avançada and Pollença bay from the hills"),
        ("fortaleza-2", "La Fortaleza vista desde la playa", "La Fortaleza seen from the beach")]),
]

# fotos del barco (las que se pasan con las flechas): archivo, texto alternativo ES, EN
BARCO = [
    ("barco-cenital", "Vista aérea del barco: solárium y zona de sombra", "Aerial view of the boat: sun deck and shaded area"),
    ("barco-lateral", "El barco fondeado, con toldo y tablas de paddle surf", "The boat at anchor, with an awning and paddle boards"),
    ("cubierta", "Solárium del barco con colchonetas y remos", "The boat's sun deck with cushions and paddles"),
    ("cala", "Vista aérea del barco fondeado en una cala de aguas turquesa", "Aerial view of the boat anchored in a turquoise cove"),
]

ES = dict(
    lang="es", locale="es_ES", url="https://www.saltyboat.es/", base="", home="./",
    href_es="./", href_en="en/", cur_es='aria-current="true"', cur_en="",
    title="Salty Boat · Excursiones privadas en barco · Port de Pollença, Mallorca",
    desc="Salty Boat: excursiones privadas en barco desde Port de Pollença, Mallorca. Delfines, mañana, mediodía, tarde y atardecer. Reserva por WhatsApp.",
    nav_label="Principal", nav_exp="Experiencias", nav_boat="El barco", nav_dest="Destinos", nav_calc="Reserva", nav_donde="Dónde estamos",
    book="Reservar", book_wa="Reservar por WhatsApp",
    kicker="Port de Pollença · Mallorca", tag="El mar, a tu manera.", see="Ver experiencias",
    alt_cala="Vista aérea del barco fondeado en una cala de aguas turquesa",
    boat_k="El barco", boat_h="Espacio para disfrutar del agua",
    boat_p="Un barco de 12,3 metros pensado para pasar el día en el mar: solárium con colchonetas, zona de sombra, tablas de paddle surf y gafas de snorkel full face. Bebidas incluidas. Solo para tu grupo, hasta 11 personas.",
    eslora="12,3 m", boat_badge="Port de Pollença", d1="Eslora", d2h="11", d2="Personas como máximo", d3h="Snorkel", d3="Gafas full face", d4h="Paddle surf", d4="Tablas a bordo",
    boat_btn="Preguntar por WhatsApp", msg_barco="Hola, quiero información sobre el barco de Salty Boat.",
    ant="Foto anterior", sig="Foto siguiente", foto_l="Foto {i}",
    exp_k="Experiencias", exp_h="Elige tu plan",
    exp_p="Cinco salidas distintas, de la primera luz del día al atardecer. Precio a consultar.",
    dest_k="Destinos", dest_h="Calas y rincones del norte",
    dest_p="Algunos de los sitios a los que vamos desde Port de Pollença. La ruta se adapta al mar y al viento del día.",
    dur_dia="Día completo", dur_h3="3 h", dur_h23="2 h o 3 h", preguntar="Preguntar",
    msg_dest="Hola, me interesa la salida a {dest} ({dur}). ¿Qué disponibilidad y qué precio tiene?",
    otro_h="¿Otra cala en mente?", otro_p="Cuéntanos qué te apetece y lo preparamos contigo.", otro_btn="Escribir por WhatsApp",
    destinos={
        "figuera": dict(nombre="Cala <b>Figuera</b>", plano="Cala Figuera", puntos=["Cala entre acantilados, cerca del Cap de Formentor", "Agua turquesa y fondo de roca para hacer snorkel"]),
        "murta": dict(nombre="Cala Murta y <b>Cala en Gossalba</b>", plano="Cala Murta y Cala en Gossalba", puntos=["Dos calas tranquilas en la península de Formentor", "Rodeadas de pinos y resguardadas dentro de la bahía"]),
        "formentor": dict(nombre="Playa de <b>Formentor</b>", plano="Formentor", puntos=["Arena clara y pinos hasta la orilla", "Agua transparente y poco profunda para bañarse y remar"]),
        "calo": dict(nombre="El <b>Caló</b>", plano="El Caló", puntos=["Cala pequeña en la costa de Formentor", "Una salida corta para bañarse sin prisas"]),
        "fortaleza": dict(nombre="La <b>Fortaleza</b>", plano="La Fortaleza", puntos=["Antigua fortaleza sobre la Punta de l'Avançada", "Muy cerca de Port de Pollença, para una salida corta"]),
    },
    etq_dias="Días", etq_precio="Precio", a_consultar="A consultar", reservar_act="Reservar esta salida", elegir_fecha="Elegir fecha",
    calc_k="Reserva", calc_h="Elige el día y te respondemos",
    calc_p="Escoge la actividad, el día y cuántos sois. Te llevamos a WhatsApp con el mensaje ya escrito.",
    calc_act="Actividad", calc_fecha="Fecha", calc_pers="Personas", calc_btn="Reservar por WhatsApp",
    precio_nota="Precio a consultar: te lo decimos por WhatsApp.",
    mes_ant="Mes anterior", mes_sig="Mes siguiente", temporada="Temporada 2027: del 15 de marzo al 15 de octubre.",
    max_txt="Máximo {m} personas a bordo", menos_l="Una persona menos", mas_l="Una persona más",
    donde_k="Dónde encontrarnos", donde_h="Port de Pollença",
    donde_p="Salimos del muelle de los barcos de alquiler de Port de Pollença. Al reservar te confirmamos por WhatsApp el punto exacto y la hora.",
    donde_ref="Astilleros Cabanellas", donde_dir="Muelle Nuevo, s/n · 07470 Port de Pollença, Mallorca",
    donde_btn="Cómo llegar", contact_btn="Escribir por WhatsApp", mapa_t="Mapa del punto de encuentro en Port de Pollença",
    creditos="Fotos de Mallorca: Dronepicr (CC BY 3.0), Miquiring (CC BY-SA 4.0), originalpickaxe (CC BY 3.0), Thomas Tolkien (CC BY 2.0), Matthias Süßen (CC BY-SA 4.0), Antoni Sureda (CC BY-SA 3.0), Sergei Gussev (CC BY 2.0), Foto Fitti y trolvag (CC BY-SA 3.0), vía Wikimedia Commons. Mapa: © colaboradores de OpenStreetMap.",
    saltar="Saltar al contenido", menu_l="Menú",
    pie_txt="Excursiones privadas en barco desde Port de Pollença, en el norte de Mallorca.",
    wa_label="WhatsApp",
    actividades={
        "delfines": dict(
            nombre="Delfines", dias="Lunes y jueves", resumen="Salida muy temprana para buscar delfines en el mar.",
            lead="Madrugamos para salir cuando el mar suele estar en calma y buscar delfines frente a la costa norte de Mallorca.",
            texto="Si aparecen, los observamos con respeto y a distancia, sin perseguirlos. Es fauna salvaje: depende de la temporada y de la suerte, y no se puede garantizar verlos. Con o sin delfines, es un buen plan para ver amanecer sobre el mar.",
            alt="Dos delfines saltando sobre el mar",
        ),
        "manana": dict(
            nombre="Mañana", dias="De lunes a domingo", resumen="Navegar por la costa y bañarse con la luz suave del día.",
            lead="Una salida de mañana para recorrer la costa norte, buscar una cala tranquila y bañarse sin prisas.",
            texto="Navegamos con la luz suave del día, paramos donde el mar invita al baño y disfrutamos del barco: solárium, sombra, tablas de paddle surf y gafas de snorkel.",
            alt="Costa azul del Cap de Formentor",
        ),
        "mediodia": dict(
            nombre="Mediodía", dias="De lunes a domingo", resumen="Las horas de más sol: fondear en una cala y tirarse al agua.",
            lead="Las horas centrales del día: el momento de fondear en una cala y tirarse al agua.",
            texto="Navegamos por la costa norte, paramos a bañarnos donde el mar invite y disfrutamos del barco: solárium, sombra, tablas de paddle surf y gafas de snorkel.",
            alt="Costa de Formentor vista desde arriba, con veleros fondeados",
        ),
        "tarde": dict(
            nombre="Tarde", dias="De lunes a domingo", resumen="Una tarde para navegar, bañarse y relajarse a bordo.",
            lead="Una salida para navegar con la luz más cálida del día.",
            texto="Tiempo para bañarse, tomar el sol, probar el paddle surf y descubrir rincones de la costa norte de Mallorca que solo se ven desde el mar.",
            alt="Cala Sant Vicenç, entre acantilados",
        ),
        "sunset": dict(
            nombre="Sunset", dias="Mediante consulta", resumen="Navegar al final del día, con la luz dorada sobre la costa.",
            lead="Navegar al final del día, con luz dorada sobre la costa y el mar en calma.",
            texto="Ideal para parejas, amigos o una ocasión especial. La hora de salida cambia con la puesta de sol: te la confirmamos por WhatsApp para la fecha que elijas.",
            alt="Puesta de sol sobre el mar en Mallorca",
        ),
    },
    msg_info="Hola, quiero información sobre las excursiones en barco de Salty Boat.",
    msg_act="Hola, quiero reservar la salida «{act}». ¿Qué disponibilidad y qué precio tiene?",
    msg_calc="Hola, quiero reservar la salida «{act}» el {fecha} para {gente}. ¿Está disponible y qué precio tiene?",
    pers1="persona", persN="personas",
    js=dict(sel_fecha="Elige un día en el calendario.", solo_dias="Los delfines salen los lunes y los jueves: elige uno en el calendario."),
)

EN = dict(
    lang="en", locale="en_GB", url="https://www.saltyboat.es/en/", base="../", home="./",
    href_es="../", href_en="./", cur_es="", cur_en='aria-current="true"',
    title="Salty Boat · Private boat trips · Port de Pollença, Mallorca",
    desc="Salty Boat: private boat trips from Port de Pollença, Mallorca. Dolphins, morning, midday, afternoon and sunset. Book via WhatsApp.",
    nav_label="Main", nav_exp="Experiences", nav_boat="The boat", nav_dest="Destinations", nav_calc="Book", nav_donde="Find us",
    book="Book now", book_wa="Book via WhatsApp",
    kicker="Port de Pollença · Mallorca", tag="The sea, your way.", see="See experiences",
    alt_cala="Aerial view of the boat anchored in a turquoise cove",
    boat_k="The boat", boat_h="Space to enjoy the water",
    boat_p="A 12.3-metre boat made for a day at sea: sun deck with cushions, shaded area, paddle boards and full-face snorkel masks. Drinks included. Just for your group, up to 11 guests.",
    eslora="12.3 m", boat_badge="Port de Pollença", d1="Length", d2h="11", d2="Guests maximum", d3h="Snorkel", d3="Full-face masks", d4h="Paddle boards", d4="On board",
    boat_btn="Ask on WhatsApp", msg_barco="Hi, I would like information about the Salty Boat boat.",
    ant="Previous photo", sig="Next photo", foto_l="Photo {i}",
    exp_k="Experiences", exp_h="Choose your plan",
    exp_p="Five different trips, from first light to sunset. Price on request.",
    dest_k="Destinations", dest_h="Coves and corners of the north",
    dest_p="Some of the places we go to from Port de Pollença. The route adapts to the sea and the wind on the day.",
    dur_dia="Full day", dur_h3="3 h", dur_h23="2 h or 3 h", preguntar="Ask",
    msg_dest="Hi, I am interested in the trip to {dest} ({dur}). What availability and price do you have?",
    otro_h="Another cove in mind?", otro_p="Tell us what you fancy and we will plan it with you.", otro_btn="Message us on WhatsApp",
    destinos={
        "figuera": dict(nombre="Cala <b>Figuera</b>", plano="Cala Figuera", puntos=["A cove between cliffs, near Cap de Formentor", "Turquoise water and a rocky seabed for snorkelling"]),
        "murta": dict(nombre="Cala Murta &amp; <b>Cala en Gossalba</b>", plano="Cala Murta and Cala en Gossalba", puntos=["Two quiet coves on the Formentor peninsula", "Ringed by pines and sheltered inside the bay"]),
        "formentor": dict(nombre="<b>Formentor</b> beach", plano="Formentor", puntos=["Pale sand and pines down to the shore", "Clear, shallow water for swimming and paddling"]),
        "calo": dict(nombre="El <b>Caló</b>", plano="El Caló", puntos=["A small cove on the Formentor coast", "A short trip for an unhurried swim"]),
        "fortaleza": dict(nombre="La <b>Fortaleza</b>", plano="La Fortaleza", puntos=["An old fortress on Punta de l'Avançada", "Very close to Port de Pollença, for a short trip"]),
    },
    etq_dias="Days", etq_precio="Price", a_consultar="On request", reservar_act="Book this trip", elegir_fecha="Choose a date",
    calc_k="Book", calc_h="Pick the day and we will reply",
    calc_p="Pick the activity, the day and how many of you there are. We take you to WhatsApp with the message already written.",
    calc_act="Activity", calc_fecha="Date", calc_pers="Guests", calc_btn="Book via WhatsApp",
    precio_nota="Price on request: we will tell you on WhatsApp.",
    mes_ant="Previous month", mes_sig="Next month", temporada="2027 season: 15 March to 15 October.",
    max_txt="Maximum {m} guests on board", menos_l="One guest fewer", mas_l="One more guest",
    donde_k="Where to find us", donde_h="Port de Pollença",
    donde_p="We leave from the rental boats' pier in Port de Pollença. When you book, we confirm the exact spot and time on WhatsApp.",
    donde_ref="Astilleros Cabanellas", donde_dir="Muelle Nuevo, s/n · 07470 Port de Pollença, Mallorca",
    donde_btn="Get directions", contact_btn="Message us on WhatsApp", mapa_t="Map of the meeting point in Port de Pollença",
    creditos="Photos of Mallorca: Dronepicr (CC BY 3.0), Miquiring (CC BY-SA 4.0), originalpickaxe (CC BY 3.0), Thomas Tolkien (CC BY 2.0), Matthias Süßen (CC BY-SA 4.0), Antoni Sureda (CC BY-SA 3.0), Sergei Gussev (CC BY 2.0), Foto Fitti and trolvag (CC BY-SA 3.0), via Wikimedia Commons. Map: © OpenStreetMap contributors.",
    saltar="Skip to content", menu_l="Menu",
    pie_txt="Private boat trips from Port de Pollença, in the north of Mallorca.",
    wa_label="WhatsApp",
    actividades={
        "delfines": dict(
            nombre="Dolphins", dias="Mondays and Thursdays", resumen="A very early trip to look for dolphins at sea.",
            lead="We set off early, when the sea is usually calm, to look for dolphins off the north coast of Mallorca.",
            texto="If they appear, we watch them respectfully and from a distance, never chasing them. They are wild animals: it depends on the season and on luck, and sightings cannot be guaranteed. With or without dolphins, it is a lovely way to watch the sunrise over the sea.",
            alt="Two dolphins leaping over the sea",
        ),
        "manana": dict(
            nombre="Morning", dias="Monday to Sunday", resumen="Cruise the coast and swim in the soft morning light.",
            lead="A morning trip along the north coast, finding a quiet cove and swimming without hurry.",
            texto="We sail in the soft light of the day, stop where the sea invites a swim and enjoy the boat: sun deck, shade, paddle boards and snorkel masks.",
            alt="Blue coastline of Cap de Formentor",
        ),
        "mediodia": dict(
            nombre="Midday", dias="Monday to Sunday", resumen="The sunniest hours: anchor in a cove and jump in.",
            lead="The middle of the day: the moment to anchor in a cove and jump into the water.",
            texto="We cruise the north coast, stop to swim wherever the sea invites us and enjoy the boat: sun deck, shade, paddle boards and snorkel masks.",
            alt="Formentor coast from above, with anchored sailboats",
        ),
        "tarde": dict(
            nombre="Afternoon", dias="Monday to Sunday", resumen="An afternoon to cruise, swim and unwind on board.",
            lead="A trip in the warmest light of the day.",
            texto="Time to swim, sunbathe, try paddle boarding and discover corners of Mallorca's north coast that you only see from the sea.",
            alt="Cala Sant Vicenç between cliffs",
        ),
        "sunset": dict(
            nombre="Sunset", dias="On request", resumen="Sail at the end of the day, in golden light over the coast.",
            lead="Sail at the end of the day, with golden light over the coast and a calm sea.",
            texto="Ideal for couples, friends or a special occasion. The departure time changes with the sunset: we confirm it on WhatsApp for the date you choose.",
            alt="Sun setting over the sea in Mallorca",
        ),
    },
    msg_info="Hi, I would like information about Salty Boat's boat trips.",
    msg_act="Hi, I would like to book the \"{act}\" trip. What availability and price do you have?",
    msg_calc="Hi, I would like to book the \"{act}\" trip on {fecha} for {gente}. Is it available, and what is the price?",
    pers1="guest", persN="guests",
    js=dict(sel_fecha="Choose a day on the calendar.", solo_dias="Dolphin trips run on Mondays and Thursdays: pick one on the calendar."),
)


# ---------------------------------------------------------------- piezas de HTML
ANCHOS = (480, 800, 1200, 1600)   # versiones de cada foto, para no mandar al móvil la foto grande
T_100 = "100vw"
T_MEDIA = "(max-width:860px) 90vw, 530px"
T_CARD = "(max-width:700px) 90vw, 440px"


def wa(texto):
    return "https://wa.me/%s?text=%s" % (WHATSAPP, quote(texto, safe=""))


_fotos = {}
def foto(nombre):
    """Tamaño original y anchos disponibles; crea las versiones WebP que falten en img/r/."""
    if nombre in _fotos:
        return _fotos[nombre]
    origen = RAIZ / "img" / (nombre + ".jpg")
    (RAIZ / "img" / "r").mkdir(exist_ok=True)
    with Image.open(origen) as im:
        im = im.convert("RGB")
        w, h = im.size
        anchos = [a for a in ANCHOS if a <= w]
        for a in anchos:
            dest = RAIZ / "img" / "r" / ("%s-%d.webp" % (nombre, a))
            if not dest.exists() or dest.stat().st_mtime < origen.stat().st_mtime:
                im.resize((a, round(h * a / w)), Image.LANCZOS).save(dest, "WEBP", quality=78, method=6)
    _fotos[nombre] = (w, h, anchos)
    return _fotos[nombre]


def srcset(nombre, base):
    return ", ".join("%simg/r/%s-%d.webp %dw" % (base, nombre, a, a) for a in foto(nombre)[2])


def img(nombre, alt, base, tam, lazy=True, extra=""):
    w, h, _ = foto(nombre)
    return '<img src="%simg/%s.jpg" srcset="%s" sizes="%s" width="%d" height="%d" alt="%s"%s%s>' % (
        base, nombre, srcset(nombre, base), tam, w, h, H.escape(alt, quote=True),
        ' loading="lazy" decoding="async"' if lazy else "", extra)


def piezas(t):
    base = t["base"]
    acts = t["actividades"]
    es = t["lang"] == "es"
    tarjetas, opciones, ofertas = [], [], []
    for i, a in enumerate(ACTIVIDADES, 1):
        x = acts[a["id"]]
        tarjetas.append(
            '<article class="plan" id="%s"><div class="plan-foto">%s<span class="etq">%s</span></div><div class="plan-txt"><h3>%s</h3><p>%s</p>'
            '<a class="btn s" href="#reserva" data-pick="%s">%s</a></div></article>'
            % (a["id"], img(a["foto"], x["alt"], base, T_CARD), x["dias"], x["nombre"], x["lead"], a["id"], t["book"]))
        opciones.append('<label><input type="radio" name="act" value="%s"%s><span class="o">%s</span></label>'
                        % (a["id"], " checked" if i == 1 else "", x["nombre"]))
        ofertas.append({"@type": "Offer", "name": x["nombre"], "description": x["resumen"], "url": t["url"] + "#" + a["id"]})

    def pase(lista, tam, primera_ya):
        """Fotos que se pasan con flechas; con una sola foto no salen flechas ni puntos."""
        fotos, puntos = [], []
        for n, (f, alt_es, alt_en) in enumerate(lista):
            fotos.append(img(f, alt_es if es else alt_en, base, tam, lazy=not (primera_ya and n == 0), extra=' class="gal-img%s"' % (" on" if n == 0 else "")))
            puntos.append('<button type="button" class="gal-dot%s" aria-label="%s" aria-current="%s"></button>'
                          % (" on" if n == 0 else "", t["foto_l"].format(i=n + 1), "true" if n == 0 else "false"))
        if len(lista) < 2:
            return "".join(fotos)
        return ("".join(fotos) + '<button class="gal-btn gal-prev" type="button" aria-label="%s">‹</button>'
                '<button class="gal-btn gal-next" type="button" aria-label="%s">›</button><div class="gal-dots">%s</div>' % (t["ant"], t["sig"], "".join(puntos)))

    dests = []
    for d in DESTINOS:
        x = t["destinos"][d["id"]]
        dur = t["dur_" + d["dur"]]
        dests.append(
            '<article class="dest"><div class="gal" tabindex="0" role="group" aria-label="%s">%s<span class="etq">%s</span></div><div class="dest-txt"><h3>%s</h3><ul>%s</ul>'
            '<a class="mas" href="%s" target="_blank" rel="noopener">%s <span aria-hidden="true">→</span></a></div></article>'
            % (H.escape(x["plano"], quote=True), pase(d["fotos"], T_CARD, False), dur, x["nombre"], "".join("<li>%s</li>" % p for p in x["puntos"]),
               wa(t["msg_dest"].format(dest=x["plano"], dur=dur)), t["preguntar"]))
    dests.append('<article class="dest otro"><h3>%s</h3><p>%s</p><a class="btn s" href="%s" target="_blank" rel="noopener">%s</a></article>'
                 % (t["otro_h"], t["otro_p"], wa(t["msg_info"]), t["otro_btn"]))
    cfg = dict(
        wa=WHATSAPP, lang=t["lang"], max=MAX_PERSONAS, desde=TEMPORADA[0], hasta=TEMPORADA[1],
        pers1=t["pers1"], persN=t["persN"], msg=t["msg_calc"], js=t["js"],
        acts={a["id"]: acts[a["id"]]["nombre"] for a in ACTIVIDADES},
    )
    ld = {
        "@context": "https://schema.org", "@type": "LocalBusiness", "name": "Salty Boat", "url": t["url"],
        "description": t["desc"], "image": "https://www.saltyboat.es/img/cala.jpg", "telephone": "+" + WHATSAPP,
        "areaServed": "Mallorca",
        "address": {"@type": "PostalAddress", "streetAddress": "Muelle Nuevo, s/n", "postalCode": "07470", "addressLocality": "Port de Pollença",
                    "addressRegion": "Illes Balears", "addressCountry": "ES"},
        "geo": {"@type": "GeoCoordinates", "latitude": LUGAR_LAT, "longitude": LUGAR_LON},
        "makesOffer": ofertas,
    }
    dx, dy = 0.0075, 0.0042   # trozo de mapa que se ve alrededor del punto
    mapa = "https://www.openstreetmap.org/export/embed.html?bbox=%.5f%%2C%.5f%%2C%.5f%%2C%.5f&amp;layer=mapnik&amp;marker=%.5f%%2C%.5f" % (
        LUGAR_LON - dx, LUGAR_LAT - dy, LUGAR_LON + dx, LUGAR_LAT + dy, LUGAR_LAT, LUGAR_LON)
    return dict(
        exp_cards="".join(tarjetas), dest_cards="".join(dests), calc_opciones="".join(opciones),
        boat_fotos=pase(BARCO, T_MEDIA, False),
        wa_info=wa(t["msg_info"]), wa_barco=wa(t["msg_barco"]),
        mapa_src=mapa, como_llegar="https://www.google.com/maps/dir/?api=1&amp;destination=" + quote(LUGAR_MAPS, safe=""),
        cfg_json=json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/"),
        ld_json=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
        wa_num=WHATSAPP_VISIBLE, wa_tel="+" + WHATSAPP,
        max_txt=t["max_txt"].format(m=MAX_PERSONAS),
        hero_img=img("cala", t["alt_cala"], base, T_100, lazy=False, extra=' fetchpriority="high"'),
        hero_pre='<link rel="preload" as="image" href="%simg/r/cala-1600.webp" imagesrcset="%s" imagesizes="100vw" fetchpriority="high">' % (base, srcset("cala", base)),
    )


def generar(t, destino):
    textos = {k: v for k, v in t.items() if isinstance(v, str)}
    textos.update(piezas(t))
    html = PLANTILLA
    for clave, valor in textos.items():
        html = html.replace("[[%s]]" % clave, valor)
    sobran = set(re.findall(r"\[\[(\w+)\]\]", html))
    if sobran:
        raise SystemExit("Faltan textos en %s: %s" % (destino, ", ".join(sorted(sobran))))
    ruta = RAIZ / destino
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(html, encoding="utf-8", newline="\n")
    print("escrito", destino)


def extras():
    """Archivos para buscadores, página de error e icono para el móvil."""
    hoy = datetime.date.today().isoformat()
    urls = "".join(
        '<url><loc>%s</loc><lastmod>%s</lastmod>'
        '<xhtml:link rel="alternate" hreflang="es" href="https://www.saltyboat.es/"/>'
        '<xhtml:link rel="alternate" hreflang="en" href="https://www.saltyboat.es/en/"/></url>' % (u, hoy)
        for u in ("https://www.saltyboat.es/", "https://www.saltyboat.es/en/"))
    (RAIZ / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">%s</urlset>\n' % urls, encoding="utf-8", newline="\n")
    (RAIZ / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: https://www.saltyboat.es/sitemap.xml\n", encoding="utf-8", newline="\n")
    (RAIZ / "404.html").write_text("""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Página no encontrada · Salty Boat</title><meta name="robots" content="noindex">
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;text-align:center;background:#0d2438;color:#fff;
font-family:"Jost","Avenir Next","Century Gothic","Segoe UI",system-ui,sans-serif;padding:24px}
p.k{letter-spacing:.3em;text-transform:uppercase;font-size:.74rem;color:#e0c088}h1{font-weight:400;font-size:clamp(2rem,7vw,4rem);margin:.4em 0}
p{color:#b9c6d2;line-height:1.7}a{display:inline-block;margin:28px 8px 0;padding:15px 34px;border-radius:999px;background:#c9a668;color:#0d2438;
text-decoration:none;letter-spacing:.2em;text-transform:uppercase;font-size:.78rem}a.o{background:none;color:#fff;border:1px solid #ffffff80}</style></head>
<body><main><p class="k">Salty Boat</p><h1>Esta página se ha ido a la deriva</h1>
<p>La dirección no existe o ha cambiado.<br><span lang="en">This page does not exist or has moved.</span></p>
<a href="/">Volver al inicio</a><a class="o" href="/en/" lang="en">Back to home</a></main></body></html>
""", encoding="utf-8", newline="\n")
    from PIL import ImageDraw
    e = 4 * 180 / 64
    im = Image.new("RGB", (720, 720), "#0d2438")
    d = ImageDraw.Draw(im)
    d.line([(32 * e, 12 * e), (32 * e, 40 * e)], fill="#c9a668", width=int(1.6 * e))
    d.polygon([(32 * e, 14 * e), (46 * e, 36 * e), (32 * e, 36 * e)], fill="#c9a668")
    d.polygon([(18 * e, 44 * e), (46 * e, 44 * e), (41 * e, 52 * e), (23 * e, 52 * e)], fill="#c9a668")
    im.resize((180, 180), Image.LANCZOS).save(RAIZ / "img" / "icono-180.png", "PNG", optimize=True)


generar(ES, "index.html")
generar(EN, "en/index.html")
extras()
