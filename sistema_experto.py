"""
Sistema Experto de Diagnóstico Médico
Interfaz Python para la base de conocimientos Prolog (experto.pl)
con soporte de Texto a Voz (TTS).
"""

import os
import sys
import subprocess
import tempfile
import pyttsx3

# ─────────────────────────────────────────────
#  CONFIGURACIÓN
# ─────────────────────────────────────────────

# Ruta al archivo Prolog (mismo directorio que este script)
PROLOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "experto.pl")

# Síntomas disponibles en la base de conocimientos
SINTOMAS_DISPONIBLES = [
    "fiebre",
    "fiebre_alta",
    "dolor_muscular",
    "dolor_cabeza",
    "dolor_cabeza_severo",
    "congestion_nasal",
    "tos",
    "tos_leve",
    "tos_seca",
    "fatiga",
    "escalofrios",
    "estornudos",
    "dolor_garganta",
    "ojos_llorosos",
    "perdida_olfato",
    "perdida_gusto",
    "dificultad_respirar",
    "dolor_detras_ojos",
    "erupcion_cutanea",
    "nauseas",
    "vomitos",
    "dolor_estomago",
    "ardor_estomago",
    "perdida_apetito",
    "sensacion_llenura",
    "mareos",
    "vision_borrosa",
    "zumbido_oidos",
    "palpitaciones",
    "picazon_ojos",
    "picazon_piel",
    "palidez",
]

# Nombres amigables para mostrar al usuario
NOMBRES_AMIGABLES = {
    "fiebre":              "Fiebre",
    "fiebre_alta":         "Fiebre alta",
    "dolor_muscular":      "Dolor muscular",
    "dolor_cabeza":        "Dolor de cabeza",
    "dolor_cabeza_severo": "Dolor de cabeza severo",
    "congestion_nasal":    "Congestión nasal",
    "tos":                 "Tos",
    "tos_leve":            "Tos leve",
    "tos_seca":            "Tos seca",
    "fatiga":              "Fatiga / cansancio",
    "escalofrios":         "Escalofríos",
    "estornudos":          "Estornudos",
    "dolor_garganta":      "Dolor de garganta",
    "ojos_llorosos":       "Ojos llorosos",
    "perdida_olfato":      "Pérdida del olfato",
    "perdida_gusto":       "Pérdida del gusto",
    "dificultad_respirar": "Dificultad para respirar",
    "dolor_detras_ojos":   "Dolor detrás de los ojos",
    "erupcion_cutanea":    "Erupción cutánea / sarpullido",
    "nauseas":             "Náuseas",
    "vomitos":             "Vómitos",
    "dolor_estomago":      "Dolor de estómago",
    "ardor_estomago":      "Ardor de estómago",
    "perdida_apetito":     "Pérdida de apetito",
    "sensacion_llenura":   "Sensación de llenura",
    "mareos":              "Mareos",
    "vision_borrosa":      "Visión borrosa",
    "zumbido_oidos":       "Zumbido en los oídos",
    "palpitaciones":       "Palpitaciones",
    "picazon_ojos":        "Picazón en los ojos",
    "picazon_piel":        "Picazón en la piel",
    "palidez":             "Palidez",
}

NOMBRES_ENFERMEDADES = {
    "gripe":        "Gripe (Influenza)",
    "resfriado":    "Resfriado común",
    "covid19":      "COVID-19",
    "dengue":       "Dengue",
    "gastritis":    "Gastritis",
    "hipertension": "Hipertensión",
    "alergia":      "Alergia",
    "anemia":       "Anemia",
}

# ─────────────────────────────────────────────
#  MOTOR TTS
# ─────────────────────────────────────────────

def iniciar_tts():
    """Inicializa el motor de texto a voz."""
    engine = pyttsx3.init()
    # Intentar seleccionar una voz en español
    voices = engine.getProperty("voices")
    for voice in voices:
        if "spanish" in voice.name.lower() or "es" in voice.id.lower():
            engine.setProperty("voice", voice.id)
            break
    engine.setProperty("rate", 160)   # velocidad de habla
    engine.setProperty("volume", 1.0)
    return engine


def hablar(engine, texto):
    """Lee el texto en voz alta."""
    print()
    print("  [TTS activo] Leyendo diagnóstico...")
    engine.say(texto)
    engine.runAndWait()


# ─────────────────────────────────────────────
#  CONSULTAS A PROLOG
# ─────────────────────────────────────────────

