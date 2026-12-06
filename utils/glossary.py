"""Plain-language explanations shown across the app (tooltips and the Guide page).

Edit the texts here and every page that uses them changes at once.
Keys are internal names; values are (name shown to the user, explanation).
"""

TERMS = {
    "proteina": (
        "Proteína",
        "Una molécula que hace un trabajo en el cuerpo (transportar oxígeno, digerir, defender…). "
        "Está hecha de una cadena de piezas llamadas aminoácidos, y para funcionar se pliega en una forma 3D.",
    ),
    "secuencia": (
        "Secuencia",
        "La lista de aminoácidos de la proteína, escrita como letras (por ejemplo MVLSPADKTN…). "
        "Cada letra es un aminoácido.",
    ),
    "alphafold": (
        "AlphaFold",
        "Un programa de inteligencia artificial que predice la forma 3D de una proteína a partir de su secuencia. "
        "Sus predicciones están en una base de datos pública, AlphaFold DB.",
    ),
    "plddt": (
        "Confianza de AlphaFold (pLDDT)",
        "La nota de 0 a 100 que AlphaFold le pone a su propia predicción. Sobre 70 la forma suele ser fiable; "
        "por debajo de 70, no conviene confiar en ella sin comprobarla.",
    ),
    "confianza_baja": (
        "Confianza baja",
        "Cuando la nota media de AlphaFold (pLDDT) es menor que 70: la forma predicha puede estar equivocada.",
    ),
    "uniprot": (
        "UniProt",
        "La base de datos pública de proteínas más usada (uniprot.org). Cada proteína tiene un código, como P69905.",
    ),
    "revisada": (
        "Revisada",
        "UniProt marca como revisadas las proteínas que un experto verificó a mano. "
        "Las no revisadas se anotaron automáticamente y tienen más errores.",
    ),
    "repeticiones": (
        "Repeticiones",
        "Indica si UniProt anota que la proteína repite un mismo fragmento varias veces. Casi no cambia el resultado: "
        "si no lo sabes, déjalo apagado.",
    ),
    "desorden": (
        "Desorden",
        "Partes de la proteína que no tienen una forma fija, como un hilo suelto. AlphaFold no puede predecir una forma "
        "que no existe, así que ahí su confianza baja. La app lo estima por los tipos de aminoácidos de la secuencia.",
    ),
    "riesgo": (
        "Riesgo",
        "La probabilidad, según el modelo, de que AlphaFold tenga confianza baja en esta proteína. "
        "Un 40 % significa que, entre muchas proteínas parecidas, unas 4 de cada 10 tienen confianza baja.",
    ),
    "corte": (
        "Punto de corte",
        "Si el riesgo es igual o mayor que este valor, la proteína se marca para revisar primero. "
        "Se eligió para encontrar la mayor cantidad de proteínas de confianza baja sin que se disparen las falsas alarmas.",
    ),
    "modelo": (
        "Modelo",
        "El programa que aprendió, con 5914 proteínas de ejemplo, a estimar el riesgo mirando solo la secuencia "
        "(un Random Forest: muchos árboles de decisión que votan).",
    ),
    "detecta": (
        "Detecta (Recall)",
        "De todas las proteínas que de verdad tienen confianza baja, cuántas marca el modelo. "
        "90 % = encuentra 9 de cada 10.",
    ),
    "aciertos": (
        "Aciertos al marcar (Precisión)",
        "De las proteínas que el modelo marca, cuántas de verdad tienen confianza baja. "
        "56 % = de cada 10 marcadas, 5 o 6 lo son; las demás son falsas alarmas.",
    ),
    "distingue": (
        "Capacidad de distinguir (AUC-ROC)",
        "Si tomas una proteína de confianza baja y otra buena al azar, qué tan seguido el modelo le da más riesgo a la "
        "de confianza baja. 0,5 = adivinar; 1 = perfecto. Se pedía al menos 0,80.",
    ),
    "ordena": (
        "Calidad del ranking (AUC-PR)",
        "Qué tan bien quedan arriba de la lista las proteínas de confianza baja. Adivinar daría 0,35 "
        "(la proporción de proteínas de confianza baja).",
    ),
    "falsa_alarma": (
        "Falsa alarma",
        "El modelo marcó la proteína, pero AlphaFold sí tenía buena confianza en ella. Cuesta una revisión de más.",
    ),
    "se_escapa": (
        "Se escapó (falso negativo)",
        "El modelo no marcó la proteína, pero AlphaFold sí tenía confianza baja en ella. Es el error más delicado.",
    ),
    "test": (
        "Prueba final (test)",
        "881 proteínas que el modelo nunca vio mientras aprendía. Se usaron una sola vez, al final, "
        "para medir qué tan bien funciona con proteínas nuevas.",
    ),
    "intervalo": (
        "Rango probable (IC 95 %)",
        "El valor real de la medida está, casi con seguridad, dentro de este rango. Cuanto más estrecho, más precisa la medida.",
    ),
}


def name(key: str) -> str:
    return TERMS[key][0]


def explain(key: str) -> str:
    return TERMS[key][1]


# Plain names for the model's features (charts and tables)
FEATURE_NAMES = {
    "frac_aa_desorden": "Desorden",
    "log10_length": "Longitud",
    "hidropatia_norm": "Afinidad por el agua",
    "reviewed_bin": "Revisada en UniProt",
    "entropia_shannon": "Variedad de aminoácidos",
    "log1p_max_homopolimero": "Letras iguales seguidas",
    "especie (sp_*)": "Especie",
    "carga_abs_norm": "Carga eléctrica",
    "tiene_repeats": "Repeticiones",
}
