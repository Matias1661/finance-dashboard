"""
Sync finance data to finance_data.json

Fuentes:
  - Movimientos: Notion (DB "Movimientos", via API REST)
  - Inversiones (capital, rendimiento %, ganancia, kpi): Notion (DB "Rendimiento
    Inversiones", via API REST). Migrado desde Google Sheets el 2026-07-10
    (auditoria 2026-07, fila 4) — ver docs/DECISIONS.md para el detalle y las
    limitaciones aceptadas (historial de capital arranca en diciembre 2024,
    el Sheet tenia desde marzo 2024; el % de rendimiento cambia respecto al
    valor historico del Sheet porque esa columna mezclaba depositos y
    rentabilidad real).
  - Benchmark (rendimiento_mensual.benchmark / .benchmark_acumulado):
    Yahoo Finance API publica (sin token), ticker IWDA.AS (iShares Core
    MSCI World UCITS ETF, EUR). Agregado 2026-07-10 (auditoria 2026-07,
    fila 8) — ver docs/DECISIONS.md.

Output finance_data.json:
  {
    "movimientos": [...],
    "inversiones": {
      "capital": [
        { "mes": "2025-07", "peerberry": 13011, "myinvestor": 4926 },
        ...
      ],
      "rendimiento": [
        { "mes": "2025-08", "peerberry": -9.80, "myinvestor": 0.76 },
        ...
      ],
      "ganancia": [
        { "mes": "2025-08", "peerberry": 32.58, "myinvestor": 14.20,
          "peerberry_aportes": 0, "myinvestor_aportes": null,
          "peerberry_capital": 4932.59, "myinvestor_capital": 14961 },
        ...
      ],
      "kpi": {
        "pct_ultimo_mes": 1.8, "pct_12m": 15.2,
        "ganancia_12m": 1650.4, "capital_actual": 20567.08,
        "por_plataforma": { "peerberry": {...}, "myinvestor": {...} }
      }
    }
  }

"ganancia", "kpi", "capital" y "rendimiento" vienen todos de la DB Notion
"Rendimiento Inversiones", agregando por mes calendario (fila Mensual si
existe; si no, suma de filas Semanales de Peerberry). "kpi" reemplaza el
antiguo "Ahorro real 12m": solo rentabilidad porcentual (ultimo mes y TWR 12m
compuesto) y ganancia en EUR — sin descomponer aportado, que requeria
reconciliar Movimientos y no era confiable (ver DECISIONS.md 2026-07-06).
"""

import os, json, re
import requests
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

NOTION_TOKEN               = os.environ["NOTION_TOKEN"]
NOTION_DATA_SOURCE_ID      = os.environ["NOTION_MOVIMIENTOS_DATA_SOURCE_ID"]
NOTION_RENDIMIENTO_DS_ID   = os.environ.get("NOTION_RENDIMIENTO_DATA_SOURCE_ID")
NOTION_PRESTAMOS_DS_ID     = os.environ.get("NOTION_PRESTAMOS_DATA_SOURCE_ID")
# DB "Amortizaciones anticipadas" (una fila por amortizacion parcial, con
# relacion a Prestamos). ID no sensible, mismo patron que Nominas. Ver
# docs/DECISIONS.md [2026-10-21] (amortizaciones anticipadas).
NOTION_AMORTIZACIONES_DS_ID = os.environ.get(
    "NOTION_AMORTIZACIONES_DATA_SOURCE_ID", "03d6c0a0-3bc5-4bc5-88b3-e26cad479e88")
# DB "Nominas" (detalle Empresa/Total por recibo). ID no sensible (no es un
# secret real de acceso, es solo el identificador de la data source), por eso
# se hardcodea con fallback en vez de requerir un nuevo secret de GitHub
# Actions. Ver docs/DECISIONS.md, auditoria orden 9.
NOTION_NOMINAS_DS_ID       = os.environ.get(
    "NOTION_NOMINAS_DATA_SOURCE_ID", "19833ce5-0e68-8121-8f95-000bddffaaea")
# DB "Tarjetas de Credito Revolving" (Nombre/Tarjeta/Contrato/saldo por
# periodo). ID no sensible, mismo patron que Nominas (no requiere secret
# nuevo de GitHub Actions). Ver docs/DECISIONS.md [2026-09-02].
NOTION_TARJETAS_DS_ID      = os.environ.get(
    "NOTION_TARJETAS_CREDITO_DATA_SOURCE_ID", "7ca19b93-347f-4cbf-8dde-753d16babf77")
# DB "Operaciones Tarjetas de Credito" (una fila por operacion individual:
# compra, fraccionada o disposicion revolving). ID no sensible, mismo patron
# que Tarjetas de Credito Revolving. Ver docs/DECISIONS.md [2026-09-03].
NOTION_TARJETAS_OPS_DS_ID  = os.environ.get(
    "NOTION_TARJETAS_OPERACIONES_DATA_SOURCE_ID", "a7826aab-f105-4096-91f5-27903d97d60c")
NOTION_VERSION             = "2025-09-03"

# Normalizacion de nombre de empresa: la DB Nominas tiene variantes de
# mayusculas/tipeo para la misma empresa (ej. "VALEO ESPAÑA, S.A.U." vs
# "Valeo España, S.A.U.", "LUZUTANIAESP GROUP SLU" vs "LUZUTANIAES GROUP SLU").
_EMPRESA_NORMALIZADA = {
    "valeo espana, s.a.u.": "Valeo España, S.A.U.",
    "between technology s.l": "Between Technology S.L",
    "luzutaniaesp group slu": "Luzutania Group SLU",
    "luzutaniaes group slu": "Luzutania Group SLU",
    "ford argentina s.c.a.": "Ford Argentina S.C.A.",
}

def _normalizar_empresa(nombre):
    if not nombre:
        return nombre
    key = nombre.strip().lower()
    return _EMPRESA_NORMALIZADA.get(key, nombre.strip())


# Corte del grafico de nomina: enero 2025 en adelante. Decision del usuario
# 2026-07-14 (ver docs/DECISIONS.md): despues de ver el historico completo
# 2022-2026 con Ford/Valeo/mudanza/paro estimados, se prefirio una solucion
# intermedia -- arrancar en enero 2025 (ya con datos mayormente reales:
# paro real ene-feb, paro+primer pago Between en marzo, resto 100% real) y
# dejar Ford/Valeo solo como referencia textual fuera del grafico, no como
# datos graficados.
NOMINA_INICIO = "2025-01"

# Promedios de referencia (NO se grafican, solo para la nota de texto fija
# en el frontend). Ford: promedio simple de las 10 nominas convertidas
# (blue->EUR). Valeo: pagaba 14 pagas/ano (2 pagas extra) -- el promedio
# mensual equivalente es 14 * paga_normal / 12, no la paga normal sola.
FORD_PROMEDIO_MENSUAL = 1115.47                      # promedio simple, sin pagas extra
_VALEO_PAGA_NORMAL = 1680.56                         # promedio de las nominas reales conocidas de Valeo 2024
VALEO_PROMEDIO_MENSUAL = round(_VALEO_PAGA_NORMAL * 14 / 12, 2)  # ~1960.65, 14 pagas/ano

# 2025-03: ultimo pago de paro (477.14) + primer pago parcial de Between
# Technology (539.80), verificados en Movimientos. Se reemplaza el total
# para no perder el componente de paro que la DB Nominas no registra.
HISTORICO_MANUAL = {
    "2025-03": {"monto": round(477.14 + 539.80, 2), "empresa": "Between Technology S.L", "estimado": False}
}


def etapa_for_month(mes, empresa):
    """Banda/etapa de vida para el sombreado de fondo del grafico de nomina.
    Se calcula por rango de fechas fijo (eventos historicos ya cerrados) y,
    fuera de esos rangos, por la empresa real del mes. Ver docs/DECISIONS.md,
    auditoria orden 9 (2026-07-14)."""
    if "2024-09" <= mes <= "2025-02":
        return "Paro"
    return empresa or "Sin nómina"


