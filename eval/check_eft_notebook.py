"""Ejecuta el Notebook EFT con un kernel real y conserva el resultado fuera de Git.

Requiere las dependencias opcionales de requirements-notebook.txt. No registra un
kernel global y no sobrescribe el Notebook fuente. Cada salida debe ser nueva.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import sys

from eval.check_ep3_regression import artefactos

RAIZ = Path(__file__).resolve().parents[1]


def ejecutar(salida: Path) -> dict:
    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager

    salida = salida.resolve()
    salida.mkdir(parents=True, exist_ok=False)
    fuente = RAIZ / "notebooks/EFT_demostracion.ipynb"
    antes = artefactos()
    huella = hashlib.sha256(fuente.read_bytes()).hexdigest()
    notebook = nbformat.read(fuente, as_version=4)
    nbformat.validate(notebook)
    carpeta_kernel = salida / "jupyter/kernels/eft-demo"
    carpeta_kernel.mkdir(parents=True)
    (carpeta_kernel / "kernel.json").write_text(json.dumps({
        "argv": [sys.executable, "-B", "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "EFT validación local", "language": "python",
    }), encoding="utf-8")
    gestor = KernelSpecManager(kernel_dirs=[str(carpeta_kernel.parent)], ensure_native_kernel=False)
    kernel = KernelManager(kernel_name="eft-demo", kernel_spec_manager=gestor)
    cliente = NotebookClient(notebook, km=kernel, timeout=300, allow_errors=False,
                             store_widget_state=False,
                             resources={"metadata": {"path": str(RAIZ / "notebooks")}})
    entorno = {k: v for k, v in os.environ.items()
               if not any(m in k.upper() for m in ("API_KEY", "TOKEN", "SECRET", "PASSWORD"))
               and not k.upper().startswith(("LANGCHAIN_", "LANGSMITH_", "EP3_"))}
    entorno.update({"PYTHON_DOTENV_DISABLED": "1", "PYTHONDONTWRITEBYTECODE": "1",
                    "PYTHONIOENCODING": "utf-8", "EP3_OBSERVABILIDAD": "0",
                    "IPYTHONDIR": str(salida / "ipython"),
                    "JUPYTER_RUNTIME_DIR": str(salida / "runtime"),
                    "MPLCONFIGDIR": str(salida / "matplotlib")})
    error = None
    try:
        cliente.execute(env=entorno)
    except Exception as exc:
        error = type(exc).__name__
    finally:
        if kernel.has_kernel:
            kernel.shutdown_kernel(now=True)
        if cliente.kc is not None:
            cliente.kc.stop_channels()
        nbformat.write(notebook, salida / "EFT_demostracion_ejecutada.ipynb")
    ejecutadas = [c for c in notebook.cells if c.cell_type == "code" and c.execution_count is not None]
    errores = sum(o.output_type == "error" for c in notebook.cells if c.cell_type == "code" for o in c.outputs)
    reporte = {
        "version": 1, "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "origen": "simulada", "kernel_real": True, "python": sys.version.split()[0],
        "dependencias": {p: metadata.version(p) for p in ("nbformat", "nbclient", "ipykernel")},
        "celdas_codigo": sum(c.cell_type == "code" for c in notebook.cells),
        "celdas_ejecutadas": len(ejecutadas), "errores_celda": errores, "error_ejecucion": error,
        "notebook_sha256": huella, "notebook_fuente_intacto": hashlib.sha256(fuente.read_bytes()).hexdigest() == huella,
        "artefactos_originales_intactos": antes == artefactos(),
        "limites": ["Validación de kernel, no aceptación visual manual ni prueba en Colab.",
                    "Las ejecuciones de aplicación son simuladas y bloquean red; Jupyter usa IPC local."],
    }
    reporte["aprobado"] = (error is None and errores == 0 and reporte["celdas_codigo"] == len(ejecutadas)
                           and reporte["notebook_fuente_intacto"] and reporte["artefactos_originales_intactos"])
    (salida / "resultado.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return reporte


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    reporte = ejecutar(parser.parse_args().salida)
    print(json.dumps(reporte, ensure_ascii=False))
    return 0 if reporte["aprobado"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
