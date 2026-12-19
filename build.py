"""Genera index.html (español) y en/index.html (inglés) desde plantilla.html.

Uso:  python build.py
Los textos de cada idioma están abajo. Para cambiar una frase, se cambia aquí y se vuelve a ejecutar.
"""
import pathlib

RAIZ = pathlib.Path(__file__).parent
PLANTILLA = (RAIZ / "plantilla.html").read_text(encoding="utf-8")

ES = dict(
    lang="es", locale="es_ES", url="https://www.saltyboat.es/", base="", home="./",
    href_es="./", href_en="en/", cur_es='aria-current="true"', cur_en="",
    title="Salty Boat · Excursiones privadas en barco · Mallorca",
    desc="Salty Boat: excursiones privadas en barco por Mallorca. Paseos, atardeceres, avistamiento de delfines y celebraciones a bordo.",
    nav_label="Principal", nav_exp="Experiencias", nav_boat="El barco", nav_how="Cómo funciona", book="Reservar",
    kicker="Excursiones privadas en barco · Mallorca", tag="El mar, a tu manera.", see="Ver experiencias",
    alt_cala="Vista aérea del barco fondeado en una cala de aguas turquesa",
    exp_k="Experiencias", exp_h="Elige tu plan a bordo",
    exp_p="Cada salida se adapta al grupo y al día. Pregúntanos y te contamos lo que hay disponible.",
    c1_h="Paseo", c1_p="Una salida tranquila para ver la costa desde el agua, bañarse y desconectar.",
    c2_h="Atardecer", c2_p="Navegar con la luz dorada del final del día. Ideal para parejas y amigos.",
    c3_h="Delfines", c3_p="Salida para avistar delfines en el mar. Depende de la temporada y de la suerte: no se puede garantizar verlos.",
    c4_h="Celebraciones", c4_p="Cumpleaños, despedidas o planes de empresa en el mar. Lo organizamos contigo.",
    alt_lateral="Costa azul del Cap de Formentor, en el norte de Mallorca, con un islote en el mar", band_k="Norte de Mallorca", band_h="Aguas azules y costas de postal", eslora="12,3 m",
    boat_k="El barco", boat_h="Espacio para disfrutar del agua",
    boat_p="Solárium, zona de sombra, tobogán y tablas de paddle surf. Más detalles muy pronto.",
    d1="Eslora", d2h="Solárium", d2="Con colchonetas", d3h="Paddle surf", d3="A bordo", d4h="Tobogán", d4="Para el chapuzón",
    alt_cenital="Vista aérea del barco: solárium con colchonetas, tobogán rosa y zona de sombra",
    alt_cubierta="Cala Sant Vicenç, con sus acantilados y el mar azul", life_k="Cala Sant Vicenç", life_h="Calas que solo se ven desde el mar", alt_delfin="Delfín mular nadando cerca de la superficie", del_k="Delfines", del_h="Con suerte, te encuentran ellos a ti", alt_clara="Aguas turquesas y rocas en Cala Clara, Cala Sant Vicenç", alt_aereo="Vista aérea de la costa de Formentor con veleros fondeados", creditos="Fotos: Dronepicr (CC BY 3.0), Miquiring (CC BY-SA 4.0), originalpickaxe (CC BY 3.0), Thomas Tolkien (CC BY 2.0) y Kiloueka (CC0), vía Wikimedia Commons. El delfín es una foto ilustrativa.",
    how_k="Cómo funciona", how_h="Reservar es sencillo",
    s1_h="Cuéntanos tu plan", s1_p="Cuántos sois, qué día y qué os apetece.",
    s2_h="Te proponemos la salida", s2_p="Te respondemos con opciones y detalles.",
    s3_h="Sube a bordo", s3_p="Te esperamos en el puerto. Solo falta el bañador.",
    contact_k="Contacto", contact_h="¿Zarpamos?",
    contact_p="Cuéntanos cuántos sois y qué día queréis salir, y te respondemos con opciones.",
    subject="Reserva Salty Boat", note="Web en construcción · pronto, reservas en línea",
)