def fetch_movimientos_notion():
    """Lee todas las paginas de la data source Movimientos via API REST de Notion."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_DATA_SOURCE_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }

    results = []
    payload = {"page_size": 100}
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def fetch_rendimiento_inversiones_notion():
    """Lee todas las paginas de la DB Notion 'Rendimiento Inversiones' via API REST,
    sin filtrar por Periodo. Desde 2026-07-06, Peerberry se carga como filas
    Semanales (un reporte real por lunes) y MyInvestor como Mensual; el filtro
    anterior por Periodo=Mensual descartaba las semanas de Peerberry, que ahora
    son la fuente primaria para meses sin backfill Mensual (ver DECISIONS.md)."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_RENDIMIENTO_DS_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }
    payload = {"page_size": 100}

    results = []
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def fetch_nominas_notion():
    """Lee todas las paginas de la DB Notion 'Nominas' via API REST."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_NOMINAS_DS_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }
    payload = {"page_size": 100}

    results = []
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def fetch_prestamos_notion():
    """Lee todas las paginas de la DB Notion 'Prestamos' via API REST."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_PRESTAMOS_DS_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }
    payload = {"page_size": 100}

    results = []
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def fetch_amortizaciones_notion():
    """Lee todas las paginas de la DB Notion 'Amortizaciones anticipadas' via API REST."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_AMORTIZACIONES_DS_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }
    payload = {"page_size": 100}

    results = []
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def build_amortizaciones(pages):
    """Agrupa las amortizaciones anticipadas por id de pagina del prestamo
    (relacion 'Préstamo'). Devuelve {prestamo_id: [ {...}, ... ]} ordenado por
    fecha. El cliente (computeAmortizacion) las aplica sobre el cuadro."""
    def _number(props, key):
        return (props.get(key) or {}).get("number")

    def _date(props, key):
        d = (props.get(key) or {}).get("date")
        return d.get("start") if d else None

    def _select(props, key):
        s = (props.get(key) or {}).get("select")
        return s.get("name") if s else None

    out = {}
    for p in pages:
        props = p.get("properties", {})
        fecha = _date(props, "Fecha")
        importe = _number(props, "Importe amortizado")
        if not fecha or not importe:
            continue
        rel = (props.get("Préstamo") or {}).get("relation", [])
        for r in rel:
            pid = (r.get("id") or "").replace("-", "")
            out.setdefault(pid, []).append({
                "fecha": fecha,
                "importe": importe,
                "intereses": _number(props, "Intereses liquidados"),
                "comision": _number(props, "Comisión"),
                "total_liquidado": _number(props, "Total liquidado"),
                "tipo": _select(props, "Tipo"),
                "nueva_cuota": _number(props, "Nueva cuota"),
                "capital_tras": _number(props, "Capital pendiente tras amortización"),
                "vencimientos_pendientes": _number(props, "Vencimientos pendientes"),
            })
    for pid in out:
        out[pid].sort(key=lambda a: a["fecha"])
    return out


def build_prestamos(pages, amortizaciones=None):
    """Convierte las paginas de la DB Notion 'Prestamos' en una lista de dicts
    para finance_data.json. El cuadro de amortizacion y el capital pendiente
    NO se calculan aqui: se derivan en el cliente (js/app.js,
    computeAmortizacion()) a partir de capital_inicial/tin/cuota_mensual/
    fecha_inicio, para evitar tener que sincronizar cientos de filas de cuotas.
    Excluye prestamos con Estado = Cancelado. Cada prestamo lleva la lista
    'amortizaciones_anticipadas' (DB 'Amortizaciones anticipadas') y
    'cuota_mensual' sigue siendo la cuota original del contrato."""
    amortizaciones = amortizaciones or {}

    def _title(props, key):
        arr = (props.get(key) or {}).get("title", [])
        return "".join(t.get("plain_text", "") for t in arr)

    def _text(props, key):
        arr = (props.get(key) or {}).get("rich_text", [])
        return "".join(t.get("plain_text", "") for t in arr)

    def _number(props, key):
        return (props.get(key) or {}).get("number")

    def _date(props, key):
        d = (props.get(key) or {}).get("date")
        return d.get("start") if d else None

    def _select(props, key):
        s = (props.get(key) or {}).get("select")
        return s.get("name") if s else None

    out = []
    for p in pages:
        props = p.get("properties", {})
        estado = _select(props, "Estado")
        if estado == "Cancelado":
            continue

        pid = (p.get("id") or "").replace("-", "")
        out.append({
            "nombre": _title(props, "Nombre"),
            "entidad": _text(props, "Entidad"),
            "capital_inicial": _number(props, "Capital inicial"),
            "cuota_mensual": _number(props, "Cuota mensual"),
            "tin": _number(props, "TIN"),
            "plazo_meses": _number(props, "Plazo meses"),
            "dia_cobro": _number(props, "Día de cobro"),
            "fecha_inicio": _date(props, "Fecha inicio"),
            "fecha_fin": _date(props, "Fecha fin"),
            "numero_prestamo": _text(props, "Nº préstamo"),
            "finalidad_declarada": _text(props, "Finalidad declarada"),
            "uso_real": _select(props, "Uso real"),
            "estado": estado,
            "notas": _text(props, "Notas"),
            "amortizaciones_anticipadas": amortizaciones.get(pid, []),
        })

    return out


def fetch_tarjetas_credito_notion():
    """Lee todas las paginas de la DB Notion 'Tarjetas de Credito Revolving' via API REST."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_TARJETAS_DS_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }
    payload = {"page_size": 100}

    results = []
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def build_tarjetas_credito(pages):
    """Convierte las paginas de la DB Notion 'Tarjetas de Credito Revolving' en
    una lista de dicts (una fila por tarjeta por periodo de liquidacion) para
    finance_data.json. A diferencia de Prestamos (cuota fija, sistema frances
    calculado en cliente), estas son lineas revolving: el saldo aplazado se
    toma tal cual del extracto del banco (columna 'Aplazado proximo periodo'),
    no se recalcula con computeAmortizacion(). Ver docs/DECISIONS.md
    [2026-09-02]."""

    def _title(props, key):
        arr = (props.get(key) or {}).get("title", [])
        return "".join(t.get("plain_text", "") for t in arr)

    def _text(props, key):
        arr = (props.get(key) or {}).get("rich_text", [])
        return "".join(t.get("plain_text", "") for t in arr)

    def _number(props, key):
        return (props.get(key) or {}).get("number")

    def _date(props, key):
        return (props.get(key) or {}).get("date") or {}

    def _select(props, key):
        s = (props.get(key) or {}).get("select")
        return s.get("name") if s else None

    out = []
    for p in pages:
        props = p.get("properties", {})
        periodo = _date(props, "Periodo liquidación")
        out.append({
            "nombre": _title(props, "Nombre"),
            "tarjeta": _select(props, "Tarjeta"),
            "contrato": _text(props, "Contrato"),
            "periodo_inicio": periodo.get("start"),
            "periodo_fin": periodo.get("end"),
            "fecha_cargo": _date(props, "Fecha de cargo").get("start"),
            "cuota_mensual_elegida": _number(props, "Cuota mensual elegida"),
            "aplazado_anterior": _number(props, "Aplazado periodo anterior"),
            "operaciones_periodo": _number(props, "Operaciones del periodo"),
            "amortizacion": _number(props, "Amortización"),
            "intereses_periodo": _number(props, "Intereses del periodo"),
            "aplazado_proximo": _number(props, "Aplazado próximo periodo"),
            "cer": _number(props, "CER %"),
            "tin_mensual": _number(props, "TIN mensual %"),
            "tin_anual": _number(props, "TIN anual %"),
            "tae": _number(props, "TAE %"),
            "limite_inicial": _number(props, "Límite crédito inicial"),
            "limite_disponible": _number(props, "Límite disponible"),
            "fecha_proyectada_cierre": _date(props, "Fecha proyectada cierre deuda").get("start"),
            "fraccionado_pendiente": _number(props, "Fraccionado pendiente"),
            "notas": _text(props, "Notas"),
        })

    out.sort(key=lambda r: (r.get("tarjeta") or "", r.get("periodo_inicio") or ""))
    return out


def fetch_tarjetas_operaciones_notion():
    """Lee todas las paginas de la DB Notion 'Operaciones Tarjetas de Credito' via API REST."""
    url = f"https://api.notion.com/v1/data_sources/{NOTION_TARJETAS_OPS_DS_ID}/query"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Notion-Version": NOTION_VERSION,
        "Content-Type": "application/json"
    }
    payload = {"page_size": 100}

    results = []
    while True:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def build_tarjetas_operaciones(pages):
    """Convierte las paginas de la DB Notion 'Operaciones Tarjetas de Credito'
    en una lista de dicts (una operacion individual por tarjeta: compra,
    fraccionada o disposicion revolving) para finance_data.json. Una
    operacion es un evento unico (ej. una compra fraccionada a 10 cuotas
    genera UNA fila aqui, no una por cuota mensual) -- ver docs/DECISIONS.md
    [2026-09-03]."""

    def _title(props, key):
        arr = (props.get(key) or {}).get("title", [])
        return "".join(t.get("plain_text", "") for t in arr)

    def _text(props, key):
        arr = (props.get(key) or {}).get("rich_text", [])
        return "".join(t.get("plain_text", "") for t in arr)

    def _number(props, key):
        return (props.get(key) or {}).get("number")

    def _date(props, key):
        return (props.get(key) or {}).get("date") or {}

    def _select(props, key):
        s = (props.get(key) or {}).get("select")
        return s.get("name") if s else None

    out = []
    for p in pages:
        props = p.get("properties", {})
        out.append({
            "concepto": _title(props, "Concepto"),
            "tarjeta": _select(props, "Tarjeta"),
            "fecha_operacion": _date(props, "Fecha operación").get("start"),
            "importe": _number(props, "Importe"),
            "tipo": _select(props, "Tipo"),
            "cuotas": _text(props, "Cuotas"),
            "notas": _text(props, "Notas"),
        })

    out.sort(key=lambda r: (r.get("tarjeta") or "", r.get("fecha_operacion") or ""))
    return out


