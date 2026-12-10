"""
Alan Hiram Garcia Beltran 205670114
Ricardo Ivan Juarez Davila 2025670088
5IM1 Teoría de la computación
 11/12/2026
"""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

BLANCO = "\0"     # Símbolo blanco interno (garantiza □ ∉ Σ sin colisiones)
BLANCO_VIS = "□"  # Representación visual del símbolo blanco en trazas (IDs)
ESPACIO = " "     # Separador de letras en Morse / separador de palabras en texto


@dataclass(frozen=True)
class Transicion:
    """Representa la imagen de δ(q, (x1, x2)) = (q', (y1, y2), (d1, d2))."""
    estado_siguiente: str
    escribir_c1: str
    escribir_c2: str
    mover_c1: str  # 'R', 'L', 'S'
    mover_c2: str  # 'R', 'L', 'S'


class Cinta:
    """Modela una cinta infinita hacia la derecha con cabezal de lectura/escritura."""

    def __init__(self, contenido: str = "", blanco: str = BLANCO) -> None:
        self.blanco: str = blanco
        self.celdas: Dict[int, str] = {i: ch for i, ch in enumerate(contenido)}
        self.cabezal: int = 0

    def leer(self) -> str:
        return self.celdas.get(self.cabezal, self.blanco)

    def escribir(self, simbolo: str) -> None:
        if simbolo == self.blanco:
            self.celdas.pop(self.cabezal, None)
        else:
            self.celdas[self.cabezal] = simbolo

    def mover(self, direccion: str) -> None:
        if direccion == "R":
            self.cabezal += 1
        elif direccion == "L":
            self.cabezal = max(0, self.cabezal - 1)
        elif direccion == "S":
            pass
        else:
            raise ValueError(f"Dirección de desplazamiento inválida: {direccion}")

    def obtener_cadena(self) -> str:
        if not self.celdas:
            return ""
        max_idx = max(self.celdas.keys())
        return "".join(
            self.celdas.get(i, "")
            for i in range(max_idx + 1)
            if self.celdas.get(i, self.blanco) != self.blanco
        )

    def representacion_id(self) -> str:
        """Devuelve la cinta formateada para Descripción Instantánea (cabezal entre [])."""
        max_idx = max(max(self.celdas.keys(), default=0), self.cabezal)
        piezas: List[str] = []
        for i in range(max_idx + 1):
            sym = self.celdas.get(i, self.blanco)
            if sym == self.blanco:
                vis = BLANCO_VIS
            elif sym == ESPACIO:
                vis = "␣"
            else:
                vis = sym
            piezas.append(f"[{vis}]" if i == self.cabezal else vis)
        return "".join(piezas)