EN = dict(
    lang="en", locale="en_GB", url="https://www.saltyboat.es/en/", base="../", home="./",
    href_es="../", href_en="./", cur_es="", cur_en='aria-current="true"',
    title="Salty Boat · Private boat trips · Mallorca",
    desc="Salty Boat: private boat trips around Mallorca. Cruises, sunsets, dolphin watching and celebrations on board.",
    nav_label="Main", nav_exp="Experiences", nav_boat="The boat", nav_how="How it works", book="Book now",
    kicker="Private boat trips · Mallorca", tag="The sea, your way.", see="See experiences",
    alt_cala="Aerial view of the boat anchored in a turquoise cove",
    exp_k="Experiences", exp_h="Choose your plan on board",
    exp_p="Every trip is adapted to your group and the day. Ask us and we will tell you what is available.",
    c1_h="Cruise", c1_p="A relaxed trip to see the coast from the water, swim and switch off.",
    c2_h="Sunset", c2_p="Sail in the golden light at the end of the day. Ideal for couples and friends.",
    c3_h="Dolphins", c3_p="A trip to watch for dolphins at sea. It depends on the season and on luck: sightings cannot be guaranteed.",
    c4_h="Celebrations", c4_p="Birthdays, parties or company outings at sea. We organise it with you.",
    alt_lateral="Blue coastline of Cap de Formentor in northern Mallorca, with a small islet", band_k="North Mallorca", band_h="Blue waters, postcard coastlines", eslora="12.3 m",
    boat_k="The boat", boat_h="Space to enjoy the water",
    boat_p="Sun deck, shaded area, slide and paddle boards. More details coming soon.",
    d1="Length", d2h="Sun deck", d2="With cushions", d3h="Paddle board", d3="On board", d4h="Slide", d4="For a splash",
    alt_cenital="Aerial view of the boat: sun deck with cushions, pink slide and shaded area",
    alt_cubierta="Cala Sant Vicenç, with its cliffs and blue sea", life_k="Cala Sant Vicenç", life_h="Coves you only see from the sea", alt_delfin="Bottlenose dolphin swimming near the surface", del_k="Dolphins", del_h="With luck, they find you", alt_clara="Turquoise water and rocks at Cala Clara, Cala Sant Vicenç", alt_aereo="Aerial view of the Formentor coast with anchored sailboats", creditos="Photos: Dronepicr (CC BY 3.0), Miquiring (CC BY-SA 4.0), originalpickaxe (CC BY 3.0), Thomas Tolkien (CC BY 2.0) and Kiloueka (CC0), via Wikimedia Commons. The dolphin is an illustrative photo.",
    how_k="How it works", how_h="Booking is simple",
    s1_h="Tell us your plan", s1_p="How many of you, which day and what you feel like doing.",
    s2_h="We suggest the trip", s2_p="We reply with options and details.",
    s3_h="Come aboard", s3_p="We will meet you at the port. Just bring your swimsuit.",
    contact_k="Contact", contact_h="Ready to sail?",
    contact_p="Tell us how many of you there are and which day you would like to go, and we will reply with options.",
    subject="Salty Boat booking", note="Website under construction · online booking coming soon",
)


def generar(textos, destino):
    html = PLANTILLA
    for clave, valor in textos.items():
        html = html.replace("[[%s]]" % clave, valor)
    sobran = [p for p in set(__import__("re").findall(r"\[\[(\w+)\]\]", html))]
    if sobran:
        raise SystemExit("Faltan textos en %s: %s" % (destino, ", ".join(sobran)))
    ruta = RAIZ / destino
    ruta.parent.mkdir(exist_ok=True)
    ruta.write_text(html, encoding="utf-8", newline="\n")
    print("escrito", destino)


generar(ES, "index.html")
generar(EN, "en/index.html")