def build_nominas(pages, movimientos=None):
    """Agrega la DB Nominas por mes calendario (Empresa + suma de Total),
    excluye las filas de Ford Argentina (pesos, sin convertir -- se
    reemplazan por HISTORICO_MANUAL). Guarda "pagos" (cantidad) y "detalle"
    (lista de {empresa, monto} por cada pago del mes) para poder explicar
    meses con mas de un cobro (ej. cambio de empleador con solape) mostrando
    la descomposicion real, no solo un conteo.

    Para meses sin cobertura en la DB Nominas (Movimientos arranca antes,
    2024-12-01), se usa un fallback: sumar los movimientos de categoria
    Nomina de ese mes (cubre el paro real dic 2024-feb 2025, sin necesidad
    de hardcodear esos valores).

    Devoluciones de Hacienda (IRPF): Movimientos, categoria Nomina, Nota ==
    "IRPF", se suman al mes en que se cobraron, marcando irpf=True.

    Finalmente, HISTORICO_MANUAL reemplaza por completo los meses que no
    tienen ninguna fuente viva (Ford, mudanza, Valeo sin recibo, huecos de
    paro sin cobrar, marzo 2025 combinado) -- ver docs/DECISIONS.md,
    auditoria orden 9 (2026-07-14) y correcciones del mismo dia."""
    by_month = {}

    for page in pages:
        props = page.get("properties", {})
        fecha_prop = props.get("Fecha de pago", {}).get("date")
        fecha = fecha_prop["start"][:10] if fecha_prop and fecha_prop.get("start") else None
        if not fecha:
            continue

        empresa_title = props.get("Empresa", {}).get("title", [])
        empresa_raw = "".join(t.get("plain_text", "") for t in empresa_title).strip()
        empresa = _normalizar_empresa(empresa_raw)

        if empresa == "Ford Argentina S.C.A.":
            continue  # pesos, sin convertir -- ver HISTORICO_MANUAL

        total = props.get("Total", {}).get("number")
        if total is None:
            continue

        mes = fecha[:7]
        if mes not in by_month:
            by_month[mes] = {"monto": 0.0, "empresa": empresa, "irpf": False, "pagos": 0, "detalle": []}
        by_month[mes]["monto"] += total
        by_month[mes]["empresa"] = empresa  # ultima empresa vista en el mes
        by_month[mes]["pagos"] += 1
        by_month[mes]["detalle"].append({"empresa": empresa, "monto": round(total, 2)})

    # Fallback: meses sin cobertura en la DB Nominas, sumar Movimientos
    # categoria=Nomina (cubre el paro real dic 2024-feb 2025 sin hardcodear).
    # Se filtra ademas por Concepto (NOMINA o DESEMPLEO): en dic 2024 la
    # categoria "Nomina" quedo contaminada con movimientos ajenos
    # (transferencias, pago de tarjeta, venta de fondos) mal categorizados
    # durante la migracion inicial -- verificado 2026-07-14, ver DECISIONS.md.
    movimientos_por_mes = {}
    for mov in (movimientos or []):
        if mov.get("categoria") != "Nomina":
            continue
        concepto = (mov.get("concepto") or "").upper()
        if "NOMINA" not in concepto and "DESEMPLEO" not in concepto:
            continue
        fecha = mov.get("fecha")
        if not fecha:
            continue
        mes = fecha[:7]
        movimientos_por_mes.setdefault(mes, []).append(mov)

    # Cada entrada de detalle marca si es paro (concepto DESEMPLEO) y si es un
    # ingreso no habitual (Nota contiene "No habitual"); _nomina_habitual() usa
    # esas marcas. El paro nunca esta en la DB Nominas, asi que se suma tambien
    # en meses ya cubiertos por ella. Ver DECISIONS.md 2026-12-02.
    def _entrada_mov(m):
        e = {"empresa": None, "monto": round(m.get("monto") or 0, 2)}
        if "DESEMPLEO" in (m.get("concepto") or "").upper():
            e["tipo"] = "paro"
        if "NO HABITUAL" in (m.get("nota") or "").upper():
            e["habitual"] = False
        return e

    for mes, movs in movimientos_por_mes.items():
        no_irpf = [m for m in movs if (m.get("nota") or "").strip().upper() != "IRPF"]
        if mes in by_month:
            # ya cubierto por la DB Nominas: solo se agrega el paro
            paro = [m for m in no_irpf if "DESEMPLEO" in (m.get("concepto") or "").upper()]
            for m in paro:
                by_month[mes]["monto"] += m.get("monto") or 0
                by_month[mes]["pagos"] += 1
                by_month[mes]["detalle"].append(_entrada_mov(m))
            continue
        if not no_irpf:
            continue
        total = sum(m.get("monto") or 0 for m in no_irpf)
        by_month[mes] = {
            "monto": total, "empresa": None, "irpf": False,
            "pagos": len(no_irpf),
            "detalle": [_entrada_mov(m) for m in no_irpf]
        }

    # Nominas de la DB Nominas marcadas como no habituales en Movimientos
    # (Nota "No habitual", mismo mes e importe): su entrada de detalle lleva
    # habitual=False, igual que si vinieran del fallback de Movimientos. Caso
    # Segula 27/11/2026, ver DECISIONS.md 2026-12-04.
    for mes, movs in movimientos_por_mes.items():
        if mes not in by_month:
            continue
        no_hab = [round(m.get("monto") or 0, 2) for m in movs
                  if "NO HABITUAL" in (m.get("nota") or "").upper()]
        for e in by_month[mes]["detalle"]:
            if e.get("empresa") and e.get("habitual", True) and e["monto"] in no_hab:
                e["habitual"] = False
                no_hab.remove(e["monto"])

    # Devoluciones de Hacienda (IRPF): se suman al mes en que se cobraron.
    for mov in (movimientos or []):
        if mov.get("categoria") != "Nomina":
            continue
        nota = (mov.get("nota") or "").strip().upper()
        if nota != "IRPF":
            continue
        fecha = mov.get("fecha")
        if not fecha:
            continue
        mes = fecha[:7]
        monto = mov.get("monto") or 0
        if mes not in by_month:
            by_month[mes] = {"monto": 0.0, "empresa": None, "irpf": False, "pagos": 0, "detalle": []}
        by_month[mes]["monto"] += monto
        by_month[mes]["irpf"] = True

    # Overrides manuales: reemplazan por completo el mes (ver HISTORICO_MANUAL)
    for mes, override in HISTORICO_MANUAL.items():
        by_month[mes] = {
            "monto": override["monto"],
            "empresa": override["empresa"],
            "irpf": False,
            "pagos": 0,
            "detalle": [],
            "estimado": override["estimado"]
        }

    nominas = []
    for mes in sorted(by_month.keys()):
        if mes < NOMINA_INICIO:
            continue
        registro = by_month[mes]
        nominas.append({
            "mes": mes,
            "empresa": registro["empresa"],
            "monto": round(registro["monto"], 2),
            "irpf": registro["irpf"],
            "pagos": registro["pagos"],
            "detalle": registro["detalle"],
            "estimado": registro.get("estimado", False),
            "etapa": etapa_for_month(mes, registro["empresa"])
        })

    return nominas


def _extract_rendimiento_row(page):
    """Extrae los campos relevantes de una pagina de 'Rendimiento Inversiones'."""
    props = page.get("properties", {})

    fecha_prop = props.get("Fecha reporte", {}).get("date")
    fecha = fecha_prop["start"][:10] if fecha_prop and fecha_prop.get("start") else None

    plataforma_select = props.get("Plataforma", {}).get("select")
    plataforma = plataforma_select["name"] if plataforma_select else None

    periodo_select = props.get("Periodo", {}).get("select")
    periodo = periodo_select["name"] if periodo_select else None

    if not fecha or plataforma not in ("Peerberry", "MyInvestor"):
        return None

    return {
        "fecha":      fecha,
        "plataforma": plataforma,
        "periodo":    periodo,
        "ganancia":   props.get("Ganancia", {}).get("number"),
        "aportes":    props.get("Aportes", {}).get("number"),
        "capital":    props.get("Capital total", {}).get("number"),
    }


def _peerberry_semanal_con_retorno(semanal_peerberry_rows):
    """FIX 2026-08-05 (ver DECISIONS.md [2026-08-05] (4)): esta funcion asumia
    que 'Ganancia' en las filas Semanal de Peerberry era el Profit acumulado
    desde el origen de la cuenta (bug documentado en DECISIONS.md
    [2026-07-20]) y calculaba ganancia_real como delta contra la fila
    anterior de la serie. Desde el fix de DECISIONS.md [2026-08-05] (2), el
    prompt de extraccion en process_peerberry_emails.py guarda directamente
    el Interest income de la semana (ya es la ganancia del periodo, no un
    acumulado), y las filas historicas en Notion se recalcularon con el
    mismo criterio. Si esta funcion siguiera restando la fila anterior,
    aplicaria la correccion dos veces y daria numeros sin sentido. Ahora
    ganancia_real = r['ganancia'] tal cual viene de Notion.

    Ordena las filas por 'Fecha reporte' y calcula para cada una:
    - ganancia_real: la Ganancia de esa semana, directa (ya no hay delta que
      calcular).
    - retorno: ganancia_real / saldo medio semanal (promedio de Capital total
      entre la fila anterior y la actual), None si no hay fila anterior con
      capital (primera semana de la serie). Encadenar estos retornos
      semanales (TWR) dentro de un mes evita que un aporte grande a mitad de
      mes distorsione el % mensual, a diferencia de promediar solo capital de
      inicio/fin de mes (limitacion aceptada para MyInvestor en DECISIONS.md
      2026-07-08 por falta de granularidad semanal -- Peerberry si la tiene).
    """
    rows_sorted = sorted(semanal_peerberry_rows, key=lambda r: r["fecha"])
    out = []
    prev = None
    for r in rows_sorted:
        ganancia_real = r["ganancia"]
        retorno = None
        if prev is not None and ganancia_real is not None and prev["capital"] is not None and r["capital"] is not None:
            avg_cap = (prev["capital"] + r["capital"]) / 2
            if avg_cap:
                retorno = ganancia_real / avg_cap
        out.append({**r, "ganancia_real": ganancia_real, "retorno": retorno})
        prev = r
    return out


