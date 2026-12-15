# EFT ISY0101 — Seguridad EP1 y demostración offline

Equipo: Sebastián Acevedo y Luis Hurtubia. Esta documentación describe cambios
técnicos y reproducción; no redacta justificaciones ni conclusiones académicas.
Los doce indicadores suministrados están en [eft_trazabilidad.md](eft_trazabilidad.md).

## Base Git y alcance

Comparación remota del 14 de diciembre de 2026, después de `git fetch origin --no-tags`:

| Referencia | Commit observado | Relación |
|---|---|---|
| `master` local original | `8d248c3` | Dos commits detrás del `master` remoto. No se modificó. |
| `origin/codex/ep3-observabilidad` | `fad3855` | Incluye EP3; ya integrado en `origin/master`. |
| `origin/master` | `cb098fa` | Merge de PR #1; un commit después de EP3, con el mismo árbol de archivos. |

La rama `codex/eft-demostracion-seguridad` parte de `origin/master` y se trabaja
en un worktree separado. El checkout original, sus datos y las evidencias previas
se conservan. No se fusiona automáticamente el PR EFT.

## Autorización SQL EP1

Propuesta aprobada por el usuario antes de implementarla: aplicar la regla existente
de EP2 y mantener las funciones del perfil `agente`.

| Perfil normalizado | SLA | Tickets | Directorio y CMDB |
|---|---|---|---|
| `agente` explícito | Permitido | Permitido | Permitido |
| `usuario_final`, desconocido o ausente | Permitido | No se consulta | No se consulta |

`AsistenteMesaAyuda.responder()` transmite el perfil a
`consultar_datos_estructurados()`. Esta última aplica el control **antes** de
invocar métodos SQL restringidos; no depende del prompt ni de ocultar la respuesta.
Las consultas de agente y el SQL parametrizado se conservan. Si no hay contexto
permitido ni SLA disponible, continúa el corte previo al modelo por `sin_contexto`.

Cambio de API: una invocación directa sin perfil ahora usa `usuario_final`.
Los clientes que necesiten consultar tickets/directorio/CMDB deben declarar
`perfil="agente"`. Las interfaces existentes ya transmiten el perfil seleccionado.
El conector de bajo nivel sigue siendo un componente interno de confianza;
no autentica usuarios. Seleccionar `agente` en una CLI local no equivale a un login.

## Aislamiento de memoria EP1

- El historial y su resumen se identifican por la tupla `(session_id, perfil_normalizado)`.
- LangChain recibe ambos campos configurables; no se reutiliza el historial de agente
  en una consulta de usuario final, aunque el identificador de sesión sea el mismo.
- Volver al perfil anterior permite continuar su propio contexto; cambiar perfil no
  copia mensajes ni resumen. `reiniciar(session_id)` limpia los dos perfiles de esa
  sesión y conserva las demás sesiones.
- Streamlit genera un UUID por sesión web y lo mantiene entre reruns. El asistente
  cacheado puede compartirse sin usar el antiguo identificador fijo `streamlit`.
- Al cambiar perfil se limpian los mensajes visibles y cualquier consulta pendiente.
- Cada conversación CLI recibe un ID propio. `/perfil` descarta la última respuesta
  usada por `/fuentes`; `/reiniciar` opera sobre esa conversación.
- EP3 normaliza el perfil de EP1 antes de correlacionar su telemetría.

El código EP2 de memoria/planificación y las bases existentes no se migran.
La memoria EP1 sigue siendo de proceso; no incorpora almacenamiento persistente nuevo.

## Notebook demostrativo

[notebooks/EFT_demostracion.ipynb](../notebooks/EFT_demostracion.ipynb) contiene
estructura, corpus, lectura de prompts/configuración, herramientas, recuperación
de memoria, adaptación del plan, métricas, trazas y evidencia histórica.

Reutiliza `eval/demo_eft.py`, que solo compone servicios existentes de EP2 y los
dobles de `eval/escenarios_ep3.py`; no replica el agente. Después ejecuta
`eval.evaluate_ep3` y lee la base mediante `src.ep3.lectura.cargar()`.

Las nuevas corridas son **simuladas**. FAISS/SQLite son locales reales; el LLM y
los vectores son guionados. La demo de memoria abre nuevas instancias sobre la
misma SQLite, dentro de un proceso; no es evidencia nueva de reinicio entre procesos.
La nota se pospone, y una sesión diferente se comprueba vacía. La evaluación EP3
incluye comprobaciones controladas de confirmación, expiración e idempotencia.

