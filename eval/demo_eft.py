"""Demostración EFT offline: reutiliza el agente EP2 y los dobles existentes de EP3.

Solo crea datos sintéticos en una carpeta nueva. No construye modelos de proveedor.
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stdout
from datetime import datetime, timezone
import gc
import io
import json
import os
from pathlib import Path

from eval.aislamiento_ep3 import Aislamiento, configurar_offline
from eval.check_ep3_regression import artefactos, codigo_actual

RAIZ = Path(__file__).resolve().parents[1]


def ejecutar(salida: Path) -> dict:
    configurar_offline()
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    salida = Path(salida).resolve()
    salida.mkdir(parents=True, exist_ok=False)
    antes = artefactos()
    with Aislamiento(RAIZ) as guardia:
        from langchain_core.messages import AIMessage
        from data.seed_db import crear_base
        from eval.escenarios_ep3 import ModeloSimulado, TICKET, llamada, recuperador
        from src import config
        from src.ep2.agente import AgenteEP2
        from src.ep2.almacenamiento import AlmacenEP2
        from src.ep2.cli import resolver_confirmaciones
        from src.ep2.contratos import ContextoEjecucion
        from src.ep2.herramientas import HerramientasEP2
        from src.ep2.memoria import MemoriaEP2
        from src.retriever import ConectorITSM

        simulador = salida / "simulador"
        simulador.mkdir()
        ruta_itsm = simulador / "itsm.db"
        with redirect_stdout(io.StringIO()):
            crear_base(ruta_itsm)
        gc.collect()
        itsm_antes = ruta_itsm.read_bytes()
        contexto = ContextoEjecucion(usuario_id="eft_demo", sesion_id="controlada", perfil="agente")
        rag = recuperador()

        def agente(respuestas):
            almacen = AlmacenEP2(simulador / "ep2")
            servicio = HerramientasEP2(contexto, almacen, ConectorITSM(ruta_itsm))
            return AgenteEP2(servicio, llm=ModeloSimulado(responses=respuestas), recuperador=rag)

        primero = agente([
            llamada("consultar_ticket", ticket_id=TICKET),
            llamada("consultar_sla", prioridad="P2"),
            llamada("buscar_procedimiento", consulta="KB-RED-02"),
        ])
        inicial = primero.responder(f"Consulta ticket {TICKET}, su SLA y recupera el procedimiento KB-RED-02.")

        # Instancias nuevas y la misma SQLite: se reutiliza la persistencia real,
        # sin reenviar el historial ni restaurar capacidades de confirmación.
        segundo = agente([
            llamada("consultar_ticket", ticket_id=TICKET),
            llamada("consultar_sla", prioridad="P2"),
            llamada("analizar_incidente", ticket_id=TICKET),
            llamada("buscar_procedimiento", consulta="KB-RED-02"),
            llamada("registrar_nota_ticket", ticket_id=TICKET, texto="Seguimiento sintético EFT."),
        ])
        recuperada = segundo.memoria.recuperar()
        adaptada = segundo.responder(
            "Ahora varios usuarios de la sucursal están afectados por la VPN. "
            "Reevalúa el impacto de ese ticket y propón una nota de seguimiento."
        )
        with redirect_stdout(io.StringIO()):
            resolver_confirmaciones(segundo, adaptada, leer=lambda _: "POSPONER")

        tercero = agente([AIMessage(content="Estado recuperado de la memoria controlada.")])
        reabierta = tercero.memoria.recuperar()
        retomada = tercero.responder("Muestra el plan recuperado sin ejecutar herramientas.")
        otro_contexto = contexto.model_copy(update={"sesion_id": "otra_sesion"})
        otra_memoria = MemoriaEP2(AlmacenEP2(simulador / "ep2"), otro_contexto).recuperar()
        with tercero.servicio.almacen._conexion() as conexion:
            notas = conexion.execute("SELECT COUNT(*) FROM notas").fetchone()[0]
            auditorias = conexion.execute("SELECT COUNT(*) FROM auditoria").fetchone()[0]

        def vista(respuesta):
            plan = respuesta.plan_final
            return {
                "estado": respuesta.estado,
                "herramientas": [{"nombre": t.nombre, "estado": t.estado, "codigo": t.codigo}
                                 for t in respuesta.herramientas],
                "plan_id": str(plan.id) if plan else None,
                "revision": plan.revision if plan else None,
                "prioridad_registrada": plan.prioridad_registrada if plan else None,
                "pasos": [{"herramienta": p.herramienta, "prioridad": p.prioridad,
                           "estado": p.estado, "dependencias": list(p.dependencias)}
                          for p in plan.pasos] if plan else [],
                "fuentes": list(respuesta.fuentes),
                "propuestas_pendientes": len(respuesta.confirmaciones),
            }

        comprobaciones = {
            "consulta_inicial_ok": inicial.estado == "ok",
            "ticket_recuperado_en_nueva_instancia": recuperada.ticket_activo == TICKET,
            "mismo_plan_recuperado": bool(recuperada.plan and inicial.plan_final
                                          and recuperada.plan.id == inicial.plan_final.id),
            "replanificacion_y_propuesta": adaptada.estado == "requiere_confirmacion"
                                         and adaptada.plan_final.id == inicial.plan_final.id
                                         and adaptada.plan_final.revision > inicial.plan_final.revision,
            "plan_persistido_tras_posponer": bool(reabierta.plan and reabierta.plan.id == adaptada.plan_final.id),
            "retoma_sin_herramientas_ni_autorizaciones": retomada.estado == "ok"
                                                       and not retomada.herramientas and not retomada.confirmaciones,
            "otra_sesion_sin_hechos_ni_plan": not otra_memoria.hechos and otra_memoria.plan is None,
            "posponer_sin_notas_ni_auditorias": notas == auditorias == 0,
            "itsm_sintetico_intacto": ruta_itsm.read_bytes() == itsm_antes,
        }
        reporte = {
            "version": 1, "tipo_ejecucion": "simulada",
            "fecha_utc": datetime.now(timezone.utc).isoformat(),
            "configuracion_rag": {"chunk_size": config.TAMANO_CHUNK, "chunk_overlap": config.SOLAPE_CHUNK,
                                  "top_k": config.TOP_K, "umbral_google": config.UMBRAL_SIMILITUD,
                                  "umbral_huggingface": config.UMBRAL_SIMILITUD_HF},
            "fases": {"inicial": vista(inicial), "impacto": vista(adaptada), "retoma": vista(retomada)},
            "comprobaciones": comprobaciones, "controles": guardia.controles,
            "fuentes_sha256": codigo_actual(),
            "limites": ["LLM y vectores guionados; no mide calidad generativa ni recuperación semántica real.",
                        "SQLite y FAISS locales reales, con datos sintéticos.",
                        "Reapertura entre instancias dentro de este proceso; no acredita reinicio entre procesos.",
                        "POSPONER no demuestra una escritura confirmada. No se restauran autorizaciones."],
        }
    reporte["artefactos_originales_intactos"] = antes == artefactos()
    reporte["aprobado"] = (all(comprobaciones.values()) and guardia.aprobado()
                           and reporte["artefactos_originales_intactos"])
    (salida / "demostracion.json").write_text(json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return reporte


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    reporte = ejecutar(parser.parse_args().salida)
    print(json.dumps({k: reporte[k] for k in ("aprobado", "tipo_ejecucion", "comprobaciones", "controles")},
                     ensure_ascii=False))
    return 0 if reporte["aprobado"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