def _aggregate_rendimiento_by_month(pages):
    """Agrega filas de 'Rendimiento Inversiones' por mes calendario y plataforma.

    Regla de agregacion (ver DECISIONS.md 2026-07-06):
    - Si existe una fila Mensual para esa plataforma/mes, se usa tal cual
      (backfill historico ya verificado contra los mails de resumen).
    - Si no existe fila Mensual, se suman las filas Semanales cuyo
      'Fecha reporte' (fin del periodo semanal) cae en ese mes calendario.
      No hace falta ningun ajuste de atribucion: 'Fecha reporte' ya es la
      fecha de cierre real de cada semana, a diferencia de las fechas de
      envio usadas en el backfill Mensual antiguo.
    - Capital de cada mes/plataforma: el valor de la fila mas reciente
      (Semanal o Mensual) dentro de ese mes.
    - Aportes: se suman igual que Ganancia. Las filas Mensuales cargadas
      antes de este cambio no tienen Aportes (aportes_known=False); el
      consumidor puede aproximarlo como delta de capital menos ganancia.
    - Peerberry Semanal: la Ganancia sumada es 'ganancia_real', que desde el
      fix de DECISIONS.md [2026-08-05] (4) es igual al campo crudo (ya no
      hace falta restar la fila anterior, ver _peerberry_semanal_con_retorno).
      Ademas se guarda 'retornos_semanales' (lista de retorno por semana)
      para permitir un TWR encadenado en vez del promedio de 2 puntos cuando
      se consuma este mes (fix DECISIONS.md 2026-07-20, vigente).

    Devuelve { mes: { "peerberry": {...}, "myinvestor": {...} } }.
    """
    rows = [r for r in (_extract_rendimiento_row(p) for p in pages) if r]
    mensual = [r for r in rows if r["periodo"] == "Mensual"]
    semanal = [r for r in rows if r["periodo"] == "Semanal"]

    semanal_peerberry_enriquecido = _peerberry_semanal_con_retorno(
        [r for r in semanal if r["plataforma"] == "Peerberry"]
    )
    retorno_por_fecha = {r["fecha"]: r for r in semanal_peerberry_enriquecido}

    by_month = {}
    mensual_keys = set()

    def plat_key(p):
        return "peerberry" if p == "Peerberry" else "myinvestor"

    def ensure(mk):
        if mk not in by_month:
            by_month[mk] = {
                "peerberry":  {"ganancia": 0.0, "aportes": 0.0, "aportes_known": False, "capital": None, "capital_fecha": None, "retornos_semanales": []},
                "myinvestor": {"ganancia": 0.0, "aportes": 0.0, "aportes_known": False, "capital": None, "capital_fecha": None},
            }
        return by_month[mk]

    for r in mensual:
        mk = r["fecha"][:7]
        pk = plat_key(r["plataforma"])
        entry = ensure(mk)[pk]
        entry["ganancia"] += r["ganancia"] or 0.0
        if r["aportes"] is not None:
            entry["aportes"] += r["aportes"]
            entry["aportes_known"] = True
        if r["capital"] is not None:
            entry["capital"] = r["capital"]
            entry["capital_fecha"] = r["fecha"]
        mensual_keys.add((mk, pk))

    for r in semanal:
        mk = r["fecha"][:7]
        pk = plat_key(r["plataforma"])
        if (mk, pk) in mensual_keys:
            continue
        entry = ensure(mk)[pk]
        if pk == "peerberry":
            enriquecido = retorno_por_fecha.get(r["fecha"])
            ganancia_semana = (enriquecido["ganancia_real"] if enriquecido else None) or 0.0
            entry["ganancia"] += ganancia_semana
            if enriquecido and enriquecido["retorno"] is not None:
                entry["retornos_semanales"].append(enriquecido["retorno"])
        else:
            entry["ganancia"] += r["ganancia"] or 0.0
        if r["aportes"] is not None:
            entry["aportes"] += r["aportes"]
            entry["aportes_known"] = True
        if r["capital"] is not None:
            if entry["capital_fecha"] is None or r["fecha"] >= entry["capital_fecha"]:
                entry["capital"] = r["capital"]
                entry["capital_fecha"] = r["fecha"]

    return by_month


def build_ganancia_inversiones(by_month):
    """Serializa by_month a la lista { mes, peerberry, myinvestor, ... } que
    consume el grafico de Ganancia del tab Inversiones (formato retrocompatible,
    con aportes y capital agregados como campos nuevos)."""
    result = []
    for mk in sorted(by_month.keys()):
        pb, mi = by_month[mk]["peerberry"], by_month[mk]["myinvestor"]
        result.append({
            "mes":                mk,
            "peerberry":          round(pb["ganancia"], 2),
            "myinvestor":         round(mi["ganancia"], 2),
            "peerberry_aportes":  round(pb["aportes"], 2) if pb["aportes_known"] else None,
            "myinvestor_aportes": round(mi["aportes"], 2) if mi["aportes_known"] else None,
            "peerberry_capital":  pb["capital"],
            "myinvestor_capital": mi["capital"],
        })
    return result


def _monthly_totals(by_month):
    """Serie mensual ordenada de {mes, capital, ganancia, aportes} a nivel
    total cartera y por plataforma, para el calculo de KPIs."""
    out = {"total": [], "peerberry": [], "myinvestor": []}
    for mk in sorted(by_month.keys()):
        pb, mi = by_month[mk]["peerberry"], by_month[mk]["myinvestor"]
        pb_cap = pb["capital"] or 0
        mi_cap = mi["capital"] or 0
        out["peerberry"].append({
            "mes": mk, "capital": pb_cap, "ganancia": pb["ganancia"],
            "aportes": pb["aportes"] if pb["aportes_known"] else None
        })
        out["myinvestor"].append({
            "mes": mk, "capital": mi_cap, "ganancia": mi["ganancia"],
            "aportes": mi["aportes"] if mi["aportes_known"] else None
        })
        # Solo se suma si AMBAS plataformas tienen Aportes conocido: sumar con
        # un 0 implicito para la plataforma sin dato subestimaria el total
        # (ej. mientras MyInvestor historico no tenga Aportes cargado).
        aportes_total = None
        if pb["aportes_known"] and mi["aportes_known"]:
            aportes_total = pb["aportes"] + mi["aportes"]
        out["total"].append({
            "mes": mk, "capital": pb_cap + mi_cap,
            "ganancia": pb["ganancia"] + mi["ganancia"],
            "aportes": aportes_total
        })
    return out


def _kpi_from_series(months):
    """A partir de una serie mensual [{mes, capital, ganancia, aportes}]
    calcula: % ultimo mes, % 12m compuesto (TWR encadenando retornos
    mensuales), ganancia y aportes acumulados de los ultimos 12 meses.

    Rentabilidad mensual = Ganancia(mes) / saldo medio del mes, aproximado
    como promedio entre capital de cierre del mes anterior y capital de
    cierre de este mes. Alineado con la metodologia que MyInvestor usa en
    sus propios mails ("Beneficio (€) entre Saldo medio (€)") y con el
    mismo calculo ya usado en build_rendimiento_mensual() para el grafico
    de rentabilidad mensual del tab Inversiones. Antes se dividia por el
    capital de cierre del mes anterior, lo que generaba valores distintos
    entre el KPI de Resumen y el grafico para el mismo mes. Ver
    DECISIONS.md 2026-07-08.
    El primer mes de la serie no tiene mes anterior y queda fuera del calculo
    de rentabilidad (solo aporta a ganancia/aportes si cae en la ventana 12m).
    """
    if not months:
        return None

    returns = []
    for i in range(1, len(months)):
        prev_capital = months[i - 1]["capital"]
        cur_capital = months[i]["capital"]
        avg_capital = (prev_capital + cur_capital) / 2 if (prev_capital or cur_capital) else 0
        if avg_capital:
            returns.append(months[i]["ganancia"] / avg_capital)

    pct_ultimo_mes = round(returns[-1] * 100, 2) if returns else None

    last12_returns = returns[-12:]
    pct_12m = None
    if last12_returns:
        acc = 1.0
        for r in last12_returns:
            acc *= (1 + r)
        pct_12m = round((acc - 1) * 100, 2)

    last12_months = months[-12:]
    ganancia_12m = round(sum(m["ganancia"] for m in last12_months), 2)

    return {
        "pct_ultimo_mes":        pct_ultimo_mes,
        "pct_12m":               pct_12m,
        "ganancia_12m":          ganancia_12m,
        "capital_actual":        months[-1]["capital"],
        "periodo_ultimo_mes":    months[-1]["mes"]
    }


def _last_complete_month(by_month, current_month):
    """Devuelve el ultimo mes calendario anterior al actual que ya tiene
    reporte Mensual de MyInvestor (capital no nulo). MyInvestor reporta los
    primeros dias del mes siguiente; hasta que ese reporte llega, el mes
    recien cerrado queda incompleto y no debe mostrarse como 'ultimo mes'
    (mostraria ganancia 0 o parcial). Si ningun mes anterior tiene MyInvestor
    completo, devuelve el ultimo mes anterior al actual disponible (fallback)."""
    anteriores = sorted(mk for mk in by_month if mk < current_month)
    if not anteriores:
        return None
    for mk in reversed(anteriores):
        if by_month[mk]["myinvestor"]["capital"] is not None:
            return mk
    return anteriores[-1]


def _calendar_prev_month(mk):
    y, m = int(mk[:4]), int(mk[5:7])
    if m == 1:
        return f"{y-1}-12"
    return f"{y}-{m-1:02d}"