def _ejecutar_prolog(query: str) -> str:
    """
    Ejecuta una consulta en SWI-Prolog y devuelve la salida.
    Requiere que 'swipl' esté instalado y en el PATH.
    """
    # Escapar comillas simples en la consulta para la shell
    goal = (
        f"consult('{PROLOG_FILE.replace(chr(92), '/')}'), "
        f"{query}, halt."
    )
    cmd = ["swipl", "-g", goal, "-t", "halt"]
    try:
        resultado = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return resultado.stdout.strip()
    except FileNotFoundError:
        print("\n  ERROR: SWI-Prolog no está instalado o no se encuentra en el PATH.")
        print("  Instálalo desde: https://www.swi-prolog.org/Download.html")
        sys.exit(1)
    except subprocess.TimeoutExpired:
        return ""


def consultar_diagnostico(sintomas: list[str]) -> dict | None:
    """
    Consulta Prolog con la lista de síntomas y retorna un dict con
    el diagnóstico principal, conteo de coincidencias y tratamiento.
    Devuelve None si no hay diagnóstico.
    """
    lista_prolog = "[" + ", ".join(sintomas) + "]"

    # Obtener diagnóstico principal y conteo
    query_diag = (
        f"diagnostico_principal({lista_prolog}, Enfermedad, Conteo), "
        f"format('~w|~w', [Enfermedad, Conteo])"
    )
    salida_diag = _ejecutar_prolog(query_diag)
    if not salida_diag or "|" not in salida_diag:
        return None

    partes = salida_diag.split("|")
    enfermedad = partes[0].strip()
    conteo = partes[1].strip()

    # Obtener tratamiento
    query_trat = (
        f"obtener_tratamiento({enfermedad}, T), "
        f"write(T)"
    )
    tratamiento = _ejecutar_prolog(query_trat)

    # Obtener todos los diagnósticos posibles con sus conteos
    query_todos = (
        f"posibles_diagnosticos({lista_prolog}, Lista), "
        f"forall(member(C-E, Lista), format('~w:~w ', [E, C]))"
    )
    todos_raw = _ejecutar_prolog(query_todos).strip()
    todos = []
    if todos_raw:
        for item in todos_raw.split():
            if ":" in item:
                e, c = item.split(":", 1)
                todos.append((e.strip(), int(c.strip())))

    return {
        "enfermedad": enfermedad,
        "conteo": int(conteo),
        "tratamiento": tratamiento,
        "todos": todos,
    }


# ─────────────────────────────────────────────
#  INTERFAZ DE USUARIO
# ─────────────────────────────────────────────

def limpiar():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    print("=" * 62)
    print("   SISTEMA EXPERTO DE DIAGNÓSTICO MÉDICO")
    print("   Proyecto Final - Programación Lógica")
    print("=" * 62)
    print("  AVISO: Este sistema es educativo y NO reemplaza")
    print("  la consulta con un profesional de la salud.")
    print("=" * 62)
    print()


def mostrar_menu_sintomas():
    """Muestra el menú numerado de síntomas disponibles."""
    print("\n  Síntomas disponibles:\n")
    for i, s in enumerate(SINTOMAS_DISPONIBLES, start=1):
        nombre = NOMBRES_AMIGABLES.get(s, s.replace("_", " ").capitalize())
        print(f"  {i:>2}. {nombre}")
    print(f"\n   0. Finalizar selección y obtener diagnóstico")
    print()


def seleccionar_sintomas() -> list[str]:
    """Permite al usuario seleccionar síntomas de forma interactiva."""
    seleccionados = []

    while True:
        limpiar()
        banner()

        # Mostrar síntomas ya seleccionados
        if seleccionados:
            print("  Síntomas seleccionados:")
            for s in seleccionados:
                nombre = NOMBRES_AMIGABLES.get(s, s)
                print(f"    ✓ {nombre}")
            print()

        mostrar_menu_sintomas()

        try:
            opcion = input("  Ingresa el número del síntoma (0 para diagnosticar): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n  Saliendo del sistema...")
            sys.exit(0)

        if opcion == "0":
            if len(seleccionados) < 1:
                print("\n  Por favor, selecciona al menos un síntoma.")
                input("  Presiona Enter para continuar...")
            else:
                break
        elif opcion.isdigit():
            idx = int(opcion) - 1
            if 0 <= idx < len(SINTOMAS_DISPONIBLES):
                sintoma = SINTOMAS_DISPONIBLES[idx]
                if sintoma in seleccionados:
                    print(f"\n  '{NOMBRES_AMIGABLES.get(sintoma, sintoma)}' ya está seleccionado.")
                else:
                    seleccionados.append(sintoma)
            else:
                print(f"\n  Opción inválida. Elige entre 1 y {len(SINTOMAS_DISPONIBLES)}.")
                input("  Presiona Enter para continuar...")
        else:
            print("\n  Entrada inválida. Introduce un número.")
            input("  Presiona Enter para continuar...")

    return seleccionados


