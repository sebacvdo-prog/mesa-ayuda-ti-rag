# EFT ISY0101 — Indicadores técnicos oficiales IE1–IE12

Fuente: redacción oficial suministrada por el equipo en esta sesión de trabajo,
14 de diciembre de 2026. El PDF completo de la pauta no está incorporado al repositorio.
Esta matriz reemplaza la correspondencia provisional de la auditoría; no reemplaza
la matriz IE1–IE10 de EP2 ni asigna una calificación.

| Indicador oficial | Evidencia técnica reutilizable | Alcance y pendiente |
|---|---|---|
| IE1: Formulación de prompts. | `src/prompts.py`, `docs/prompts.md`; lectura de P1/P2/P3 en el Notebook. | El equipo selecciona ejemplos y explica su aplicación. |
| IE2: Implementación de RAG con fuentes internas y externas. | `src/ingest.py`, `src/retriever.py`; seis documentos internos y tres resúmenes externos. | Son fuentes locales; no hay actualización web automática. La demo usa vectores simulados. Calibración real en `docs/evidencias/calibracion_embeddings_locales.md`. |
| IE3: Arquitectura LLM, recuperación y control de contexto. | `docs/arquitectura.md`, `docs/pipeline.md`, `src/ep2/contexto.py`; contratos y memoria. | Integrar un diagrama EFT y describir límites de contexto/retención. |
| IE4: Justificación de decisiones de diseño. | Código, alternativas y mediciones documentadas. | Debe elaborarla y defenderla el equipo; este material solo aporta evidencias. |
| IE5: Herramientas de consulta, escritura y razonamiento. | Seis herramientas de `src/ep2/agente.py`; confirmación en `herramientas.py`; pruebas SQLite temporales. | Triage por reglas, sin diagnóstico de infraestructura. La demo pospone la nota; la evaluación EP3 prueba confirmación/idempotencia en un simulador. |
| IE6: Memoria y recuperación de contexto. | Memoria EP1 aislada por sesión/perfil; SQLite EP2; `eval/demo_eft.py`. | Demo nueva entre instancias. Evidencia histórica entre procesos separada en `docs/evidencias/ep2_memoria_real.md`. |
| IE7: Planificación y decisiones adaptativas. | `src/ep2/planificacion.py`, pruebas y fases inicial/impacto/retoma del Notebook. | Modelo guionado en la demo; planes y transiciones son los módulos de producción. |
| IE8: Documentación de la orquestación. | `docs/arquitectura.md`, etapas EP2, `docs/ep3_arquitectura_metricas.md`, `docs/eft_preparacion.md`. | Consolidar selección de diagramas para el PDF EFT. |
| IE9: Métricas de precisión, latencia y consistencia. | Dataset EP1, calibración HF, evaluación/benchmark EP3 y Notebook. | Separar calidad controlada, recuperación local e inferencia real. No hay corrida real EP3 nueva. |
| IE10: Análisis de registros y trazabilidad. | Contratos EP3, dashboard de solo lectura, `docs/evidencias/ep3_hallazgos.md`. | Seleccionar trazas y capturas auténticas; no presentar registros históricos como una ejecución nueva. |
| IE11: Protocolos de seguridad y uso responsable. | Guardarraíles, autorización SQL EP1, aislamiento de memoria, control humano EP2, contratos EP3 y pruebas EFT. | Los perfiles siguen siendo declarados por la aplicación; no hay autenticación empresarial. |
| IE12: Propuestas de mejora fundamentadas. | Calibración, benchmark y hallazgos con sus límites. | El equipo formula las propuestas, su relación con mediciones y cómo comprobarlas. |

El Notebook no reemplaza el informe PDF, la defensa individual ni las justificaciones,
conclusiones o reflexiones personales. Extensión del informe, aceptación de imports
desde módulos, Colab y exigencia de nuevas ejecuciones reales requieren confirmación docente.