def fetch_benchmark_monthly():
    """Precios de cierre mensuales de IWDA.AS (iShares Core MSCI World UCITS
    ETF, Euronext Amsterdam, cotiza en EUR) via API publica de Yahoo Finance,
    para el benchmark del grafico "Acumulado vs Benchmark" del tab
    Inversiones (auditoria 2026-07, fila 8). Ver DECISIONS.md 2026-07-10.

    Devuelve {mes (YYYY-MM): cierre_ajustado} desde diciembre 2024 (mes base
    para calcular el retorno de enero 2025 en adelante). Si el fetch falla
    (Yahoo no publica API oficial, puede cambiar sin aviso), devuelve {} y
    el benchmark queda en None para todos los meses sin romper el resto del
    sync.
    """
    url = "https://query1.finance.yahoo.com/v8/finance/chart/IWDA.AS"
    params = {
        "period1": int(datetime(2024, 12, 1, tzinfo=timezone.utc).timestamp()),
        "period2": int(datetime.now(timezone.utc).timestamp()),
        "interval": "1mo",
    }
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(url, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        result = resp.json()["chart"]["result"][0]
        timestamps = result["timestamp"]
        adjclose = result["indicators"]["adjclose"][0]["adjclose"]
        prices = {}
        for ts, price in zip(timestamps, adjclose):
            if price is None:
                continue
            mk = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m")
            prices[mk] = price
        return prices
    except Exception as e:
        print(f"  AVISO: no se pudo leer benchmark IWDA.AS de Yahoo Finance: {e}")
        return {}


def build_rendimiento_mensual(by_month, benchmark_prices=None):
    """Rentabilidad mensual por plataforma para el grafico de barras agrupadas
    del tab Inversiones (debajo del de Capital), mas curva de TWR acumulado.

    Un mes se incluye solo si MyInvestor ya reporto ese mes (capital no nulo),
    igual criterio que 'mes completo' usado en el KPI de Resumen.

    % MyInvestor = Ganancia del mes / saldo medio del mes, aproximado como
    promedio entre capital de cierre del mes anterior y capital de cierre de
    este mes. Esto replica la metodologia que MyInvestor usa en sus propios
    mails ("Beneficio (€) entre Saldo medio (€)"), en vez de dividir por el
    capital de cierre del mes anterior (que no es lo que ellos reportan y
    distorsiona el % cuando hay aportes grandes a mitad de mes). Ver
    DECISIONS.md 2026-07-08.
    % Peerberry  = misma logica, ya usaba promedio de 2 puntos.

    Acumulado = TWR compuesto del retorno total mensual (ganancia total del
    mes / saldo medio total del mes, mismo promedio de 2 puntos), encadenado
    desde el primer mes incluido.

    total = el mismo retorno total mensual (ganancia Peerberry + MyInvestor
    / saldo medio total del mes) SIN encadenar, para marcar en el grafico
    como indicador de "como fue ese mes en conjunto" independiente del
    acumulado historico.

    acumulado_anio = mismo TWR compuesto que 'acumulado', pero reiniciado a
    0% en enero de cada anio calendario. Permite comparar la forma de la
    curva de un anio contra otro (ej. 2025 vs lo que va de 2026) sin que el
    acumulado historico de anios previos distorsione la comparacion.

    benchmark / benchmark_acumulado (auditoria 2026-07, fila 8): retorno
    mensual y TWR acumulado de IWDA.AS (iShares Core MSCI World, EUR), como
    referencia de mercado para el grafico "Acumulado vs Benchmark". La base
    del acumulado es fija en enero 2025 (no el primer mes de meses_completos,
    para que la comparacion no se mueva si cambia el historial de capital).
    Si `benchmark_prices` no tiene el precio de un mes o de su mes anterior,
    ambos campos quedan en None para ese mes.
    """
    benchmark_prices = benchmark_prices or {}

    meses_completos = sorted(
        mk for mk, v in by_month.items() if v["myinvestor"]["capital"] is not None
    )

    result = []
    acc = 1.0
    acc_year = 1.0
    acc_bm = 1.0
    current_year = None
    for mk in meses_completos:
        prev_mk = _calendar_prev_month(mk)
        prev = by_month.get(prev_mk)
        cur = by_month[mk]

        year = mk[:4]
        if year != current_year:
            current_year = year
            acc_year = 1.0

        pct_mi = None
        if prev is not None and prev["myinvestor"]["capital"] is not None and cur["myinvestor"]["capital"] is not None:
            avg_capital_mi = (prev["myinvestor"]["capital"] + cur["myinvestor"]["capital"]) / 2
            if avg_capital_mi:
                pct_mi = round(cur["myinvestor"]["ganancia"] / avg_capital_mi * 100, 2)

        pct_pb = None
        retornos_pb = cur["peerberry"].get("retornos_semanales")
        if retornos_pb:
            # TWR encadenado semana a semana (fix DECISIONS.md 2026-07-20):
            # evita que un aporte grande a mitad de mes distorsione el %,
            # a diferencia del promedio de 2 puntos usado abajo como fallback
            # (meses con fila Mensual de respaldo, sin detalle semanal).
            acc_pb = 1.0
            for ret in retornos_pb:
                acc_pb *= (1 + ret)
            pct_pb = round((acc_pb - 1) * 100, 2)
        elif prev is not None and prev["peerberry"]["capital"] is not None and cur["peerberry"]["capital"] is not None:
            avg_capital = (prev["peerberry"]["capital"] + cur["peerberry"]["capital"]) / 2
            if avg_capital:
                pct_pb = round(cur["peerberry"]["ganancia"] / avg_capital * 100, 2)

        acumulado = None
        acumulado_anio = None
        total_mes = None
        if prev is not None:
            prev_capital_total = (prev["peerberry"]["capital"] or 0) + (prev["myinvestor"]["capital"] or 0)
            cur_capital_total = (cur["peerberry"]["capital"] or 0) + (cur["myinvestor"]["capital"] or 0)
            avg_capital_total = (prev_capital_total + cur_capital_total) / 2
            if avg_capital_total:
                ganancia_total = cur["peerberry"]["ganancia"] + cur["myinvestor"]["ganancia"]
                ret_total = ganancia_total / avg_capital_total
                total_mes = round(ret_total * 100, 2)
                acc *= (1 + ret_total)
                acumulado = round((acc - 1) * 100, 2)
                acc_year *= (1 + ret_total)
                acumulado_anio = round((acc_year - 1) * 100, 2)

        pct_bm = None
        benchmark_acumulado = None
        if mk >= "2025-01":
            bm_cur = benchmark_prices.get(mk)
            bm_prev = benchmark_prices.get(prev_mk)
            if bm_cur is not None and bm_prev:
                ret_bm = bm_cur / bm_prev - 1
                pct_bm = round(ret_bm * 100, 2)
                acc_bm *= (1 + ret_bm)
                benchmark_acumulado = round((acc_bm - 1) * 100, 2)

        sin_aportes_pb = bool(cur["peerberry"]["aportes_known"]) and cur["peerberry"]["aportes"] == 0
        sin_aportes_mi = bool(cur["myinvestor"]["aportes_known"]) and cur["myinvestor"]["aportes"] == 0

        result.append({
            "mes":               mk,
            "peerberry":         pct_pb,
            "myinvestor":        pct_mi,
            "total":             total_mes,
            "acumulado":         acumulado,
            "acumulado_anio":    acumulado_anio,
            "benchmark":         pct_bm,
            "benchmark_acumulado": benchmark_acumulado,
            "sin_aportes_pb":    sin_aportes_pb,
            "sin_aportes_mi":    sin_aportes_mi
        })

    return result


def build_kpi_inversiones(by_month):
    """KPI de rentabilidad para el tab Resumen: % ultimo mes, % 12m (TWR) y
    descomposicion aportado/generado, a nivel total con desglose por
    plataforma (reemplaza 'Ahorro real 12m', ver DECISIONS.md 2026-07-06).

    El 'ultimo mes' siempre es el ultimo mes calendario completo (nunca el
    mes en curso, aunque Peerberry ya haya cargado reportes semanales de
    ese mes), y solo una vez que MyInvestor reporto ese mes. Ver
    DECISIONS.md 2026-07-07 (mes completo vs mes en curso)."""
    if not by_month:
        return None
    current_month = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m")
    target = _last_complete_month(by_month, current_month)
    if target is None:
        return None
    filtered = {mk: v for mk, v in by_month.items() if mk <= target}
    series = _monthly_totals(filtered)
    total = _kpi_from_series(series["total"])
    if total is None:
        return None
    total["por_plataforma"] = {
        "peerberry":  _kpi_from_series(series["peerberry"]),
        "myinvestor": _kpi_from_series(series["myinvestor"]),
    }
    return total


def build_movimientos(pages):
    """Convierte paginas de Notion (propiedades Fecha/Concepto/Monto/Categoria/Nota) a records."""
    records = []
    for page in pages:
        props = page.get("properties", {})

        fecha_prop = props.get("Fecha", {}).get("date")
        fecha = fecha_prop["start"][:10] if fecha_prop and fecha_prop.get("start") else None

        concepto_title = props.get("Concepto", {}).get("title", [])
        concepto = "".join(t.get("plain_text", "") for t in concepto_title).strip()

        monto = props.get("Monto", {}).get("number")

        categoria_select = props.get("Categoria", {}).get("select")
        categoria = categoria_select["name"] if categoria_select else None

        nota_rich = props.get("Nota", {}).get("rich_text", [])
        nota = "".join(t.get("plain_text", "") for t in nota_rich).strip()

        if not fecha or monto is None:
            continue

        records.append({
            "fecha":     fecha,
            "concepto":  concepto,
            "monto":     monto,
            "categoria": categoria or None,
            "nota":      nota or None
        })

    records.sort(key=lambda r: r["fecha"], reverse=True)
    return records


def build_inversiones(by_month):
    """
    Migrado de Google Sheets a Notion el 2026-07-10 (auditoria 2026-07, fila 4).
    Antes leia la hoja "Inversiones" del Sheet con parseo posicional fragil.
    Ahora deriva capital y rendimiento (%) de `by_month`, la misma estructura
    que ya construye `_aggregate_rendimiento_by_month()` desde la DB Notion
    "Rendimiento Inversiones" para `ganancia`/`kpi`/`rendimiento_mensual`.

    Capital: ultimo valor de "Capital total" reportado por plataforma en cada
    mes calendario (ya resuelto en by_month[mes][plataforma]["capital"]).

    Rendimiento %: ganancia del mes / saldo medio (promedio entre capital de
    cierre del mes anterior y el actual) — misma metodologia que
    `build_rendimiento_mensual()` y que MyInvestor usa en sus propios mails.
    Reemplaza la columna "Rendimiento %" del Sheet, que mezclaba depositos y
    retiros con la rentabilidad real (ver docs/PROJECT_MEMORY.md, seccion
    "Migracion Inversiones"). Los valores historicos cambian respecto a la
    version anterior porque esa columna nunca fue un % de retorno puro.

    Limitacion aceptada (ver DECISIONS.md 2026-07-10): el backfill de Notion
    solo llega hasta diciembre 2024 (el Sheet tenia historial desde marzo
    2024); el grafico de Capital arranca en diciembre 2024, 9 meses mas tarde
    que antes. Decision explicita del usuario, sin backfill adicional.
    """
    if not by_month:
        return {"capital": [], "rendimiento": []}

    capital = []
    for mk in sorted(by_month.keys()):
        pb_val = by_month[mk]["peerberry"]["capital"] or 0
        mi_val = by_month[mk]["myinvestor"]["capital"] or 0
        if pb_val == 0 and mi_val == 0:
            continue
        capital.append({"mes": mk, "peerberry": round(pb_val, 2), "myinvestor": round(mi_val, 2)})

    rendimiento = []
    for mk in sorted(by_month.keys()):
        prev_mk = _calendar_prev_month(mk)
        prev = by_month.get(prev_mk)
        cur = by_month[mk]

        pct_pb = None
        retornos_pb = cur["peerberry"].get("retornos_semanales")
        if retornos_pb:
            acc_pb = 1.0
            for ret in retornos_pb:
                acc_pb *= (1 + ret)
            pct_pb = round((acc_pb - 1) * 100, 2)
        elif prev and prev["peerberry"]["capital"] is not None and cur["peerberry"]["capital"] is not None:
            avg = (prev["peerberry"]["capital"] + cur["peerberry"]["capital"]) / 2
            if avg:
                pct_pb = round(cur["peerberry"]["ganancia"] / avg * 100, 2)

        pct_mi = None
        if prev and prev["myinvestor"]["capital"] is not None and cur["myinvestor"]["capital"] is not None:
            avg = (prev["myinvestor"]["capital"] + cur["myinvestor"]["capital"]) / 2
            if avg:
                pct_mi = round(cur["myinvestor"]["ganancia"] / avg * 100, 2)

        if pct_pb is None and pct_mi is None:
            continue
        rendimiento.append({
            "mes":        mk,
            "peerberry":  pct_pb if pct_pb is not None else 0,
            "myinvestor": pct_mi if pct_mi is not None else 0
        })

    return {"capital": capital, "rendimiento": rendimiento}


def check_relay_gaps(rend_pages, now):
    """Monitoreo de huecos en la carga automatica de Peerberry/MyInvestor
    (auditoria 2026-07, fila 2, agregado 2026-07-13). Peerberry y MyInvestor
    se cargan via scripts propios en GitHub Actions (process_peerberry_emails.py,
    process_myinvestor_emails.py, ver docs/DECISIONS.md 2026-07-17); sin este
    chequeo, un lunes sin fila Semanal de Peerberry o un mes sin reporte
    Mensual de MyInvestor pasa desapercibido hasta que alguien mira el
    dashboard.

    Guards (distintos de sanity_check: aqui el problema es un hueco de datos
    de origen, no una caida del propio sync):
      E) no hay fila Peerberry Semanal con "Fecha reporte" en los ultimos 10
         dias.
      F) si hoy es dia >=10 del mes, no hay fila MyInvestor Mensual para el
         mes calendario anterior.

    Guard G (movimiento mas reciente en Movimientos) se elimino el
    2026-08-22: dependia del canal de Relay, retirado por completo (ver
    docs/DECISIONS.md 2026-08-22). La ingesta de Movimientos ahora es CSV
    subido a mano a Drive por el usuario, sin cadencia fija — un umbral de
    dias sin movimiento nuevo ya no es una señal confiable de fallo.

    Cada guard levanta RuntimeError con prefijo "HUECO RELAY:" para
    distinguirlo en el mensaje de fallo de un error de sync propiamente dicho
    (ver sanity_check, que usa prefijo "Guard <letra>:" sin ese prefijo)."""
    rows = [r for r in (_extract_rendimiento_row(p) for p in rend_pages) if r]
    hoy = now.date()

    # Guard E: Peerberry Semanal reciente
    peerberry_semanal_fechas = [
        r["fecha"] for r in rows
        if r["plataforma"] == "Peerberry" and r["periodo"] == "Semanal"
    ]
    if peerberry_semanal_fechas:
        ultima_pb = max(peerberry_semanal_fechas)
        dias_pb = (hoy - datetime.strptime(ultima_pb, "%Y-%m-%d").date()).days
        if dias_pb > 10:
            raise RuntimeError(
                f"HUECO RELAY (Guard E): la fila Semanal de Peerberry mas "
                f"reciente es del {ultima_pb} ({dias_pb} dias) — Relay puede "
                f"haber dejado de cargar el reporte semanal.")
    else:
        raise RuntimeError(
            "HUECO RELAY (Guard E): no hay ninguna fila Semanal de Peerberry "
            "en Rendimiento Inversiones.")

    # Guard F: MyInvestor Mensual del mes anterior, solo aplica desde el dia 10
    if hoy.day >= 10:
        mes_anterior = _calendar_prev_month(hoy.strftime("%Y-%m"))
        myinvestor_mensual_meses = {
            r["fecha"][:7] for r in rows
            if r["plataforma"] == "MyInvestor" and r["periodo"] == "Mensual"
        }
        if mes_anterior not in myinvestor_mensual_meses:
            raise RuntimeError(
                f"HUECO RELAY (Guard F): no hay fila Mensual de MyInvestor "
                f"para {mes_anterior} y ya estamos a dia {hoy.day} del mes "
                f"actual.")


def sanity_check(movimientos, inversiones):
    """Guard de sanidad (ver DECISIONS.md 2026-07-09 y 2026-07-10): aborta
    antes de escribir finance_data.json si el resultado es sospechoso, para
    no publicar un JSON vacio o degradado. Al abortar, el workflow falla,
    no se comitea nada y el dashboard conserva el ultimo JSON bueno.
    Guards:
      A) 0 movimientos generados.
      B) el conteo de movimientos cae mas de 10% vs. el JSON anterior
         (los movimientos historicos solo deberian crecer).
      C) el JSON anterior tenia inversiones.ganancia con datos y el
         nuevo viene vacio (antes esto se degradaba en silencio).
      D) el JSON anterior tenia inversiones.capital con datos y el nuevo
         viene vacio — capital y ganancia comparten fuente (Notion
         Rendimiento Inversiones) desde 2026-07-10, asi que un fallo de
         lectura de esa DB ahora afectaria a ambos a la vez."""
    prev = None
    try:
        with open("finance_data.json", encoding="utf-8") as f:
            prev = json.load(f)
    except Exception:
        pass  # primera ejecucion o JSON previo ilegible: solo guard A

    if not movimientos:
        raise RuntimeError("Guard A: 0 movimientos generados — sync abortado.")

    if prev:
        prev_n = len(prev.get("movimientos", []))
        if prev_n and len(movimientos) < prev_n * 0.9:
            raise RuntimeError(
                f"Guard B: movimientos caen de {prev_n} a {len(movimientos)} "
                f"(mas de 10%) — sync abortado.")
        prev_gan = (prev.get("inversiones") or {}).get("ganancia") or []
        if prev_gan and not inversiones.get("ganancia"):
            raise RuntimeError(
                "Guard C: inversiones.ganancia vacia pero el JSON anterior "
                "tenia datos — sync abortado.")
        prev_cap = (prev.get("inversiones") or {}).get("capital") or []
        if prev_cap and not inversiones.get("capital"):
            raise RuntimeError(
                "Guard D: inversiones.capital vacio pero el JSON anterior "
                "tenia datos — sync abortado.")


# ---------------------------------------------------------------------------
# Forecast del ratio de endeudamiento (ver docs/DECISIONS.md [2026-10-21],
# forecast del ratio de endeudamiento). Replica en Python la logica de
# js/app.js (fechaCuotaPrestamo, computeAmortizacion) y js/charts.js
# (nominaHabitual, computeDebtRatio) para proyectar el ratio mes a mes:
#   - Prestamos: cuadro frances con amortizaciones anticipadas.
#   - Tarjetas revolving: extracto real si existe para ese mes; si no,
#     proyeccion desde el ultimo extracto con la cuota elegida y el TIN
#     mensual de ese extracto, sin compras nuevas.
#   - Nomina: ultima nomina habitual, constante.
# Llegada = primer mes desde el mes en curso con ratio <= objetivo que no
# vuelve a superarlo. El historico (debt_forecast_history.json) suma una
# entrada solo cuando cambia el mes de llegada.
# ---------------------------------------------------------------------------
OBJETIVO_RATIO_DEUDA = 30
FIN_CURVA_RATIO_DEUDA = "2028-12"
FORECAST_HISTORY_FILE = "debt_forecast_history.json"

# Nomina prevista por contrato (ver DECISIONS.md 2026-12-04): desde "desde",
# mientras no haya en la DB Nominas ninguna nomina habitual cuya empresa
# contenga "clave", la nomina de referencia del ratio es "monto" (neto mensual
# estimado). La primera nomina real de esa empresa la reemplaza sola.
# Krown: 45.000 EUR brutos/anio, 12 pagas, alta 02/12/2026. Neto estimado:
# SS trabajador 6,50 % (CC 4,70 + desempleo 1,55 + FP 0,10 + MEI 0,15) =
# 2.925; rendimiento neto 40.075 (otros gastos 2.000); IRPF escala estatal
# (minimo 5.550) + escala Madrid 2026 (minimo 5.956,65) = 8.881,46; neto
# anual 33.193,54 / 12 = 2.766,13. Supuestos: sin descendientes ni
# discapacidad, contrato indefinido, residencia en Madrid.
NOMINA_PREVISTA = {"empresa": "Krown", "clave": "KROWN", "desde": "2026-12",
                   "monto": 2766.13, "bruto_anual": 45000, "pagas": 12}


def _ultimo_dia(anio, mes0):
    """Ultimo dia del mes (mes0 en base 0)."""
    import calendar
    return calendar.monthrange(anio, mes0 + 1)[1]


def _fecha_cuota_prestamo(prestamo, i):
    y, m, d = [int(x) for x in prestamo["fecha_inicio"][:10].split("-")]
    dia_cobro = int(prestamo.get("dia_cobro") or 0)
    anio, mes = y, m - 1 + i
    anio += mes // 12
    mes = mes % 12
    dia_base = min(d, _ultimo_dia(anio, mes))
    if dia_cobro < 1:
        return f"{anio}-{mes + 1:02d}-{dia_base:02d}"
    if min(dia_cobro, _ultimo_dia(anio, mes)) < dia_base:
        mes += 1
        if mes > 11:
            mes = 0
            anio += 1
    return f"{anio}-{mes + 1:02d}-{min(dia_cobro, _ultimo_dia(anio, mes)):02d}"


def _compute_amortizacion(prestamo):
    capital0 = float(prestamo.get("capital_inicial") or 0)
    cuota = float(prestamo.get("cuota_mensual") or 0)
    tasa = float(prestamo.get("tin") or 0) / 12
    plazo = int(prestamo.get("plazo_meses") or 0)
    anticipadas = sorted(
        [a for a in (prestamo.get("amortizaciones_anticipadas") or [])
         if a and a.get("fecha") and float(a.get("importe") or 0) > 0],
        key=lambda a: a["fecha"])
    idx = 0
    schedule = []
    if not prestamo.get("fecha_inicio") or plazo <= 0:
        return schedule
    saldo = capital0
    for i in range(1, plazo + 1):
        if saldo <= 0.01:
            break
        fecha = _fecha_cuota_prestamo(prestamo, i)
        while idx < len(anticipadas) and anticipadas[idx]["fecha"] < fecha:
            a = anticipadas[idx]
            idx += 1
            importe = min(float(a.get("importe") or 0), saldo)
            saldo = max(0.0, saldo - importe)
            if a.get("tipo") != "Reducir plazo" and saldo > 0.01:
                restantes = plazo - i + 1
                nueva = float(a.get("nueva_cuota") or 0)
                cuota = nueva if nueva > 0 else (
                    saldo * tasa / (1 - (1 + tasa) ** -restantes) if tasa > 0 else saldo / restantes)
        if saldo <= 0.01:
            break
        interes = saldo * tasa
        amort = min(max(cuota - interes, 0.0), saldo)
        saldo = max(0.0, saldo - amort)
        schedule.append({"fecha": fecha, "cuota": interes + amort})
    return schedule


def _nomina_prevista_activa(nominas, mes_key):
    """Neto previsto por contrato si aplica a mes_key: mes_key >= desde y
    todavia no hay ninguna nomina habitual de esa empresa (en cualquier mes
    desde "desde"). Si no aplica, None."""
    p = NOMINA_PREVISTA
    if not p or mes_key < p["desde"]:
        return None
    for n in nominas:
        if not n.get("mes") or n["mes"] < p["desde"]:
            continue
        for x in (n.get("detalle") or []):
            if x.get("habitual", True) and p["clave"] in (x.get("empresa") or "").upper():
                return None
    return float(p["monto"])


def _nomina_habitual(nominas, mes_key):
    """Nomina de referencia del ratio: ultimo mes con un unico pago habitual de
    empleador; si el mes solo tiene paro, el paro hace de referencia provisional.
    Se ignoran las entradas con habitual=False (Nota "No habitual"). Misma
    logica que nominaHabitual() de js/charts.js. Ver DECISIONS.md 2026-12-02.
    Desde NOMINA_PREVISTA["desde"] y hasta la primera nomina habitual de esa
    empresa, devuelve la nomina prevista por contrato (DECISIONS.md 2026-12-04)."""
    prev = _nomina_prevista_activa(nominas, mes_key)
    if prev:
        return prev
    noms = sorted([n for n in nominas if n.get("mes") and n["mes"] <= mes_key],
                  key=lambda n: n["mes"])
    for n in reversed(noms):
        det = n.get("detalle") or []
        if not det:
            if (n.get("pagos") or 1) > 1:
                continue
            v = float(n.get("monto") or 0)
            if v > 0:
                return v
            continue
        habituales = [x for x in det if x.get("habitual", True)]
        empleador = [x for x in habituales if x.get("tipo") != "paro"]
        paro = [x for x in habituales if x.get("tipo") == "paro"]
        if empleador:
            if len(empleador) > 1:
                continue  # cambio de empleador o pago extra: mes atipico
            v = float(empleador[0].get("monto") or 0)
        else:
            v = sum(float(x.get("monto") or 0) for x in paro)
        if v > 0:
            return v
    return None


def _sumar_mes(mes_key, n):
    y, m = [int(x) for x in mes_key.split("-")]
    m += n
    y += (m - 1) // 12
    m = (m - 1) % 12 + 1
    return f"{y}-{m:02d}"


def _cuota_aplicada_tarjeta(t):
    """Cuota que el banco aplica de verdad: la mayor entre la cuota mensual
    elegida y lo cobrado en el extracto (amortizacion + intereses). Si la elegida
    no cubre la cuota minima, el banco cobra la minima. Mismo criterio que
    cuotaAplicadaTarjeta() de js/charts.js. Ver DECISIONS.md 2026-12-02."""
    elegida = float(t.get("cuota_mensual_elegida") or 0)
    cobrada = float(t.get("amortizacion") or 0) + float(t.get("intereses_periodo") or 0)
    return max(elegida, cobrada)


def _proyeccion_tarjetas(tarjetas, max_meses=240):
    """Pago mensual proyectado (amortizacion + intereses) por mes, desde el mes
    siguiente al ultimo extracto de cada tarjeta. Devuelve (dict mes->importe,
    dict tarjeta->ultimo extracto, sin_fin, dict mes->{tarjeta: importe}) con
    sin_fin=True si alguna tarjeta no se salda en max_meses (cuota <= intereses)."""
    ultimos = {}
    for t in tarjetas:
        if not t.get("fecha_cargo"):
            continue
        k = t.get("tarjeta") or t.get("contrato")
        if k not in ultimos or t["fecha_cargo"] > ultimos[k]["fecha_cargo"]:
            ultimos[k] = t
    proy, sin_fin, detalle = {}, False, {}
    for t in ultimos.values():
        saldo = float(t.get("aplazado_proximo") or 0)
        tin_m = float(t.get("tin_mensual") or 0) / 100
        cuota = _cuota_aplicada_tarjeta(t)
        mes = t["fecha_cargo"][:7]
        n = 0
        while saldo > 0.01:
            n += 1
            if n > max_meses or cuota <= 0:
                sin_fin = True
                break
            mes = _sumar_mes(mes, 1)
            interes = saldo * tin_m
            pago = min(cuota, saldo + interes)
            saldo = saldo + interes - pago
            proy[mes] = proy.get(mes, 0.0) + pago
            k_t = t.get("tarjeta") or t.get("contrato")
            detalle.setdefault(mes, {})
            detalle[mes][k_t] = detalle[mes].get(k_t, 0.0) + pago
    return proy, ultimos, sin_fin, detalle


def build_debt_forecast(prestamos, tarjetas, nominas, hoy):
    """Serie del ratio desde el mes en curso hasta que se salda toda la deuda
    (minimo hasta FIN_CURVA_RATIO_DEUDA) y mes de llegada al objetivo."""
    mes_actual = hoy.strftime("%Y-%m")
    nomina = _nomina_habitual(nominas, mes_actual)
    if not nomina:
        return None
    cuotas_prest = {}
    # Desglose por instrumento (prestamo o tarjeta) de cada mes, para que el
    # tooltip del pronostico muestre que cambia contra el mes anterior.
    detalle = {}
    ultimo_mes_deuda = mes_actual
    for p in prestamos:
        nombre_p = p.get("nombre") or p.get("entidad") or "Préstamo"
        for c in _compute_amortizacion(p):
            k = c["fecha"][:7]
            cuotas_prest[k] = cuotas_prest.get(k, 0.0) + c["cuota"]
            detalle.setdefault(k, {})
            detalle[k][nombre_p] = detalle[k].get(nombre_p, 0.0) + c["cuota"]
            ultimo_mes_deuda = max(ultimo_mes_deuda, k)
    reales = {}
    for t in tarjetas:
        if t.get("fecha_cargo"):
            k = t["fecha_cargo"][:7]
            pago_t = float(t.get("amortizacion") or 0) + float(t.get("intereses_periodo") or 0)
            reales[k] = reales.get(k, 0.0) + pago_t
            if pago_t > 0:
                k_t = t.get("tarjeta") or t.get("contrato")
                detalle.setdefault(k, {})
                detalle[k][k_t] = detalle[k].get(k_t, 0.0) + pago_t
    proy, ultimos, sin_fin, detalle_tarj = _proyeccion_tarjetas(tarjetas)
    for k, d in detalle_tarj.items():
        detalle.setdefault(k, {})
        for k_t, v in d.items():
            detalle[k][k_t] = detalle[k].get(k_t, 0.0) + v
    if proy:
        ultimo_mes_deuda = max(ultimo_mes_deuda, max(proy))
    fin = max(FIN_CURVA_RATIO_DEUDA, _sumar_mes(ultimo_mes_deuda, 1))

    meses = []
    k = mes_actual
    while k <= fin:
        cuotas = cuotas_prest.get(k, 0.0) + reales.get(k, 0.0) + proy.get(k, 0.0)
        meses.append({"mes": k, "cuotas": round(cuotas, 2), "nomina": round(nomina, 2),
                      "ratio": round(cuotas / nomina * 100, 2),
                      "detalle": {n: round(v, 2) for n, v in sorted((detalle.get(k) or {}).items())}})
        k = _sumar_mes(k, 1)

    llegada = None
    if not sin_fin:
        for i, m in enumerate(meses):
            if all(x["ratio"] <= OBJETIVO_RATIO_DEUDA for x in meses[i:]):
                llegada = m["mes"]
                break

    insumos = {
        "nomina": round(nomina, 2),
        "nomina_prevista": _nomina_prevista_activa(nominas, mes_actual) is not None,
        "anticipadas": sorted(
            f'{p.get("nombre")}|{a.get("fecha")}|{float(a.get("importe") or 0):.2f}'
            for p in prestamos for a in (p.get("amortizaciones_anticipadas") or [])),
        "cuotas_prestamos": {p.get("nombre"): float(p.get("cuota_mensual") or 0) for p in prestamos},
        "tarjetas": {k: {"fecha_cargo": t["fecha_cargo"],
                         "cuota": round(_cuota_aplicada_tarjeta(t), 2),
                         "saldo": float(t.get("aplazado_proximo") or 0)}
                     for k, t in ultimos.items()},
    }
    return {
        "generado": hoy.strftime("%Y-%m-%d"),
        "objetivo": OBJETIVO_RATIO_DEUDA,
        "llegada": llegada,
        "meses": [m for m in meses if m["mes"] <= FIN_CURVA_RATIO_DEUDA],
        "insumos": insumos,
    }


def _describir_cambios(prev, cur):
    """Lista legible de lo que cambio en los insumos entre dos pronosticos."""
    if not prev:
        return []
    out = []
    eur = lambda v: f"{v:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")
    for a in sorted(set(cur["anticipadas"]) - set(prev.get("anticipadas", []))):
        nombre, fecha, importe = a.split("|")
        out.append(f"Amortización anticipada {nombre}: {eur(float(importe))} ({fecha[8:10]}/{fecha[5:7]}/{fecha[:4]})")
    for nombre, cuota in cur["cuotas_prestamos"].items():
        antes = prev.get("cuotas_prestamos", {}).get(nombre)
        if antes is None:
            out.append(f"Préstamo nuevo {nombre}: cuota {eur(cuota)}")
        elif abs(antes - cuota) > 0.005:
            out.append(f"Cuota {nombre}: {eur(antes)} → {eur(cuota)}")
    for nombre in prev.get("cuotas_prestamos", {}):
        if nombre not in cur["cuotas_prestamos"]:
            out.append(f"Préstamo {nombre} fuera del cálculo")
    for k, t in cur["tarjetas"].items():
        antes = prev.get("tarjetas", {}).get(k)
        if not antes or antes["fecha_cargo"] != t["fecha_cargo"]:
            txt = f"Extracto {k} ({t['fecha_cargo'][8:10]}/{t['fecha_cargo'][5:7]}/{t['fecha_cargo'][:4]}): saldo {eur(t['saldo'])}, cuota {eur(t['cuota'])}"
            if antes and abs(antes["cuota"] - t["cuota"]) > 0.005:
                txt += f" (antes {eur(antes['cuota'])})"
            out.append(txt)
    if abs(prev.get("nomina", 0) - cur["nomina"]) > 0.005:
        txt = f"Nómina: {eur(prev.get('nomina', 0))} → {eur(cur['nomina'])}"
        if cur.get("nomina_prevista"):
            txt += f" (prevista por contrato {NOMINA_PREVISTA['empresa']})"
        out.append(txt)
    return out


