# ¿Puedo confiar en la forma de esta proteína?

**Predictor de confianza baja en AlphaFold para humano, ratón y vaca**

Aplicación web en Streamlit que despliega el clasificador del proyecto CRISP-DM *Caracterización tabular y predicción de sesgos de confianza estructural en AlphaFold*. A partir de la secuencia de una proteína (o de su código de UniProt), estima el riesgo de que AlphaFold le asigne una **confianza baja (pLDDT medio < 70)** e indica si conviene revisarla primero antes de usar su estructura.

- **Aplicación:** https://alphafold-bias-predictor.streamlit.app
- **Autora:** Isabela Sánchez Saavedra
- **Curso:** Electiva de Inteligencia Artificial · Profesor Nestor Milciades Diaz Marino
- **Fecha:** diciembre de 2026

---

## Contenido

1. [El problema](#el-problema)
2. [Qué hace la aplicación](#qué-hace-la-aplicación)
3. [Resultados del modelo](#resultados-del-modelo)
4. [Hallazgos principales](#hallazgos-principales)
5. [Cómo usarla](#cómo-usarla)
6. [Ejecutarla en tu computador](#ejecutarla-en-tu-computador)
7. [Estructura del repositorio](#estructura-del-repositorio)
8. [Cómo se construyó el modelo (CRISP-DM)](#cómo-se-construyó-el-modelo-crisp-dm)
9. [Reproducibilidad](#reproducibilidad)
10. [Monitoreo y mantenimiento](#monitoreo-y-mantenimiento)
11. [Limitaciones y uso responsable](#limitaciones-y-uso-responsable)
12. [Créditos](#créditos)

---

## El problema

AlphaFold predice la forma 3D de casi cualquier proteína y le pone una nota a su propia predicción: el **pLDDT**, de 0 a 100. Cuando el promedio es menor que 70, la estructura puede no ser fiable. Comprobar una proteína en el laboratorio cuesta entre USD 30 000 y 50 000, así que conviene saber **antes** cuáles tienen más riesgo.

Este proyecto responde dos preguntas:

1. ¿Qué factores bajan la confianza de AlphaFold? ¿Influye la especie (la vaca está menos representada que el humano y el ratón) o el desorden de la proteína?
2. ¿Se puede anticipar, **solo con la secuencia**, qué proteínas tendrán confianza baja, para priorizar su revisión?

## Qué hace la aplicación

| Página | Para qué sirve |
|---|---|
| **Inicio** | Qué hace la herramienta y qué tan bien funciona, en lenguaje sencillo. |
| **Guía** | La historia en 4 pasos, cómo leer un resultado y un diccionario de 20 términos para quien no sabe de proteínas ni de IA. |
| **Una proteína** | Por código de UniProt o pegando la secuencia. Muestra el riesgo, la recomendación y en qué se fijó el modelo. |
| **Lista de proteínas** | Pega códigos o sube un CSV (hasta 300). Devuelve la lista ordenada por riesgo, con avisos y descarga. |
| **¿Qué tan bien funciona?** | Recall, precisión, AUC-ROC y AUC-PR con intervalos de confianza, matriz de confusión, curva de ganancia, importancia de atributos, errores por subgrupo y costos. |
| **Hallazgos** | Respuesta a las preguntas de la Fase 1, con veredicto, y la tabla de metas logradas y no logradas. |
| **Monitoreo** | Recalcula las métricas con proteínas nuevas de pLDDT conocido y dice si hace falta reentrenar. |
| **Acerca de** | Autoría, datos, condiciones de uso, limitaciones, mantenimiento y verificación del modelo (hash SHA-256). |

## Resultados del modelo

Random Forest con umbral **0,208**, evaluado una sola vez sobre un test de **881 proteínas** que el modelo nunca vio (IC 95 % por bootstrap de genes):

| Métrica | Valor | IC 95 % | Meta | ¿Cumple? |
|---|---|---|---|---|
| AUC-ROC | 0,852 | 0,823 – 0,878 | ≥ 0,80 (Fase 1) | Sí, con todo el intervalo |
| AUC-PR | 0,770 | 0,721 – 0,815 | > 0,350 (prevalencia) | Sí, 2,2 veces mejor que el azar |
| Recall | 0,903 | 0,864 – 0,934 | máximo con precisión ≥ 0,51 | Encuentra 278 de 308 |
| Precisión | 0,559 | 0,513 – 0,605 | ≥ 0,51 | 278 de 497 alarmas son reales |

Matriz de confusión: 278 verdaderos positivos, 219 falsas alarmas, 30 casos que se escapan y 354 verdaderos negativos.

Se priorizó el Recall a propósito: una falsa alarma cuesta una revisión de más; un caso que se escapa puede costar un experimento entero sobre una estructura equivocada.

La **regresión** del valor exacto del pLDDT (R² 0,415, MAE 8,18, RMSE 10,82) no cumplió sus metas (R² ≥ 0,70, MAE ≤ 5, RMSE ≤ 7,5) y **no se desplegó**.

## Hallazgos principales

- **El desorden es el factor principal.** Del cuartil con menos desorden al de más, la proporción de proteínas con confianza baja pasa del 13 % al 67 %. Por cada 10 puntos porcentuales más de desorden, el pLDDT baja unos 8,4 puntos (5,6 al descontar los demás atributos). En el modelo pesa cuatro veces más que cualquier otro atributo.
- **La hipótesis de la especie se rechaza.** La vaca, la especie menos representada, es la que **menos** proteínas de confianza baja tiene (28 % frente a 34 % en humano y 36 % en ratón; OR 0,73 [0,63–0,85]). Lo que más pesa es si la entrada está revisada por expertos en UniProt.
- **Las repeticiones en tándem no aumentan el error.** El error es incluso más estable en esas proteínas (Levene p = 0,015).
- **La meta de ahorrar un 45 % en validaciones no se cumple.** Revisar solo las proteínas señaladas evita el 44 % de las revisiones, pero al contar el costo de los casos que se escapan el ahorro queda entre 27 % y 40 %.

## Cómo usarla

**Una proteína:** escribe un código de UniProt (por ejemplo `Q3TVT4`) o pega la secuencia e indica la especie, si está revisada y si tiene repeticiones.

**Lista de proteínas:** pega los códigos separados por espacios, comas o saltos de línea (el botón «Usar un ejemplo» llena la caja), o sube un CSV con uno de estos formatos:

```csv
accession
Q8R5K2
Q3TVT4
```

```csv
id,secuencia,especie,revisada,tiene_repeats
prot_1,MTPVRMQHSLAGQTY...,humano,si,no
```

`especie` acepta humano, ratón o vaca (también en inglés); `revisada` y `tiene_repeats` aceptan si o no. Hay ejemplos en [`examples/`](examples/).

**Cómo leer el resultado:** el riesgo es la probabilidad estimada de confianza baja. Si es **0,208 o más**, la proteína sale como «Revisar primero»; si no, como «Riesgo bajo». La app añade un aviso cuando la proteína no está revisada (más falsas alarmas) o tiene poco desorden (ahí se concentran los casos que se escapan).

**Monitoreo:** sube un CSV con las columnas del formato por secuencia más `mean_plddt` (el pLDDT real). Prueba con [`examples/monitoring_phase5_test.csv`](examples/monitoring_phase5_test.csv): debe reproducir AUC-ROC 0,852, Recall 0,903 y precisión 0,559.

## Ejecutarla en tu computador

Requiere Python 3.11, 3.12 o 3.13.

```bash
git clone https://github.com/Zombisa/alphafold-bias-predictor.git
cd alphafold-bias-predictor
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

> **Importante:** el modelo se guardó con **scikit-learn 1.6.1**. No cambies esa versión en `requirements.txt`; si lo haces, hay que volver a guardar el modelo y verificar el hash y las métricas.

La búsqueda por código necesita internet (consulta la API pública de UniProt). La predicción por secuencia funciona sin conexión.

### Despliegue

La app está alojada en **Streamlit Community Cloud**, conectada a la rama `main` de este repositorio: cada `push` la actualiza automáticamente. Archivo principal: `app.py`; Python 3.13.

## Estructura del repositorio

```
app.py                     punto de entrada: configuración, estilo y menú superior
config.py                  rutas, umbral, hash del modelo, créditos, imágenes y textos
.streamlit/config.toml     tema de colores
pages/
  home.py                  Inicio
  guide.py                 Guía y diccionario
  predict.py               Una proteína
  batch.py                 Lista de proteínas (pegar códigos o CSV)
  performance.py           ¿Qué tan bien funciona?
  findings.py              Hallazgos
  monitoring.py            Monitoreo
  about.py                 Acerca de
utils/
  features.py              cálculo de los 11 atributos (mismo código de la Fase 3) y validación
  model.py                 carga del modelo y predicción
  uniprot.py               consulta a la API REST de UniProt
  batch.py                 lectura de códigos pegados y de CSV
  explain.py               niveles de desorden y avisos de uso
  glossary.py              diccionario de términos en lenguaje sencillo
  formatting.py            formato de números en español
  style.py                 componentes visuales
models/
  rf_classifier.joblib     pipeline de la Fase 5 (preprocesamiento + Random Forest)
  phase5_summary.json      métricas, umbral y decisión de la Fase 5
data/                      tablas del test de la Fase 5 y hallazgos (hallazgos.json)
scripts/
  compute_findings.py      genera data/hallazgos.json desde los datasets de la Fase 3
examples/                  CSV de ejemplo para lotes y para monitoreo
assets/                    estilos, imagen de portada y stickers
```

## Cómo se construyó el modelo (CRISP-DM)

| Fase | Qué se hizo |
|---|---|
| 1. Comprensión del negocio | Objetivos, preguntas analíticas y criterios de éxito (AUC-ROC ≥ 0,80; R² ≥ 0,70; ahorro del 45 %). |
| 2. Comprensión de los datos | 360 853 proteínas de UniProt (TaxID 9606, 10090, 9913). Muestra estratificada de 6000 consultada en la API de AlphaFold DB. EDA y calidad. MobiDB se descartó por cobertura < 0,03 %. |
| 3. Preparación | 5914 proteínas con modelo completo. 11 atributos calculados solo desde la secuencia (desorden por composición, hidropatía, carga, entropía, homopolímeros, longitud, revisión, repeticiones y especie). Partición 70/15/15 agrupada por gen. 9 pruebas anti-fuga. |
| 4. Modelado | 12 modelos (7 de clasificación y 5 de regresión) ajustados con Optuna y validación cruzada de 5 pliegues agrupada por gen. Se eligió Random Forest por una regla de parsimonia fijada de antemano. |
| 5. Evaluación | Test sellado con hash y abierto una sola vez. Criterios técnicos y de negocio verificados sin modificarlos. Decisión: desplegar solo el clasificador. |
| 6. Despliegue | Esta aplicación, el plan de monitoreo y mantenimiento y el informe final. |

**Hiperparámetros del clasificador desplegado:** 400 árboles, `max_depth` 8, `min_samples_leaf` 5, `max_features` sqrt, `random_state` 42. Preprocesamiento: imputación por mediana y `StandardScaler` en 6 atributos numéricos; 5 binarios sin transformar.

## Reproducibilidad

Cada fase tiene un cuaderno de Google Colab que lee los resultados guardados de la anterior y guarda los suyos con la **semilla 42**, las versiones de librerías y un manifiesto con los hashes SHA-256 de sus archivos.

| Fase | Cuaderno | Resultados guardados |
|---|---|---|
| 2 | `CRISP-DM_Phase_2_AlphaFold_Bias_Project.ipynb` | caché de las 6000 consultas a la API y figuras del EDA |
| 3 | `CRISP_DM_Phase_3_Data_Preparation_Optuna_V3.ipynb` | datasets limpios y de modelado, preprocesador, pruebas anti-fuga, manifiesto |
| 4 | `Proyecto_AlphaFold_ML_Fase4_ejecutado.ipynb` | hiperparámetros, protocolo de la Fase 5, predicciones fuera de pliegue, manifiesto |
| 5 | `Proyecto_AlphaFold_ML_Fase5_ejecutado.ipynb` | test con predicciones, candado del test, resumen, tablas y figuras, manifiesto |

Cuadernos y resultados: [carpeta de Google Drive](https://drive.google.com/drive/folders/1ZaIrV03a4f72W7Mv7Zp-S7TA2D6icAcg?usp=sharing)

**Para reproducir:** ejecutar los cuadernos de las Fases 2 a 5 en orden, ajustando las rutas de Drive en la celda de configuración de cada uno. La Fase 2 reutiliza su caché, así que no depende de que la API devuelva los mismos valores. El hash del test (`adec0d1fe100e514…`) se verifica al inicio y al final de las Fases 4 y 5.

**El despliegue es fiel al modelo evaluado:**
- El hash SHA-256 de `models/rf_classifier.joblib` (`394729ff…a759a618`) es el mismo de la Fase 5; la app lo calcula y lo muestra en «Acerca de».
- Sobre las 881 proteínas del test, los atributos calculados por la app coinciden exactamente con los de la Fase 3 y las probabilidades difieren en menos de 10⁻¹⁵.
- La página Monitoreo, con `examples/monitoring_phase5_test.csv`, reproduce las métricas del informe.

## Monitoreo y mantenimiento

**Cuándo revisar:** con cada nueva versión de AlphaFold DB o de UniProt, o cada 6 meses.

**Límites de alerta** (se confirman si el límite superior del IC 95 % queda por debajo):

| Indicador | Alerta |
|---|---|
| AUC-ROC | < 0,80 |
| Recall (umbral 0,208) | < 0,85 |
| Precisión (umbral 0,208) | < 0,51 |
| Prevalencia de confianza baja | fuera de 0,30 – 0,40 |
| Deriva de atributos (PSI frente a train) | > 0,2 |
| Falsas alarmas en no revisadas frente a revisadas | razón de momios > 1,96 |

**Si hay alerta:** repetir las Fases 3 a 5 con la misma configuración e hiperparámetros congelados, recalcular el umbral con la misma regla y comparar el modelo nuevo con el actual en el mismo test. El nuevo **solo reemplaza al actual si es mejor**. Luego se actualizan el modelo, el umbral y el hash en `config.py`, se crea una versión etiquetada en GitHub y, si algo falla, se revierte el commit.

## Limitaciones y uso responsable

- Es una herramienta para **priorizar**, no reemplaza la validación experimental: cerca de la mitad de las alarmas son falsas.
- Solo sirve para **humano, ratón y vaca**; con otras especies no hay garantías.
- De cada 10 proteínas con confianza baja, el modelo no reconoce 1; esos casos se concentran en proteínas con poco desorden.
- Las proteínas no revisadas en UniProt reciben casi el doble de falsas alarmas.
- El desorden se estima por la composición de la secuencia, no con una anotación por residuo.

## Créditos

- **Datos:** UniProt Consortium (UniProtKB) y AlphaFold Protein Structure Database (EMBL-EBI y Google DeepMind), con licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Ilustraciones:** stickers de Kimchi el hámster, tomados de Magnific (magnific.com).
- **Proyecto académico** de Isabela Sánchez Saavedra para la Electiva de Inteligencia Artificial, con el profesor Nestor Milciades Diaz Marino.