class MaquinaDeTuringMorse:
    """
    Máquina de Turing determinista de 2 cintas:
        M = (Q, Σ, Γ, δ, q0, □, F)

    Durante la ejecución, el motor consulta ÚNICAMENTE la función de transición δ
    (sin reemplazos externos ni diccionarios de traducción directa).
    """

    TABLA_MORSE: Dict[str, str] = {
        # Letras A-Z (Estándar ITU)
        "A": ".-",    "B": "-...",  "C": "-.-.",  "D": "-..",
        "E": ".",     "F": "..-.",  "G": "--.",   "H": "....",
        "I": "..",    "J": ".---",  "K": "-.-",   "L": ".-..",
        "M": "--",    "N": "-.",    "O": "---",   "P": ".--.",
        "Q": "--.-",  "R": ".-.",   "S": "...",   "T": "-",
        "U": "..-",   "V": "...-",  "W": ".--",   "X": "-..-",
        "Y": "-.--",  "Z": "--..",
        # Dígitos 0-9
        "0": "-----", "1": ".----", "2": "..---", "3": "...--",
        "4": "....-", "5": ".....", "6": "-....", "7": "--...",
        "8": "---..", "9": "----.",
        # Signos especiales
        ".": ".-.-.-", ",": "--..--", "?": "..--..",
        "!": "-.-.--", "-": "-....-",
    }

    def __init__(self) -> None:
        self.blanco: str = BLANCO
        self.estado_inicial: str = "q0"
        self.estados_aceptacion: Set[str] = {"q_accept"}
        self.estado_rechazo: str = "q_reject"

        # Definición formal de alfabetos
        self.sigma: Set[str] = set(self.TABLA_MORSE.keys()) | {ESPACIO, "/"}
        self.gamma: Set[str] = self.sigma | {self.blanco}

        # Conjunto de estados Q y tabla de transiciones δ
        self.estados: Set[str] = {
            self.estado_inicial,
            "q_enc", "q_enc_sep", "q_enc_after_sp", "q_wsep_1", "q_wsep_2",
            "q_dec_root", "q_dec_after_sp", "q_dec_after_sl",
            "q_accept", "q_reject",
        }
        self.delta: Dict[Tuple[str, str, str], Transicion] = {}
        self._construir_funcion_transicion()

    def _agregar_transicion(
        self,
        estado: str,
        lee_c1: str,
        lee_c2: str,
        sig_estado: str,
        esc_c1: str,
        esc_c2: str,
        mov_c1: str,
        mov_c2: str,
    ) -> None:
        self.estados.add(estado)
        self.estados.add(sig_estado)
        clave = (estado, lee_c1, lee_c2)
        if clave in self.delta:
            raise ValueError(f"Violación de determinismo en transición {clave}")
        self.delta[clave] = Transicion(sig_estado, esc_c1, esc_c2, mov_c1, mov_c2)

    def _construir_funcion_transicion(self) -> None:
        """Construye formalmente la tabla δ de la 7-tupla antes de cualquier ejecución."""
        B = self.blanco
        caracteres_codificables = list(self.TABLA_MORSE.keys())
        simbolos_morse = [".", "-"]

        # 1. Detección automática de dirección en q0
        # Cadena vacía ε -> aceptación inmediata
        self._agregar_transicion("q0", B, B, "q_accept", B, B, "S", "S")

        # Si inicia con '.' o '-' -> modo decodificación (Morse -> Texto)
        for m in simbolos_morse:
            self._agregar_transicion("q0", m, B, "q_dec_root", m, B, "S", "S")

        # Si inicia con cualquier otro carácter válido -> modo codificación (Texto -> Morse)
        for c in caracteres_codificables:
            if c not in simbolos_morse:
                self._agregar_transicion("q0", c, B, "q_enc", c, B, "S", "S")

        # 2. Rama de Codificación (Texto -> Morse) mediante subrutinas de estados
        for c, codigo in self.TABLA_MORSE.items():
            if len(codigo) == 1:
                self._agregar_transicion("q_enc", c, B, "q_enc_sep", c, codigo[0], "R", "R")
            else:
                self._agregar_transicion("q_enc", c, B, f"q_e_{c}_1", c, codigo[0], "S", "R")
                for idx in range(1, len(codigo) - 1):
                    self._agregar_transicion(
                        f"q_e_{c}_{idx}", c, B, f"q_e_{c}_{idx + 1}", c, codigo[idx], "S", "R"
                    )
                self._agregar_transicion(
                    f"q_e_{c}_{len(codigo) - 1}", c, B, "q_enc_sep", c, codigo[-1], "R", "R"
                )

        # Control de fin de cadena y separadores en codificación
        self._agregar_transicion("q_enc_sep", B, B, "q_accept", B, B, "S", "S")
        self._agregar_transicion("q_enc_sep", ESPACIO, B, "q_enc_after_sp", ESPACIO, B, "R", "S")

        for c in caracteres_codificables:
            # Separador de letras (' ') en Cinta 2
            self._agregar_transicion("q_enc_sep", c, B, "q_enc", c, ESPACIO, "S", "R")
            # Subrutina de separador de palabras (' / ') en Cinta 2
            self._agregar_transicion("q_enc_after_sp", c, B, "q_wsep_1", c, ESPACIO, "S", "R")
            self._agregar_transicion("q_wsep_1", c, B, "q_wsep_2", c, "/", "S", "R")
            self._agregar_transicion("q_wsep_2", c, B, "q_enc", c, ESPACIO, "S", "R")

        # 3. Rama de Decodificación (Morse -> Texto) mediante árbol binario en estados
        morse_a_char: Dict[str, str] = {v: k for k, v in self.TABLA_MORSE.items()}
        prefijos: Set[str] = set()
        for codigo in self.TABLA_MORSE.values():
            for longitud in range(1, len(codigo) + 1):
                prefijos.add(codigo[:longitud])

        for m in simbolos_morse:
            if m in prefijos:
                self._agregar_transicion("q_dec_root", m, B, f"q_d_{m}", m, B, "R", "S")
                self._agregar_transicion("q_dec_after_sp", m, B, f"q_d_{m}", m, B, "R", "S")

        for p in sorted(prefijos):
            est_p = f"q_d_{p}"
            for m in simbolos_morse:
                nuevo_p = p + m
                if nuevo_p in prefijos:
                    self._agregar_transicion(est_p, m, B, f"q_d_{nuevo_p}", m, B, "R", "S")
            if p in morse_a_char:
                ch = morse_a_char[p]
                # Espacio -> emite carácter y espera siguiente código o '/'
                self._agregar_transicion(est_p, ESPACIO, B, "q_dec_after_sp", ESPACIO, ch, "R", "R")
                # Blanco -> emite último carácter y acepta
                self._agregar_transicion(est_p, B, B, "q_accept", B, ch, "S", "R")

        # Control de separador de palabras (' / ') en decodificación
        self._agregar_transicion("q_dec_after_sp", "/", B, "q_dec_after_sl", "/", ESPACIO, "R", "R")
        self._agregar_transicion("q_dec_after_sl", ESPACIO, B, "q_dec_root", ESPACIO, B, "R", "S")

    def ejecutar(
        self, cadena_entrada: str, registrar_ids: bool = False, max_pasos: int = 10000
    ) -> Tuple[bool, str, int, List[str]]:
        """
        Ejecuta la MT paso a paso consultando estrictamente self.delta.
        Retorna: (aceptada, salida_cinta2, total_pasos, descripciones_instantaneas)
        """
        cinta1 = Cinta(cadena_entrada, self.blanco)
        cinta2 = Cinta("", self.blanco)
        estado = self.estado_inicial
        pasos = 0
        traza_ids: List[str] = []

        if registrar_ids:
            traza_ids.append(
                f"Paso {pasos:02d}: ({estado}, C1={cinta1.representacion_id()}, C2={cinta2.representacion_id()})"
            )

        while estado not in self.estados_aceptacion and estado != self.estado_rechazo:
            if pasos >= max_pasos:
                raise RuntimeError("Se excedió el límite de pasos permitido.")

            s1 = cinta1.leer()
            s2 = cinta2.leer()
            transicion = self.delta.get((estado, s1, s2))

            if transicion is None:
                # Toda transición no definida en δ conduce al estado de rechazo
                estado = self.estado_rechazo
                pasos += 1
                if registrar_ids:
                    s1_vis = BLANCO_VIS if s1 == self.blanco else ("␣" if s1 == ESPACIO else s1)
                    s2_vis = BLANCO_VIS if s2 == self.blanco else ("␣" if s2 == ESPACIO else s2)
                    traza_ids.append(
                        f"Paso {pasos:02d}: ({estado}, C1={cinta1.representacion_id()}, "
                        f"C2={cinta2.representacion_id()}) [Sin δ para ({s1_vis}, {s2_vis})]"
                    )
                break

            cinta1.escribir(transicion.escribir_c1)
            cinta2.escribir(transicion.escribir_c2)
            cinta1.mover(transicion.mover_c1)
            cinta2.mover(transicion.mover_c2)
            estado = transicion.estado_siguiente
            pasos += 1

            if registrar_ids:
                traza_ids.append(
                    f"Paso {pasos:02d}: ({estado}, C1={cinta1.representacion_id()}, C2={cinta2.representacion_id()})"
                )

        aceptada = estado in self.estados_aceptacion
        return aceptada, cinta2.obtener_cadena(), pasos, traza_ids

    def resumen_formal(self) -> Dict[str, int]:
        """Devuelve la cardinalidad exacta de los componentes de la 7-tupla."""
        q_enc = [q for q in self.estados if q.startswith("q_e_")]
        q_dec = [q for q in self.estados if q.startswith("q_d_")]
        return {
            "|Q|": len(self.estados),
            "|Q_ctrl|": 9,
            "|Q_enc|": len(q_enc),
            "|Q_dec|": len(q_dec),
            "|Q_halt|": 2,
            "|Sigma|": len(self.sigma),
            "|Gamma|": len(self.gamma),
            "|delta|": len(self.delta),
        }