def update_debt_forecast_history(forecast, path=FORECAST_HISTORY_FILE):
    """Agrega una entrada al historico si cambio el mes de llegada (o si el
    historico esta vacio). Devuelve la lista completa."""
    try:
        with open(path, encoding="utf-8") as f:
            historial = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        historial = []
    ultima = historial[-1] if historial else None
    if ultima is None or ultima.get("llegada") != forecast["llegada"]:
        historial.append({
            "fecha": forecast["generado"],
            "llegada": forecast["llegada"],
            "llegada_anterior": ultima.get("llegada") if ultima else None,
            "ratio_mes": forecast["meses"][0]["ratio"] if forecast["meses"] else None,
            "cambios": _describir_cambios(ultima.get("insumos") if ultima else None, forecast["insumos"]),
            "insumos": forecast["insumos"],
        })
        with open(path, "w", encoding="utf-8") as f:
            json.dump(historial, f, ensure_ascii=False, indent=2)
        print(f"  Forecast deuda: llegada {forecast['llegada']} (antes {ultima.get('llegada') if ultima else '—'}), entrada agregada al historico")
    else:
        print(f"  Forecast deuda: llegada {forecast['llegada']} sin cambios")
    return historial


if __name__ == "__main__":
    try:
        print("Leyendo Movimientos (Notion)...")
        mov_pages = fetch_movimientos_notion()
        print(f"  {len(mov_pages)} paginas")
        movimientos = build_movimientos(mov_pages)
        print(f"  {len(movimientos)} registros validos")

        print("Leyendo Rendimiento Inversiones (Notion: capital, rendimiento, ganancia, kpi)...")
        rend_read_ok = False
        try:
            if not NOTION_RENDIMIENTO_DS_ID:
                raise RuntimeError("falta env var NOTION_RENDIMIENTO_DATA_SOURCE_ID")
            rend_pages = fetch_rendimiento_inversiones_notion()
            print(f"  {len(rend_pages)} paginas (Semanal + Mensual)")
            by_month = _aggregate_rendimiento_by_month(rend_pages)
            inversiones = build_inversiones(by_month)
            inversiones["ganancia"] = build_ganancia_inversiones(by_month)
            inversiones["kpi"] = build_kpi_inversiones(by_month)
            print("Leyendo benchmark IWDA.AS (Yahoo Finance)...")
            benchmark_prices = fetch_benchmark_monthly()
            print(f"  {len(benchmark_prices)} meses de precio")
            inversiones["rendimiento_mensual"] = build_rendimiento_mensual(by_month, benchmark_prices)
            print(f"  {len(inversiones['capital'])} meses de capital")
            print(f"  {len(inversiones['rendimiento'])} meses de rendimiento")
            print(f"  {len(inversiones['ganancia'])} meses agregados")
            rend_read_ok = True
        except Exception as rend_err:
            print(f"  AVISO: no se pudo leer Rendimiento Inversiones: {rend_err}")
            inversiones = {"capital": [], "rendimiento": [], "ganancia": [], "kpi": None, "rendimiento_mensual": []}
            rend_pages = []

        print("Leyendo Nominas (Notion: empresa, periodo, evolucion YoY)...")
        try:
            nominas_pages = fetch_nominas_notion()
            print(f"  {len(nominas_pages)} paginas")
            nominas = build_nominas(nominas_pages, movimientos)
            print(f"  {len(nominas)} meses desde {NOMINA_INICIO}")
        except Exception as nom_err:
            print(f"  AVISO: no se pudo leer Nominas: {nom_err}")
            nominas = []

        print("Leyendo Prestamos (Notion)...")
        deuda_read_ok = False
        amortizaciones_read_ok = False
        try:
            if not NOTION_PRESTAMOS_DS_ID:
                raise RuntimeError("falta env var NOTION_PRESTAMOS_DATA_SOURCE_ID")
            prestamos_pages = fetch_prestamos_notion()
            try:
                amortizaciones = build_amortizaciones(fetch_amortizaciones_notion())
                amortizaciones_read_ok = True
                print(f"  {sum(len(v) for v in amortizaciones.values())} amortizaciones anticipadas")
            except Exception as amort_err:
                print(f"  AVISO: no se pudo leer Amortizaciones anticipadas: {amort_err}")
                amortizaciones = {}
            prestamos = build_prestamos(prestamos_pages, amortizaciones)
            print(f"  {len(prestamos)} prestamos activos")
            deuda_read_ok = amortizaciones_read_ok
        except Exception as prest_err:
            print(f"  AVISO: no se pudo leer Prestamos: {prest_err}")
            prestamos = []

        print("Leyendo Tarjetas de Credito Revolving (Notion)...")
        tarjetas_read_ok = False
        try:
            tarjetas_pages = fetch_tarjetas_credito_notion()
            tarjetas_credito = build_tarjetas_credito(tarjetas_pages)
            print(f"  {len(tarjetas_credito)} periodos cargados")
            tarjetas_read_ok = True
        except Exception as tarj_err:
            print(f"  AVISO: no se pudo leer Tarjetas de Credito: {tarj_err}")
            tarjetas_credito = []

        print("Leyendo Operaciones Tarjetas de Credito (Notion)...")
        try:
            tarjetas_ops_pages = fetch_tarjetas_operaciones_notion()
            tarjetas_credito_operaciones = build_tarjetas_operaciones(tarjetas_ops_pages)
            print(f"  {len(tarjetas_credito_operaciones)} operaciones cargadas")
        except Exception as tarj_ops_err:
            print(f"  AVISO: no se pudo leer Operaciones Tarjetas de Credito: {tarj_ops_err}")
            tarjetas_credito_operaciones = []

        sanity_check(movimientos, inversiones)

        if rend_read_ok:
            print("Verificando huecos en la carga de Relay...")
            check_relay_gaps(rend_pages, datetime.now(ZoneInfo("Europe/Madrid")))
            print("  sin huecos detectados")
        else:
            print("Se omite verificacion de huecos de Relay: la lectura de Rendimiento Inversiones fallo (fallo de sync, no hueco de datos).")

        print("Calculando forecast del ratio de endeudamiento...")
        deuda_forecast = None
        try:
            deuda_forecast = build_debt_forecast(
                prestamos, tarjetas_credito, nominas, datetime.now(ZoneInfo("Europe/Madrid")))
            if deuda_forecast is None:
                print("  AVISO: sin nomina habitual, se omite el forecast")
            elif deuda_read_ok and tarjetas_read_ok and nominas:
                deuda_forecast["historial"] = [
                    {k: v for k, v in e.items() if k != "insumos"}
                    for e in update_debt_forecast_history(deuda_forecast)]
            else:
                print("  AVISO: lectura incompleta de Prestamos/Amortizaciones/Tarjetas/Nominas, no se toca el historico")
                try:
                    with open(FORECAST_HISTORY_FILE, encoding="utf-8") as f:
                        deuda_forecast["historial"] = [
                            {k: v for k, v in e.items() if k != "insumos"} for e in json.load(f)]
                except (FileNotFoundError, json.JSONDecodeError):
                    deuda_forecast["historial"] = []
            if deuda_forecast is not None:
                deuda_forecast.pop("insumos", None)
        except Exception as fc_err:
            print(f"  AVISO: no se pudo calcular el forecast de deuda: {fc_err}")
            deuda_forecast = None

        output = {
            "generated_at": datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d %H:%M"),
            "movimientos": movimientos,
            "inversiones": inversiones,
            "nominas": nominas,
            "prestamos": prestamos,
            "tarjetas_credito": tarjetas_credito,
            "tarjetas_credito_operaciones": tarjetas_credito_operaciones,
            "deuda_forecast": deuda_forecast,
            "nomina_prevista": NOMINA_PREVISTA
        }

        with open("finance_data.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        print("finance_data.json actualizado.")
    except Exception as e:
        print(f'Error: {e}')
        raise



