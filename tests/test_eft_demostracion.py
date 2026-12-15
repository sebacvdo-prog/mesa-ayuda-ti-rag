"""Comprueba comportamiento de la demo reutilizada, sin ejecutar proveedores."""
import json
import pytest
from eval.demo_eft import ejecutar


def test_demostracion_recupera_y_adapta_plan_sin_escritura_confirmada(tmp_path):
    salida = tmp_path / "demo"
    reporte = ejecutar(salida)
    assert reporte["aprobado"], reporte["comprobaciones"]
    assert reporte["tipo_ejecucion"] == "simulada"
    impacto = reporte["fases"]["impacto"]
    assert [h["nombre"] for h in impacto["herramientas"]] == [
        "consultar_ticket", "consultar_sla", "analizar_incidente", "buscar_procedimiento", "registrar_nota_ticket"
    ]
    assert reporte["fases"]["retoma"]["herramientas"] == []
    assert json.loads((salida / "demostracion.json").read_text(encoding="utf-8"))["aprobado"]
    # Una segunda ejecución no puede sobrescribir bases ni evidencia previa.
    with pytest.raises(FileExistsError):
        ejecutar(salida)
