# EFT — Validación técnica offline

Fecha local: 14 de diciembre de 2026, America/Santiago; los reportes usan UTC del
15 de diciembre. Resultados nuevos de esta etapa, separados de las evidencias
históricas EP1/EP2/EP3. [Resumen JSON](eft_validacion_resultados.json).

| Comprobación ejecutada | Resultado | Alcance |
|---|---|---|
| Suite completa mediante `eval.check_ep3_regression` | 840 aprobadas, 0 fallos, 0 errores, 0 omitidas; 75,081 s. | Modelos/HTTP simulados, SQLite temporal, Streamlit AppTest; red/DNS y subprocesos externos bloqueados. |
| Notebook mediante `eval.check_eft_notebook` | Kernel Jupyter real; 9/9 celdas de código ejecutadas, 0 errores. | Fuente intacta, salida ejecutada en carpeta nueva fuera de Git; sin prueba visual manual ni Colab. |
| Demostración de servicios EP2 | Nueve comprobaciones aprobadas. | Consulta, nueva instancia con memoria, replanificación, POSPONER, retoma y separación de otra sesión. |
| Evaluación EP3 desde el Notebook | 26 escenarios y 6 pares de benchmark. | LLM/vectores guionados, FAISS/SQLite locales reales. |
| Protección del checkout original | 14 archivos con contenido idéntico antes/después. | `.env`, bases, almacenamiento e índices/caché identificados al comenzar; sin publicar sus huellas ni datos. |

La suite incorpora veinte casos EFT adicionales respecto del registro histórico
de 820 pruebas. No se suman las corridas iniciales a las 840 de la regresión final.
El control de regresión registró cero intentos de red, cero subprocesos externos
bloqueados y cero intentos de escritura sobre artefactos funcionales protegidos.
Se contabilizaron por separado catorce conexiones IPC locales de `socketpair`
de la biblioteca estándar en Windows; no son llamadas a Groq.

La primera corrida completa tuvo 839 aprobadas y un fallo: una prueba heredada
EP2 dependía de la base local ignorada por Git. Se corrigió la inyección de su
conector temporal en `tests/test_ep2_agente.py`; la segunda corrida completa
aprobó las 840. No se cambió el agente EP2 ni se creó una base funcional para
ocultar esa dependencia. Se conservan ambas corridas en `.cache/eft/`.

## Seguridad comprobada

`tests/test_eft_seguridad_ep1.py` verifica que los perfiles no autorizados no
invocan consultas de ticket/directorio/CMDB, que SLA permanece disponible y que
el perfil `agente` explícito conserva el acceso previo. Comprueba el contenido
entregado a un modelo simulado y el corte sin contexto antes de invocarlo.

El historial y el resumen se separan por perfil y sesión; el regreso a un perfil
conserva su propio contexto. Se comprueban reinicio selectivo, sesiones web
distintas, estabilidad entre reruns, limpieza de mensajes/consulta pendiente,
aislamiento CLI y correlación EP3 del perfil restrictivo.

La demo utiliza bases sintéticas nuevas y conserva cero notas y auditorías tras
POSPONER. La evaluación EP3 ejerce, por separado, los casos controlados de
confirmación, expiración e idempotencia. No se afirma una escritura en un ITSM
productivo ni una nueva confirmación con proveedor real.

## Calidad y mediciones

La evaluación nueva devuelve 1,0 en acierto documental (9 muestras), exactitud de
hechos (8), restricciones (26) y consistencia entre variantes (18). Son referencias
controladas con modelo/vectores simulados. No equivalen a precisión generativa de
Groq ni corrigen los límites medidos del RAG con Hugging Face real.

Los seis pares nuevos del Notebook son una demostración breve. Sus duraciones,
dispersión y deltas están en el JSON; no se mezclan con los treinta pares de
noviembre. La validación de kernel se ejecutó durante la regresión, por lo que
esas duraciones tampoco constituyen una medición de rendimiento aislada.
Los tokens ausentes son desconocidos, no consumo cero medido del proveedor.

## Entorno, procedencia y límites

- Python 3.12.6 de 64 bits; entorno de aplicación existente.
- Herramientas opcionales Jupyter instaladas en una carpeta ignorada del worktree,
  sin modificar el entorno original: nbformat 5.11.1, nbclient 0.10.4 e ipykernel 7.4.0.
- El cuaderno versionado contiene 19 celdas en total y no tiene salidas guardadas.
- El resumen conserva 74 huellas de fuentes Python y la huella del Notebook,
  contrastadas con los bytes evaluados; excluye entorno, rutas personales,
  transcripciones, datos privados y secretos.
- `base_git` identifica `master` antes del commit EFT. No se atribuye la ejecución
  a un commit todavía inexistente; las huellas identifican el código probado.
- Permanecen advertencias de deprecación de `RunnableWithMessageHistory` en la
  versión instalada. No se migra de framework en esta corrección mínima.
- No se llamó a Groq ni se midió su disponibilidad, cuota, consumo o calidad actual.
- Pendientes: Colab, aceptación docente, capturas auténticas, PDF y defensa del equipo.

Comandos reproducibles y reglas de autorización:
[preparación EFT](../eft_preparacion.md). Los reportes locales completos incluyen
JUnit y el Notebook ejecutado; las bases sintéticas e informes crudos quedan fuera de Git.
