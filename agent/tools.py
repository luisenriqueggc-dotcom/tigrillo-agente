# agent/tools.py — Herramientas del agente de 3TristesTigres
# Generado por AgentKit

"""
Herramientas específicas para 3TristesTigres.
Funciones de apoyo para: FAQ, calificación de leads, recopilación de pedidos
y búsqueda en archivos de conocimiento.
"""

import os
import yaml
import logging
from datetime import datetime

logger = logging.getLogger("agentkit")


def cargar_info_negocio() -> dict:
    """Carga la información del negocio desde business.yaml."""
    try:
        with open("config/business.yaml", "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.error("config/business.yaml no encontrado")
        return {}


def obtener_horario() -> dict:
    """Retorna el horario de atención y si está abierto ahora."""
    info = cargar_info_negocio()
    horario = info.get("negocio", {}).get("horario", "No disponible")

    # Verificar si está en horario de atención (lunes-viernes 10-18, sábados 10-14)
    ahora = datetime.now()
    dia_semana = ahora.weekday()  # 0=lunes, 6=domingo
    hora_actual = ahora.hour

    esta_abierto = False
    if dia_semana < 5:  # lunes a viernes
        esta_abierto = 10 <= hora_actual < 18
    elif dia_semana == 5:  # sábado
        esta_abierto = 10 <= hora_actual < 14

    return {
        "horario": horario,
        "esta_abierto": esta_abierto,
        "dia": ahora.strftime("%A"),
        "hora": ahora.strftime("%H:%M"),
    }


def buscar_en_knowledge(consulta: str) -> str:
    """
    Busca información relevante en los archivos de /knowledge.
    Retorna el contenido más relevante encontrado.
    """
    resultados = []
    knowledge_dir = "knowledge"

    if not os.path.exists(knowledge_dir):
        return "No hay archivos de conocimiento disponibles."

    for archivo in os.listdir(knowledge_dir):
        ruta = os.path.join(knowledge_dir, archivo)
        if archivo.startswith(".") or not os.path.isfile(ruta):
            continue
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
                if consulta.lower() in contenido.lower():
                    resultados.append(f"[{archivo}]: {contenido[:500]}")
        except (UnicodeDecodeError, IOError):
            continue

    if resultados:
        return "\n---\n".join(resultados)
    return "No encontré información específica sobre eso en mis archivos."


# ── Calificación de leads ────────────────────────────────────

def registrar_lead(telefono: str, nombre: str, interes: str) -> dict:
    """
    Registra un nuevo lead con su información básica.

    Args:
        telefono: Número del cliente
        nombre: Nombre o alias del cliente
        interes: Descripción del proyecto o producto de interés

    Returns:
        Confirmación del registro
    """
    logger.info(f"Nuevo lead registrado — Tel: {telefono} | Nombre: {nombre} | Interés: {interes}")
    return {
        "registrado": True,
        "telefono": telefono,
        "nombre": nombre,
        "interes": interes,
        "fecha": datetime.now().isoformat(),
    }


# ── Recopilación de información de pedido ───────────────────

def validar_info_pedido(info: dict) -> dict:
    """
    Verifica qué campos del pedido ya se tienen y cuáles faltan.

    Args:
        info: Diccionario con la información recopilada hasta ahora

    Returns:
        Diccionario con campos completos e incompletos
    """
    campos_requeridos = [
        "tipo_pieza",       # Qué quiere hacer
        "material",         # En qué material
        "medidas",          # Dimensiones aproximadas
        "cantidad",         # Cuántas piezas
        "fecha_entrega",    # Cuándo lo necesita
        "presupuesto",      # Cuánto tiene en mente
    ]

    campos_opcionales = [
        "tiene_diseno",     # Si ya tiene archivo de diseño
        "descripcion",      # Descripción adicional del proyecto
    ]

    completos = [c for c in campos_requeridos if info.get(c)]
    faltantes = [c for c in campos_requeridos if not info.get(c)]

    return {
        "completo": len(faltantes) == 0,
        "campos_completos": completos,
        "campos_faltantes": faltantes,
        "porcentaje": int(len(completos) / len(campos_requeridos) * 100),
    }


def formatear_resumen_pedido(info: dict) -> str:
    """
    Genera un resumen legible de la información del pedido recopilada.

    Args:
        info: Diccionario con los datos del pedido

    Returns:
        Texto formateado con el resumen del pedido
    """
    lineas = ["📋 *Resumen de tu proyecto:*\n"]

    campos_labels = {
        "tipo_pieza": "Tipo de pieza",
        "material": "Material",
        "medidas": "Medidas",
        "cantidad": "Cantidad",
        "fecha_entrega": "Fecha de entrega",
        "presupuesto": "Presupuesto estimado",
        "tiene_diseno": "¿Tiene diseño?",
        "descripcion": "Descripción adicional",
    }

    for campo, label in campos_labels.items():
        valor = info.get(campo)
        if valor:
            lineas.append(f"• *{label}:* {valor}")

    lineas.append("\n¿Todo correcto? El equipo te contactará pronto con una cotización. 🐯")
    return "\n".join(lineas)