def mostrar_resultado(resultado: dict, sintomas_elegidos: list[str], engine):
    """Muestra el diagnóstico en pantalla y lo lee en voz alta."""
    limpiar()
    banner()

    enfermedad_id  = resultado["enfermedad"]
    nombre_enf     = NOMBRES_ENFERMEDADES.get(enfermedad_id, enfermedad_id.replace("_", " ").capitalize())
    conteo         = resultado["conteo"]
    tratamiento    = resultado["tratamiento"]
    todos          = resultado["todos"]

    # ── Síntomas del paciente
    print("  Síntomas ingresados:")
    for s in sintomas_elegidos:
        print(f"    • {NOMBRES_AMIGABLES.get(s, s)}")

    # ── Diagnóstico principal
    print()
    print("─" * 62)
    print(f"  DIAGNÓSTICO PRINCIPAL: {nombre_enf}")
    print(f"  Coincidencias de síntomas: {conteo}")
    print("─" * 62)

    # ── Otros diagnósticos posibles
    if len(todos) > 1:
        print("\n  Otros diagnósticos posibles:")
        for enf, cnt in todos[1:]:
            nom = NOMBRES_ENFERMEDADES.get(enf, enf.replace("_", " ").capitalize())
            print(f"    • {nom} ({cnt} síntomas coincidentes)")

    # ── Tratamiento
    print()
    print("  TRATAMIENTO RECOMENDADO:")
    print()
    # Envolver texto a 58 caracteres
    palabras = tratamiento.split()
    linea = "  "
    for p in palabras:
        if len(linea) + len(p) + 1 > 60:
            print(linea)
            linea = "  " + p + " "
        else:
            linea += p + " "
    if linea.strip():
        print(linea)

    print()
    print("─" * 62)
    print("  AVISO: Consulte siempre a un médico certificado.")
    print("─" * 62)

    # ── Texto a voz
    texto_tts = (
        f"El diagnóstico principal es {nombre_enf}. "
        f"Se encontraron {conteo} síntomas coincidentes. "
        f"Tratamiento recomendado: {tratamiento}"
    )
    hablar(engine, texto_tts)

    print()
    input("  Presiona Enter para continuar...")


def menu_principal(engine):
    """Bucle principal del sistema."""
    while True:
        limpiar()
        banner()
        print("  Opciones:")
        print("  1. Iniciar nuevo diagnóstico")
        print("  2. Salir")
        print()

        try:
            op = input("  Selecciona una opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if op == "1":
            sintomas = seleccionar_sintomas()
            print("\n  Consultando base de conocimientos Prolog...")
            resultado = consultar_diagnostico(sintomas)

            if resultado is None:
                limpiar()
                banner()
                print("\n  No se encontró un diagnóstico con los síntomas proporcionados.")
                print("  Los síntomas seleccionados no tienen suficientes coincidencias")
                print("  con ninguna enfermedad conocida (mínimo 2 síntomas).")
                print()
                hablar(engine, "No se encontró un diagnóstico con los síntomas proporcionados. Por favor consulte a un médico.")
                input("  Presiona Enter para continuar...")
            else:
                mostrar_resultado(resultado, sintomas, engine)

        elif op == "2":
            print("\n  ¡Hasta luego!\n")
            break
        else:
            print("\n  Opción no válida.")
            input("  Presiona Enter para continuar...")


# ─────────────────────────────────────────────
#  PUNTO DE ENTRADA
# ─────────────────────────────────────────────

def main():
    # Verificar que el archivo Prolog existe
    if not os.path.isfile(PROLOG_FILE):
        print(f"\n  ERROR: No se encontró el archivo '{PROLOG_FILE}'.")
        print("  Asegúrate de que 'experto.pl' esté en el mismo directorio.")
        sys.exit(1)

    # Inicializar TTS
    try:
        engine = iniciar_tts()
    except Exception as e:
        print(f"\n  ERROR al inicializar TTS: {e}")
        print("  Instala pyttsx3 con: pip install pyttsx3")
        sys.exit(1)

    # Lanzar sistema
    menu_principal(engine)


if __name__ == "__main__":
    main()