Cada Run All crea `.cache/eft/notebook-<uuid>/`. Los subprocesos excluyen claves
del entorno, desactivan carga de `.env`, trazabilidad externa y descargas; sus
evaluadores bloquean red/DNS. No se llama a Groq. Se conservan las nuevas bases
sintéticas y los resultados locales. No ejecutar el generador de datos sobre
`data/itsm.db` ni reconstruir el índice para usar este Notebook.

El `.ipynb` versionado no contiene salidas ni rutas personales. Las salidas de una
ejecución de kernel se conservan fuera de Git. Cada tabla histórica mantiene su
fecha/origen; no se actualizan ni sobrescriben las evidencias anteriores.

## Ejecución reproducible en Windows

Desde la raíz, con Python 3.12. Si ya hay entorno, usarlo; no recrearlo ni copiar `.env`.
En una instalación nueva, crear primero `.venv` e instalar `requirements.txt`.
Las instalaciones descargan paquetes; la ejecución de la demo no requiere red.

```powershell
$pyEFT = '.\.venv\Scripts\python.exe'
& $pyEFT -m pip install -r requirements.txt
& $pyEFT -m pip install -r requirements-notebook.txt
& $pyEFT -m notebook notebooks/EFT_demostracion.ipynb
```

En otro checkout/worktree, `$pyEFT` puede ser la ruta absoluta de un entorno
existente compatible. Verificar el intérprete seleccionado en Jupyter. Reiniciar
kernel y ejecutar todas las celdas en orden. No se instalan paquetes desde celdas.

Para validar con un kernel real sin sobrescribir el cuaderno fuente ni registrar
un kernel global:

```powershell
$runEFT = Get-Date -Format 'yyyyMMdd-HHmmss'
& $pyEFT -B -m eval.check_eft_notebook --salida ".cache/eft/kernel-$runEFT"
```

Se conservan `resultado.json` y `EFT_demostracion_ejecutada.ipynb` en esa carpeta.
El reporte distingue ejecución de kernel de aceptación visual manual. Jupyter
utiliza comunicación local entre procesos; las evaluaciones de aplicación siguen
aisladas de servicios externos.

Para pruebas y demostración sin instalar Jupyter:

```powershell
$runEFT = Get-Date -Format 'yyyyMMdd-HHmmss'
& $pyEFT -B -m eval.check_ep3_regression --salida ".cache/eft/pruebas-$runEFT"
& $pyEFT -B -m eval.demo_eft --salida ".cache/eft/demo-$runEFT"
```

Cada salida debe ser nueva. Comprobar `$LASTEXITCODE` después de cada proceso.
`requirements-notebook.txt` es opcional; la suite principal no necesita Jupyter.
El notebook muestra el comando del dashboard apuntando a la base que acaba de crear.
No inicia el servidor automáticamente ni genera capturas.

## Pruebas específicas y límites

`tests/test_eft_seguridad_ep1.py` prueba bloqueo SQL previo a la lectura, acceso
SLA, perfiles desconocidos/ausentes, continuidad de agente, historial/resumen por
perfil y sesión, reinicio selectivo, UUID web, limpieza visual y sesiones CLI.
Usa SQLite temporal, modelos guionados y Streamlit AppTest; no invoca proveedores.
`tests/test_eft_demostracion.py` verifica reapertura, adaptación y que una nueva
ejecución no sobrescriba la evidencia existente. Los resultados de esta etapa
se registran en `docs/evidencias/eft_validacion.md` cuando se hayan ejecutado.

La regresión en un worktree sin datos locales detectó que una prueba previa de
integración EP2 dependía del argumento de ruta SQL fijado al importar el conector.
La prueba ahora inyecta explícitamente su conector temporal; no se modifica el
evaluador real ni el agente EP2 para compensar esa dependencia del entorno.

Pendientes: aceptación docente del Notebook modular, prueba en Colab, capturas
auténticas, informe PDF, validación visual del equipo y ejecución real EP3 si la
pauta la requiere. No se corrigen en esta etapa los límites de recuperación
documental ni el alcance del juez EP1; permanecen documentados por la auditoría.
El enmascarado por patrones no es anonimización universal ni autenticación empresarial.

Referencias de ejecución de cuadernos: [NBClient](https://nbclient.readthedocs.io/en/latest/client.html)
y [kernels IPython](https://ipython.readthedocs.io/en/stable/install/kernel_install.html).
