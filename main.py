"""
Alan Hiram Garcia Beltran 205670114
Ricardo Ivan Juarez Davila 2025670088
5IM1 Teoría de la computación
 11/12/2026
"""

import sys
from typing import List, Optional, Tuple
from maquina_turing import MaquinaDeTuringMorse

# Asegura salida UTF-8 en consolas de Windows (para visualizar □ y ␣)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


class BateriaDePruebas:
    """Ejecuta y valida casos aceptados, rechazados y frontera sobre la MT."""

    CASOS: List[Tuple[str, str, bool, Optional[str]]] = [
        #  ACEPTADAS: Texto -> Morse 
        ("Texto -> Morse", "SOS", True, "... --- ..."),
        ("Texto -> Morse", "HOLA MUNDO", True, ".... --- .-.. .- / -- ..- -. -.. ---"),
        ("Texto -> Morse", "IPN 2026!", True, ".. .--. -. / ..--- ----- ..--- -.... -.-.--"),
        ("Texto -> Morse", "HOLA, QUE TAL?", True, ".... --- .-.. .- --..-- / --.- ..- . / - .- .-.. ..--.."),
        ("Texto -> Morse", "B", True, "-..."),
        ("Texto -> Morse", "E", True, "."),
        #  ACEPTADAS: Morse -> Texto 
        ("Morse -> Texto", "... --- ...", True, "SOS"),
        ("Morse -> Texto", ".... --- .-.. .- / -- ..- -. -.. ---", True, "HOLA MUNDO"),
        ("Morse -> Texto", ".. .--. -. / ..--- ----- ..--- -.... -.-.--", True, "IPN 2026!"),
        ("Morse -> Texto", "-...", True, "B"),
        ("Morse -> Texto", ".", True, "E"),
        ("Morse -> Texto", ".-.-.-", True, "."),
        #  CASOS FRONTERA 
        ("Frontera (ε)", "", True, ""),
        ("Frontera (espacio inicial)", " SOS", False, None),
        ("Frontera (espacio final)", "SOS ", False, None),
        ("Frontera (doble espacio texto)", "SO  S", False, None),
        ("Frontera (doble espacio Morse)", "...  ---", False, None),
        ("Frontera (barra al final)", "... /", False, None),
        ("Frontera (barra + espacio final)", "... / ", False, None),
        ("Frontera (barra inicial)", "/ ...", False, None),
        #  RECHAZADAS 
        ("Rechazada (minúsculas ∉ Σ)", "sos", False, None),
        ("Rechazada (símbolo @ ∉ Σ)", "HOLA@MUNDO", False, None),
        ("Rechazada (símbolo _ ∉ Σ)", "HOLA_MUNDO", False, None),
        ("Rechazada (Morse inexistente)", ".......", False, None),
        ("Rechazada (prefijo incompleto)", "--..-", False, None),
    ]

    def __init__(self, maquina: MaquinaDeTuringMorse) -> None:
        self.mt = maquina

    def ejecutar_todas(self) -> None:
        print("=" * 92)
        print("BATERÍA DE CASOS DE PRUEBA - MÁQUINA DE TURING DE 2 CINTAS (TEXTO <-> MORSE)")
        print("=" * 92)
        pasadas = 0
        for categoria, entrada, esperado_ok, esperado_salida in self.CASOS:
            aceptada, salida, pasos, _ = self.mt.ejecutar(entrada)
            coincide = (aceptada == esperado_ok) and (
                esperado_salida is None or salida == esperado_salida
            )
            if coincide:
                pasadas += 1
            estado_str = "ACEPTADA" if aceptada else "RECHAZADA"
            veredicto = "OK" if coincide else "FALLO"
            entrada_vis = "ε" if entrada == "" else repr(entrada)
            print(
                f"[{veredicto:5}] {categoria:32} | In: {entrada_vis:44} "
                f"| {estado_str:9} | Pasos: {pasos:2d} | Out: {salida!r}"
            )
        print("-" * 92)
        print(f"Resumen: {pasadas}/{len(self.CASOS)} pruebas superadas correctamente.\n")


def mostrar_traza_ejemplo(mt: MaquinaDeTuringMorse, cadena: str, titulo: str) -> None:
    print("=" * 80)
    print(f"CORRIDA DE ESCRITORIO (DESCRIPCIONES INSTANTÁNEAS): {titulo}")
    print("=" * 80)
    aceptada, salida, pasos, ids = mt.ejecutar(cadena, registrar_ids=True)
    for linea in ids:
        print(linea)
    print("-" * 80)
    print(f"Estado final : {'ACEPTADA (q_accept)' if aceptada else 'RECHAZADA (q_reject)'}")
    print(f"Salida Cinta2: {salida!r} | Total de transiciones: {pasos}\n")


def menu_interactivo(mt: MaquinaDeTuringMorse) -> None:
    print("=" * 80)
    print("MODO INTERACTIVO (Escribe en MAYÚSCULAS o Código Morse; 'SALIR' para terminar)")
    print("Nota: Usa ' / ' para separar palabras en Código Morse.")
    print("=" * 80)
    while True:
        entrada = input("\nCadena de entrada (Enter para ε): ")
        if entrada == "SALIR":
            print("Simulación finalizada.")
            break
        ver_traza = input("¿Mostrar traza paso a paso (IDs)? [s/N]: ").strip().lower() == "s"
        aceptada, salida, pasos, ids = mt.ejecutar(entrada, registrar_ids=ver_traza)
        if ver_traza:
            for linea in ids:
                print("  " + linea)
        print(f"  -> Resultado : {'ACEPTADA' if aceptada else 'RECHAZADA'}")
        print(f"  -> Traducción: {salida!r}")
        print(f"  -> Pasos (δ) : {pasos}")


if __name__ == "__main__":
    mt = MaquinaDeTuringMorse()

    print("\n--- RESUMEN FORMAL DE LA 7-TUPLA ---")
    for clave, valor in mt.resumen_formal().items():
        print(f"  {clave:10} = {valor}")
    print()

    # 1. Ejecutar batería oficial de 25 pruebas
    pruebas = BateriaDePruebas(mt)
    pruebas.ejecutar_todas()

    # 2. Mostrar corridas de escritorio oficiales (SOS <-> ... --- ...)
    mostrar_traza_ejemplo(mt, "SOS", "Texto -> Morse ('SOS')")
    mostrar_traza_ejemplo(mt, "... --- ...", "Morse -> Texto ('... --- ...')")

    # 3. Consola interactiva para pruebas en vivo
    menu_interactivo(mt)