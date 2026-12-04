# Finance Dashboard — Project Memory

## Propósito
Memoria técnica central del proyecto. Cualquier agente de IA o desarrollador debe poder reconstruir el estado completo del proyecto leyendo solo este documento y los demás archivos en `docs/`.

Última actualización: 2026-08-03

---

## Continuidad entre agentes

Distintos agentes de IA pueden trabajar sobre este proyecto en sesiones separadas. Ninguno debe asumir acceso al historial de conversaciones previas: la documentación en `docs/` debe alcanzar por sí sola para reconstruir el estado del proyecto.

**Jerarquía de fuentes:** si algo dicho en una conversación contradice `docs/PROJECT_MEMORY.md`, `docs/DECISIONS.md`, `docs/ROADMAP.md` o `docs/CHANGELOG.md`, prevalece la documentación del repositorio.

**Proceso obligatorio antes de un cambio significativo:**
1. Revisar `PROJECT_MEMORY.md`, `DECISIONS.md`, `ROADMAP.md` y `CHANGELOG.md`.
2. Registrar la decisión relevante en `DECISIONS.md`.
3. Implementar el cambio.
4. Actualizar `CHANGELOG.md`.
5. Actualizar `ROADMAP.md` si corresponde.
6. Actualizar este archivo si cambió el contexto general del proyecto.

Ante cualquier duda sobre alcance, preguntar antes de asumir.

---

## Repositorio

- Repo: `Matias1661/finance-dashboard`
- GitHub Pages: `https://matias1661.github.io/finance-dashboard/`
- **Deployment de Pages: Source = "GitHub Actions"** (cambiado desde "Deploy from a branch" el 30/06/2026). Workflow `.github/workflows/deploy-pages.yml` arma una carpeta `_site/` con solo los archivos que el dashboard necesita (`index.html`, `js/`, `finance_data.json`, `reviewed_movements.json`, `.nojekyll`; `sociedad_data.json` se quitó el 21/10/2026) y la publica — `docs/`, `scripts/`, `prompt_relay_current.txt` y `reviewed_movements.json` ya no se exponen en el sitio público. Se dispara en cada push humano a `main`, y explícitamente vía `gh workflow run` desde los workflows de sync cuando comitean cambios (los pushes con `GITHUB_TOKEN` automático no disparan otros workflows por triggers `push`). No usar el campo `status` de `GET /repos/.../pages` como fuente de verdad — puede quedar en `errored` aunque el deploy real haya sido exitoso; verificar contra el run del workflow `Deploy Pages`. Si el log de un run muestra `deployment_queued` en loop indefinido, no es un problema de configuración del workflow — borrar y dejar recrear el environment `github-pages` desde Settings → Environments. Detalle completo en `docs/DECISIONS.md`, entradas del 30/06/2026 sobre Pages.
- Rama principal: `main`
- Frontend: HTML/CSS/JavaScript estático modularizado
- Librería de gráficos: Chart.js 4.4.1 (CDN)

---

---

## ✅ MIGRACIÓN COMPLETA: Relay → GitHub Actions (iniciada 17/07/2026, Relay retirado por completo 22/08/2026)

**Estado (22/08/2026):** Relay.app ya no está en uso — confirmado por el usuario. Los flujos de Movimientos, Peerberry, MyInvestor y Talho Argentino corren en GitHub Actions. Nóminas dejó de correr en Actions el 30/09/2026 (ver la fila Nóminas más abajo). Movimientos se ingesta por CSV exportado del banco y subido a mano a Drive por el usuario, sin cadencia fija (ver `docs/DECISIONS.md` 2026-08-22, que también elimina el Guard G que asumía carga regular). Cualquier mención de "Relay.app sigue activo" en secciones más abajo de este documento es historia de la migración, no el estado actual.

**Motivo original de la migración:** Relay.app cerraba el 15/08/2026 (plan gratuito) o 14/09/2026 (plan de pago).

**Plan completo:** DB Notion "Plan de migración Relay → nueva plataforma" (bajo Finance Tracker). Filas: 0 (export, Completado) → 1 Movimientos → 2 Peerberry → 3 MyInvestor → 4 Nóminas → 4.5 Talho Argentino/Sync Sociedad Data → 5 validación en paralelo → 6 apagado de Relay.

**DECISIÓN DE ARQUITECTURA FINAL (17/07/2026), no volver a evaluar Make para esto:** los 4 flujos de email/Drive van **todos a GitHub Actions**, no a Make. Se probó un escenario real en Make (Peerberry funcionó bien, prompt validado) pero se encontró un límite de tamaño de mensaje en el trigger de Gmail de Make (`MaxFileSizeExceededError`, sin workaround conocido) que bloqueaba MyInvestor (email de marketing con HTML pesado). Se decidió consolidar todo en GitHub Actions: evita el límite de raíz (la API de Gmail se puede pedir en `text/plain` puro), el repo es público así que los minutos de Actions son gratis e ilimitados, y deja Make completamente libre para uso futuro. Detalle completo y tabla de estado por flujo en `docs/DECISIONS.md`, entrada `[2026-07-17] DECISIÓN FINAL`.

**Estado de implementación por flujo (repasar esto primero al retomar):**
| Flujo | Estado |
|---|---|
| **Movimientos** | ✅ Implementado y en producción (`scripts/process_bank_statements.py` + paso en `sync-finance-data.yml`). Relay "Movimientos" dado de baja por el usuario el 23/07 (ver `DECISIONS.md` 2026-07-23). Formato de entrada: solo CSV (columnas Concepto;Fecha;Importe;Saldo), subido a mano a Drive sin cadencia fija — la rama de extracción por PDF se eliminó el 23/07 (ver `DECISIONS.md` 2026-07-23 (3)); si algún mes solo se dispone de PDF, hay que volver a exportar el extracto como CSV. `categorizar_movimientos()` reintenta hasta 3 veces ante respuesta no-JSON de la API antes de saltear el archivo sin frenar el resto del workflow (fix 2026-08-22, ver `DECISIONS.md`). |
| **Peerberry** | ✅ Implementado (`scripts/process_peerberry_emails.py` + paso en `sync-finance-data.yml`), autenticación Gmail vía OAuth con refresh_token (no cuenta de servicio — Gmail personal no soporta domain-wide delegation, ver `docs/DECISIONS.md` 2026-07-17). Validado con datos reales: la primera corrida detectó 5 filas duplicadas heredadas de un bug del propio flujo de Relay (Ganancia = Interest income en vez de Profit, fecha de Balance on en vez de Portfolio updated on); corregido borrando las filas viejas en Notion, `finance_data.json` verificado contra suma manual. Relay "Peerberry a Notion" dado de baja por el usuario el 17/07. |
| **MyInvestor** | ✅ Implementado (`scripts/process_myinvestor_emails.py` + paso en `sync-finance-data.yml`), reusa las credenciales OAuth de Gmail ya generadas para Peerberry. Primera corrida trajo emails de antes de dic 2024 con múltiples cuentas/carteras conflictivas (confirmado por el usuario); corregido acotando el query de Gmail con `after:2024/11/25`. Segunda corrida validada: los 19 meses conocidos (dic 2024–jun 2026) idénticos, sin cambios. |
| **Nóminas** | ✅ Implementado y validado (`scripts/process_nominas.py`). El 31/07/2026 se detectó un duplicado en Notion causado por los dos flujos de Relay para Nóminas (email de Beatriz → Drive, y Drive → Notion) que seguían activos en Relay.app pese a que esta sección asumía que Matías subía el PDF a mano en su reemplazo. El usuario borró la página duplicada y desactivó ambos flujos en Relay.app; se validó con un dispatch manual de `sync-finance-data` (run #413, 31/07/2026) sin duplicados nuevos. Ver `docs/DECISIONS.md` 2026-07-31 y 2026-07-31 (2). **Pendiente menor:** el prompt de extracción "Extraer datos de nómina" en la DB "Prompts" normaliza la empresa a "LUZUTANIA GROUP", pero en la corrida del 31/07 se extrajo como "LUZUTANIAES GROUP SLU" — revisar el prompt si se repite. `processed_nominas.json` sembrado con los 38 archivos ya existentes en la carpeta. Chequeo de duplicados por Fecha de pago en Notion como defensa extra. Nota técnica: las nóminas del empleador actual (LUZUTANIA GROUP) son PDFs escaneados/imagen, a diferencia de las de BETWEEN TECHNOLOGY (texto seleccionable); el script manda el PDF completo a Claude como documento en ambos casos. **Actualización 30/09/2026:** el paso de `sync-finance-data.yml` que ejecutaba `process_nominas.py` fue desactivado porque el script listaba 0 archivos nuevos desde al menos el 26/09 (no cargó agosto ni septiembre; causa sin confirmar, hipótesis: la cuenta de servicio no ve los PDFs nuevos). La carga de nóminas pasa a una tarea programada de Claude en Cowork (pendiente de crear); mientras tanto se hace por chat: Matías sube el PDF a Drive, Claude lo lee como imagen y crea la fila en la DB Nominas. Control de duplicados manual por ahora. Ver `DECISIONS.md` 2026-09-30. |
| **Talho Argentino / Gastos del local (paso 4.5)** | ✅ Implementado y validado con datos reales (22/07/2026), reemplazado por `process_gastos_talho.py`. El refresh instantáneo ante edición manual en Notion que daba Relay ya no existe (Relay retirado 22/08/2026); desde el 21/10/2026 el workflow solo procesa comprobantes (Drive → Notion); `sync_sociedad_data.py` y `sociedad_data.json` se eliminaron junto con la solapa Talho (ver `DECISIONS.md` 2026-10-21). |

**Export de Relay (paso 0, completado):** los 14 workflows originales de Relay revisados y documentados en `docs/relay-export/README.md`, con los JSON/CSV de cada uno en `docs/relay-export/<nombre-flujo>/`.

**Hallazgos clave que cualquier reemplazo debe replicar:**
- El flujo de Movimientos dispara GitHub Actions "Sync Finance Data" (286832931) además de escribir en Notion — ya replicado en `process_bank_statements.py`.
- GitHub Actions "Sync Sociedad Data" (301444283) solo corre `process_gastos_talho.py` (comprobante en Drive → DB Notion "Gastos del local"). Desde el 21/10/2026 no genera `sociedad_data.json` ni dispara el deploy.
- El prompt de categorización de Movimientos se lee en vivo de la DB Notion "Prompts" en cada corrida (no está embebido) — ya replicado igual en `process_bank_statements.py`.

**Credenciales:**
- `GOOGLE_SERVICE_ACCOUNT` (GitHub secret): scope de Drive, sin cambios — se usa para Movimientos y (cuando se implemente) Nóminas.
- `GMAIL_CLIENT_ID` / `GMAIL_CLIENT_SECRET` / `GMAIL_REFRESH_TOKEN` (GitHub secrets nuevos, 2026-07-17): OAuth 2.0 con refresh_token para leer Gmail. Confirmado que la cuenta de servicio NO puede leer un Gmail personal (domain-wide delegation solo existe en Google Workspace). El refresh_token se generó una única vez de forma interactiva con `scripts/get_gmail_refresh_token.py` (corrido localmente por el usuario). Reusar los mismos 3 secrets para MyInvestor.
- `ANTHROPIC_API_KEY` (GitHub secret): ya en uso por Movimientos y Peerberry, reusar.
- `NOTION_TOKEN` (GitHub secret): ya en uso.

**Alerta de nómina faltante (implementada 2026-07-23):** ver sección "Módulos" → `js/insights.js` → `checkNominaFaltante()`, y `docs/DECISIONS.md` entrada `[2026-07-23] (2)`.

**Notas sobre Make (exploración, no se usa en producción):** se armaron 2 escenarios de prueba en la cuenta de Make de Matías vía API (sin usar la interfaz, que tuvo una caída puntual el 17/07): "Emails financieros" (id 9538432, Peerberry+MyInvestor) y "Nóminas" (id 9538741). Ambos quedan creados pero **desactivados**. Conexiones creadas en Make sin uso: Gmail+Drive combinado (id 14438625), Anthropic Claude propio de Make (id 14438562, key distinta a la de GitHub). No hace falta tocarlos, pero tampoco borrarlos — sirven de referencia si en el futuro se reconsidera Make para otra cosa.

**Pendiente general:** escribir el script que falta (MyInvestor — reusar la autenticación Gmail OAuth ya resuelta para Peerberry), validarlo con datos reales comparando los agregados mensuales de `finance_data.json` contra una suma manual de las filas fuente (no alcanza con el log de "creado/duplicado" del script — lección del incidente de Peerberry, ver `DECISIONS.md` 2026-07-17), y seguir con los pasos 5-6 (validación en paralelo, apagado completo de Relay). Nóminas (fila 4) y Talho Argentino (paso 4.5) ya están completados y validados.

---

---

## 🔄 MIGRACIÓN EN CURSO: Google Sheets → Notion (Movimientos)

**Estado: 8 de 8 pasos completados (30/06/2026). Migración de Movimientos terminada.**

### Decisión de secuencia (30/06/2026)
Se saltó deliberadamente el paso 4 original ("probar en paralelo, comparar JSON") y se fue directo a producción: el script reescrito se desplegó en el workflow real y se validó corriendo contra datos reales (2473 movimientos generados correctamente, Inversiones intacta desde Sheets con 28 meses de capital / 11 de rendimiento). Justificación del usuario: confianza alta tras la verificación manual de salud de Notion (ver entrada `[2026-06-30] verificación salud Notion` más abajo). Riesgo aceptado: sin comparación lado a lado de ambos JSON antes del corte; mitigado por el hecho de que `finance_data.json` se generó con éxito y su estructura fue inspeccionada directamente.

También se saltó la validación de 1-2 semanas con ambos destinos activos (pasos 5-6 originales): el usuario confirmó que Relay ya escribe **solo** en Notion (no en paralelo con Sheets), y eligió entrar en producción con seguimiento manual de fallas en vez de la fase de validación progresiva. Esto implica que Sheets dejó de recibir movimientos nuevos desde el 30/06/2026 — queda como archivo histórico de solo lectura hasta nueva decisión.

### Motivación
`update-sheet-cells.yml` (escritura via GitHub Actions) es lento para escrituras individuales: requiere espaciado de 30s entre dispatches y pausar Relay antes de cualquier batch. El sandbox de Claude tiene bloqueados a nivel de red `sheets.googleapis.com` y `script.google.com` (`host_not_allowed`), así que GitHub Actions es hoy el único canal de escritura al Sheet. Notion es accesible directamente vía MCP — sin intermediarios, sin espaciado.

### Qué NO cambia (verificado)
El frontend completo (`app.js`, `charts.js`, `filters.js`, `state.js`, `index.html`) no requiere ningún cambio. `finance_data.json` sigue siendo el contrato único: `{ movimientos: [{fecha, concepto, monto, categoria, nota}], inversiones: {...} }`. Las columnas E–J del Sheet (Ingreso, Gastos, Módulo monto, Ingreso/Gasto, Mes, Año) son ornamentales — nunca se exportaron al JSON, el dashboard siempre las recalculó desde `monto`/`fecha`.

### Decisión sobre Inversiones
La hoja `Inversiones` de Google Sheets quedó obsoleta el 10/07/2026: `build_inversiones()` ahora deriva capital y rendimiento (%) de la DB Notion "Rendimiento Inversiones", igual que el resto de Inversiones. Ver sección "Migración Inversiones: Sheets → Notion" más abajo (estado: COMPLETA).

### DB Movimientos en Notion — ya creada

- **Data source ID:** `367d58ce-928b-4e31-832d-07707f876365`
- **URL:** https://app.notion.com/p/46a204b1ad5a464593ca739648123569
- **Parent:** página Finance Tracker (`19833ce5-0e68-804c-9693-d4f2f2592968`)
- **Schema:** Concepto (title), Fecha (date), Monto (number), Categoria (select — 20 opciones, coinciden exacto con las categorías válidas del prompt de Relay), Nota (rich text)
- **Datos:** 2.465 movimientos históricos importados manualmente por el usuario vía CSV (export del Sheet → decode base64 → parseo Python → CSV con fecha ISO y monto float → importación manual en Notion UI)
- **Verificación de integridad:** conteo exacto 2.465/2.465; las 19 categorías presentes coinciden en conteo y suma de montos a centavo exacto contra el origen; patrón de duplicados (fecha+concepto+monto repetidos) idéntico entre CSV fuente y Notion (2.253 combinaciones distintas / 2.465 filas — confirma que no hubo duplicación introducida)
- **Corrección aplicada post-importación:** nota residual "TEST — borrar" en AMAZON.ES (4/06/2026, -6,49€) corregida a "Libro Kindle 'Inside Delta Force'"

### Plan completo (8 pasos)

1. ✅ Crear DB Movimientos en Notion
2. ✅ Importar 2.465 movimientos históricos (vía CSV manual, no por MCP batch — más confiable para este volumen)
3. ✅ Reescribir `sync_finance_data.py`: Movimientos se lee de Notion vía API REST (`POST /v1/data_sources/{id}/query`, paginado por `start_cursor`/`has_more`). Output JSON verificado con la misma estructura: `{fecha, concepto, monto, categoria, nota}`. (Inversiones migró de Sheets a Notion por separado el 10/07/2026, ver sección "Migración Inversiones".)
4. ✅ Desplegado directo a producción (sin fase de comparación en paralelo, ver "Decisión de secuencia" arriba). Workflow `sync-finance-data.yml` actualizado con secrets `NOTION_TOKEN` (ya existía en el repo) y env var `NOTION_MOVIMIENTOS_DATA_SOURCE_ID`. Validado con 3 dispatches manuales: 2 fallos diagnosticados y corregidos, 1 éxito confirmado generando 2473 movimientos.
5. ✅ Relay configurado para escribir solo en Notion (no en paralelo — el usuario decidió cortar Sheets como destino directamente)
6. ⬜ (Omitido por decisión del usuario) Validación de 1-2 semanas con ambos destinos activos — no aplica porque Sheets dejó de recibir escrituras de Relay
7. ✅ Workflows `update-sheet-cells.yml` y `find-update-nota.yml` eliminados del repo (30/06/2026). Relay.app quedó retirado por completo el 22/08/2026 (ver sección "MIGRACIÓN COMPLETA" al inicio de este documento) — la mención "Relay.app sigue activo" que figuraba aquí corresponde al estado en 09/07/2026, ya no es actual. `update-relay-prompt.yml` y `read-relay-prompt.yml` quedaron obsoletos porque el prompt de categorización ya no vive en `prompt_relay_current.txt` — se migró a una base de datos de Notion (https://app.notion.com/p/39833ce50e68801ab5a1fb9d6effa10f) que unifica todos los prompts de uso frecuente y es su única fuente activa (09/07/2026, ver `docs/DECISIONS.md`).
8. ✅ Flujo "Organizar Movimientos" actualizado: la escritura de categoría/nota ahora usa `notion-update-page` vía MCP, localizando la página por fecha+concepto+monto (`notion-query-data-sources`). Detalle completo en la sección "Flujo Organizar Movimientos" más abajo en este documento.

### Problemas encontrados y resueltos durante el despliegue del paso 4
1. **Notion-Version incorrecta**: el endpoint `/v1/data_sources/{id}/query` requiere el header `Notion-Version: 2025-09-03`. Usar la versión antigua `2022-06-28` con este endpoint nuevo devuelve error de schema/no reconocido. Corregido en el script.
2. **404 en la query pese a versión correcta**: la integración de Notion asociada al secret `NOTION_TOKEN` de GitHub (identificada como "Notion Talho", creada 24/06/2026 según fecha de creación del secret) no estaba conectada a la página Finance Tracker / DB Movimientos. Solo Relay.app y Zapier tenían conexión. Se resolvió conectándola manualmente desde Notion: `···` → Conexiones → Añadir conexión → Notion Talho. Lección: cualquier integración nueva que vaya a leer/escribir una DB de Notion debe conectarse explícitamente a esa página, no basta con tener el token.

### Lo que desaparece al completar la migración
Workflow `update-sheet-cells.yml` (eliminado), workflow `find-update-nota.yml` (eliminado), el protocolo de pausar Relay antes de cualquier batch de escrituras (ya no aplica — las escrituras directas vía MCP no disparan runs de GitHub Actions). Relay.app quedó retirado por completo el 22/08/2026 (todos los flujos migraron a GitHub Actions). `update-relay-prompt.yml` y `read-relay-prompt.yml` quedaron obsoletos porque el prompt de categorización se migró a una base de datos de Notion (09/07/2026), dejando de vivir en `prompt_relay_current.txt`.

### Estado de Sheets tras la migración
El Google Sheet (`1c0pyDHR_vvb_HD7LqH8Z5rCZ-W2DKVB7pNqAMKZ__OI`) deja de recibir movimientos nuevos de Relay desde el 30/06/2026. Queda como archivo histórico de solo lectura para la hoja Movimientos. La hoja Inversiones sigue activa y en uso normal (Peerberry/MyInvestor, actualización manual mensual) — su migración a Notion es una fase futura sin fecha definida, según decisión explícita del usuario.

### Lo que NO se toca
`sync-sociedad-data.yml` (ya usa Notion, sin relación con esta migración). El botón "Actualizar" de `index.html` sigue disparando el mismo workflow de sync, solo cambia qué lee internamente.

### Notas operativas para continuar
- El rate limit de la API de Notion para queries SQL (`notion-query-data-sources`) es agresivo — esperar 30-60s entre llamadas consecutivas durante validaciones masivas.
- **API REST de Notion vía `requests` (no MCP)**: usa `Notion-Version: 2025-09-03` con el endpoint `/v1/data_sources/{id}/query`. Versiones de API anteriores no reconocen este endpoint.
- **Integraciones nuevas necesitan conexión explícita por página**: tener el token (secret) no alcanza. Hay que ir a la página en Notion → `···` → Conexiones → Añadir conexión → seleccionar la integración. Sin esto, la API devuelve 404 aunque el token sea válido.
- Pendiente de limpieza manual del usuario: una página vacía titulada `[BORRAR — creada por error]` quedó en la DB Movimientos por un error de tooling durante la importación — no hay herramienta de borrado de páginas vía MCP, eliminar manualmente desde Notion.
- Ver `docs/DECISIONS.md` entrada `[2026-06-30]` para el detalle completo del análisis de impacto componente por componente que precedió a esta migración.


## Pipeline de datos

```
Extracto bancario (CSV, exportado y subido a mano a Drive) + correos Peerberry/MyInvestor (Gmail)
        ↓
   Scripts propios en GitHub Actions (process_bank_statements.py,
   process_peerberry_emails.py, process_myinvestor_emails.py — categorización/
   extracción vía API de Anthropic)
        ↓
   Notion: DB Movimientos (367d58ce...) y DB Rendimiento Inversiones (93eda06b...)
        ↓
   GitHub Action diario (sync-finance-data, 07:00) → genera finance_data.json en el repo
        ↓
   Dashboard (index.html consume finance_data.json en runtime)
```

Actualizado 22/08/2026: Relay.app quedó retirado por completo (confirmado por el usuario) — el diagrama ya no lo incluye. Movimientos se ingesta por CSV subido a mano a Drive, sin cadencia fija (por eso se eliminó el Guard G de `check_relay_gaps()`, que asumía carga regular vía Relay — ver `docs/DECISIONS.md` 2026-08-22). Peerberry y MyInvestor se cargan vía Gmail con los scripts propios ya migrados (ver tabla de estado más arriba).

Una sola cuenta bancaria. La categorización (concepto, fecha YYYY-MM-DD, importe negativo=gasto/positivo=ingreso, categoría) la hace `process_bank_statements.py` vía API de Anthropic, siguiendo el prompt vivo en la DB Notion "Prompts".

---

## Schema de finance_data.json

| Campo | Descripción |
|---|---|
| fecha | Fecha del movimiento (YYYY-MM-DD) |
| concepto | Descripción del movimiento |
| monto | Negativo=gasto, positivo=ingreso |
| categoria | Categoría asignada por Relay |
| nota | Texto libre por movimiento (col K de la hoja). Identifica qué fue la compra. Editable a mano; enriquecido por Claude solo en Compras |
| categoria_relay | Categoría original de Relay |
| verificado_claude | true / false |
| categoria_sugerida | Sugerencia de reclasificación por Claude |
| confianza | alta / media / baja |
| razon_verificacion | Explicación del criterio usado |
| fecha_verificacion | Fecha en que Claude verificó |

Claude solo escribe las últimas 5 columnas.

### Layout de columnas en la hoja Movimientos (importante)

- **A** fecha · **B** concepto · **C** importe · **D** categoría · **E** filtro de positivos (= importe si >0, si no 0; uso interno para gráficos de la hoja, NO se usa en el dashboard).
- **F–J** en uso (otros auxiliares). **La primera columna libre es K**, donde vive **Nota**.
- Regla: nunca escribir en E–J asumiendo que están libres. Cualquier campo nuevo va de K en adelante. El sync mapea por nombre de cabecera, no por letra.

---

## Categorías

### Excluidas del análisis principal
`Guille`, `Inversion`, `Talho Argentino` y `Amortización deuda` — ver `js/state.js` → `excludedCategories`. `Amortización deuda` (desde 2026-10-05): solo pagos extraordinarios de deuda (cancelaciones totales o parciales de préstamos y tarjetas) y el ingreso por la venta del Golf que los financia; las cuotas mensuales ordinarias siguen en su categoría habitual. Oculta en todo el dashboard, igual que Inversion. Ver `DECISIONS.md` 2026-10-05.

### Lista completa de categorías válidas
Salidas, Comer afuera, Combustible, Guille, Gastos coche, Compras, Gastos moto, Departamento, Club, Suscripciones, Gastos en conjunto, Inversion, Viajes, Nomina, Otros, Tarjeta, Supermercado, A revisar, Salud y Belleza, Amortización deuda

---

## Arquitectura del frontend

### Regla crítica de carga de scripts

```html
<script src="js/state.js"></script>
<script src="js/filters.js"></script>
<script src="js/insights.js"></script>
<script src="js/charts.js"></script>
<script src="js/app.js"></script>
```

`insights.js` debe cargar antes de `charts.js`: `renderKPIs` consume sus helpers (`getRendimientoLastMonths`, `getAportesLastMonths`).

Sin bloques `<script>` inline con lógica de negocio.

### Módulos

**js/state.js**
- `window.FINANCE_STATE`: raw, excludedCategories, activePeriod, activeMonth

**js/filters.js**
- `filteredData()` — filtra por periodo, mes y categorías excluidas. Consumida por charts.js y app.js.
- `setPeriod(m, el)` — actualiza activePeriod. "Todo" usa valor `999`.
- `setMonthFilter(m)` — actualiza activeMonth
- `populateMonthSelector(RAW)` — selector del tab Resumen

**js/insights.js** (añadido 2026-07-03)
- `detectRecurring()` — cargos recurrentes: mismo concepto e importe con tolerancia del 6% respecto del último importe del grupo (`RECURRING_AMT_TOLERANCE`), ≥3 cobros, mediana de intervalo 25–35 días. Estado activa/inactiva con ventana de 45 días desde `lastTxDate`. Devuelve también `diaHabitual` (mediana del día del mes) e `items`, que usa la proyección de fin de mes.
- Proyección de fin de mes (rombo azul, `renderMonthly()` en `js/charts.js`): gasto neto real del mes + recurrentes activos sin cobrar cuyo día habitual + 3 días no pasó + gasto variable medio de los días restantes en los 3 meses anteriores (sin cobros recurrentes). Ver DECISIONS 2026-10-21.
- `SUB_ALIASES` / `SUB_KEYWORDS` / `SUB_KEYWORDS_AMT` — clasificación y nombres legibles de suscripciones. Verificar alias periódicamente (los precios cambian).
- `renderSuscripciones()` — sección en Resumen (`#subs-card`).
- `computeInsights()` / `renderInsights()` — último mes completo vs. previo, top variaciones, alertas media+2σ (`#insights-card`).
- `getRendimientoLastMonths(n)` — suma `inversiones.ganancia` (EUR, Notion "Rendimiento Inversiones") de los últimos n meses. `getAportesLastMonths(n)` — helpers del KPI Ahorro real.
- `checkNominaFaltante()` (añadido 2026-07-23) — compara el mes calendario anterior al actual contra `window.FINANCE_STATE.nominas`; si no tiene entrada, devuelve ese mes (YYYY-MM) para que `renderInsights()` muestre un aviso en `#insights-card`. Margen de gracia de 5 días desde el inicio del mes en curso (nómina se cobra el último día hábil del mes). No requiere fuente de datos nueva: `nominas` ya combina la DB Notion "Nominas" con el fallback de Movimientos categoría "Nomina" vía `build_nominas()` en `sync_finance_data.py`.
- Detalle de reglas en `docs/DECISIONS.md`, entrada `[2026-07-03] Fase 2 analítica` y `[2026-07-23] (2)` para la alerta de nómina.

**js/charts.js**
- `formatEUR(v)` — fuente única del formateador EUR. No duplicar en otros módulos.
- `renderKPIs()` — tarjetas del Resumen: Última transacción (con alerta en rojo si hay movimientos pendientes de Organizar movimientos), Patrimonio invertido, Ahorro real 12m (balance + rendimiento, desglose de aportes), Ratio de endeudamiento (desde 2026-10-21, reemplaza a "Sin analizar por Claude").
- `computeDebtRatio(mesKey)` / `nominaHabitual(mesKey)` — ratio de endeudamiento mensual: cuotas de préstamos (vía `computeAmortizacion()` de app.js) + amortización e intereses de extractos revolving con cargo en el mes, sobre la nómina neta habitual. Ver `DECISIONS.md` 2026-10-21. La nómina de referencia ignora los ingresos con Nota "No habitual" y usa el paro (concepto DESEMPLEO, `tipo: "paro"` en `detalle`) solo si el mes no tiene nómina de empleador (`DECISIONS.md` 2026-12-02). Desde 2026-12, mientras no haya nómina de Krown en la DB Nominas, la referencia es la nómina prevista por contrato (`nomina_prevista` en finance_data.json, 2.766,13 € netos estimados); las nóminas de la DB que coinciden con un movimiento "No habitual" también se excluyen (`DECISIONS.md` 2026-12-04).
- `deuda_forecast` (finance_data.json, generado por `build_debt_forecast()` en `sync_finance_data.py`): pronóstico del ratio mes a mes (con `detalle` por préstamo y tarjeta desde 2026-10-22, que usa el tooltip de cambios contra el mes anterior) y mes de llegada al objetivo; `debt_forecast_history.json` guarda una entrada cada vez que cambia la llegada. Ver `DECISIONS.md` 2026-10-21 (forecast).
- `renderMonthly()` — barras ingresos/gastos por mes. Consume `filteredData()`. Eje Y en EUR.
- `renderDonut()` — donut de gastos por categoría. Consume `filteredData()`.

**js/app.js**
- `init()` — carga finance_data.json, inyecta en FINANCE_STATE, puebla selectores, rellena #last-updated, llama renderResumen()
- `renderResumen()` → renderKPIs + renderMonthly + renderDonut
- `renderCategorias()` — barras horizontales + tabla resumen (cat/movimientos/total/%) + lista transacciones
- `renderTransacciones()` — tabla filtrable por mes y categoría (ingresos y gastos)
- `renderGuille()` — KPIs (3) + chart mixto + tabla filtrable por mes
- `switchTab(tab, el)` — activa panel, llama render correspondiente
- Selectores: `populateTxMonthSelector`, `populateTxCatSelector`, `populateCatMonthSelector`, `populateGuilleMonthSelector`
- `populateCatMonthSelector` se llama también en `switchTab('categorias')` por compatibilidad con Safari

**index.html**
- Solo estructura HTML e imports. Sin lógica inline.
- Clases de altura de chart: `.chart-wrap` (260px), `.chart-wrap-tall` (320px), `.chart-wrap-xtall` (420px)

---

## Gráfico de Guille — especificación técnica

El gráfico mixto de Guille requiere configuración específica por la diferencia de escala entre datasets:

- Barras (Depositado, Gastado): rango típico 300–2000€/mes → eje Y izquierdo (`y`)
- Línea (Saldo acumulado): rango típico -2700 a +11000€ → eje Y derecho (`y2`)
- Ambos ejes formateados en EUR con `maximumFractionDigits: 0`
- `type: 'bar'` obligatorio a nivel raíz del chart (Chart.js 4 lo requiere aunque los datasets lo declaren individualmente)
- `interaction: { mode: 'index', intersect: false }` para tooltip unificado por mes
- Línea con `fill: true` y `backgroundColor: rgba(37,99,190,0.08)` para área bajo la curva
- Puntos con borde azul y fondo blanco para visibilidad sobre las barras
- Canvas en `.chart-wrap-xtall` (420px) para acomodar 18 meses sin compresión

---

## Tabs

| Tab | Función de render | Contenido |
|---|---|---|
| Resumen | renderResumen() | KPIs (4), periodo pills, selector mes, gráfico mensual EUR, donut categorías |
| Categorías | renderCategorias() | Selector mes, barras horizontales, tabla resumen por cat, lista transacciones |
| Transacciones | renderTransacciones() | Selector mes + categoría, tabla completa |
| Guille | renderGuille() | KPIs (3), chart mixto dual-Y, selector mes, tabla movimientos |
| Inversiones | renderInversiones() | ver sección "Tab Inversiones"; desde 2026-10-21 primera card "Capital total vs plan" (`renderInvPlanChart()`, curva ideal fija `CURVA_IDEAL_INV` hasta dic 2028) |
| Deuda | renderDeuda() | KPIs (5: deuda pendiente total, cuota mensual total, ratio de endeudamiento (sin subtítulo de objetivo desde 2026-10-21), TIN/TAE ponderado, estado extractos), curva del ratio de ene 2026 a dic 2028 (`renderDebtRatioChart()`: histórico con ratio real sobre ingresos cobrados, topado en 55 % con eje Y fijo hasta 60 % (`computeDebtRatioReal()`, DECISIONS 2026-12-04) + pronóstico de `deuda_forecast` + "Curva ideal" fija `CURVA_IDEAL_RATIO_DEUDA`; desde 2026-10-21 sin línea de objetivo, marca de llegada ni banderitas), sección Préstamos (`renderPrestamos()`) y sección Tarjetas de crédito (`renderTarjetasCredito()`: intereses histórico, `renderTarjetasChart()` (saldo aplazado real por tarjeta de ene 2026 al último extracto y pronóstico punteado hasta dic 2028 con saldo, TIN mensual y cuota aplicada (`cuotaAplicadaTarjeta()`) del último extracto; ver `DECISIONS.md` 2026-11-02 y 2026-12-02), cards por tarjeta) |

Las solapas Préstamos y Tarjeta de Crédito se unificaron en "Deuda" el 21/10/2026 (ver `DECISIONS.md` 2026-10-21, solapa Deuda); las secciones "Tab Préstamos" y "Tab Tarjeta de Crédito" de este documento describen hoy las dos secciones de esa solapa.

La solapa Talho Argentino se eliminó el 21/10/2026. Sus datos siguen en Notion: movimientos de categoría "Talho Argentino" en la DB Movimientos y gastos de los socios en la DB "Gastos del local" (ver `DECISIONS.md` 2026-10-21).

---

## Design system

- Fondo: `#f8f8f6` / Superficie: `#ffffff` / Max-width: 1100px
- Fuentes: DM Sans + DM Mono (Google Fonts)
- Verde: `#0d8a52` / Rojo: `#c94a30` / Ámbar: `#9a6200` / Azul: `#2563be`
- Border: `rgba(0,0,0,0.08)` / Shadow: `0 1px 3px rgba(0,0,0,0.06), 0 2px 8px rgba(0,0,0,0.04)`
- Border radius: 12px
- KPI values: `font-size:22px; font-weight:600` con color semántico
- Gastos siempre en positivo con color rojo
- Tooltips: `backgroundColor: #ffffff`, `borderColor: rgba(0,0,0,0.12)`, `borderWidth: 1`
- Mobile: KPI grid 2 columnas en ≤640px

---

## Flujo "Organizar Movimientos" — implementado 2026-06-04, migrado a Notion 2026-06-30

**Trigger:** escribir "Organizar Movimientos" en el chat de Claude.

**Qué hace Claude al recibir el trigger:**
1. Lee `finance_data.json` del repo (GitHub API) — ya generado desde Notion por `sync_finance_data.py`
2. **Verifica ediciones manuales pendientes de sync** (auditoría 2026-07, fila 1, agregado 2026-07-13): consulta `MAX("Last edited time")` de la DB Notion Movimientos (`367d58ce-928b-4e31-832d-07707f876365`, columna nativa `Last edited time` añadida a tal efecto) y la compara contra el campo `generated_at` de `finance_data.json`. Si Notion tiene ediciones más recientes que `generated_at`, dispara el workflow `sync-finance-data` (`POST .../actions/workflows/286832931/dispatches` con `{"ref":"main"}`) y espera a que termine antes de continuar, para no operar sobre un `finance_data.json` desactualizado.
3. Lee `reviewed_movements.json` del repo — lista de claves `fecha|concepto|monto` ya revisadas
4. Filtra candidatos no revisados por fase (PayPal, Uber, Amazon, Viajes)
5. Para PayPal/Uber/Amazon: busca en Gmail el recibo por fecha y remitente
6. Presenta propuestas al usuario fase a fase, una por una en el chat
7. Aplica aprobados escribiendo directo en Notion vía MCP (`notion-update-page`): localizar la página en la data source Movimientos (`367d58ce-928b-4e31-832d-07707f876365`) filtrando por Fecha+Concepto+Monto exactos (`notion-query-data-sources`, SQL), luego `notion-update-page` sobre la propiedad Categoria (select).
8. **Enriquecimiento de Nota** — para los movimientos procesados (prioridad *Compras*), genera la nota descriptiva y la escribe en la propiedad Nota (rich text) de la misma página:
   a. Si es Amazon → buscar el producto en Gmail (`auto-confirm@amazon.es`, `confirmar-envio@amazon.es`, `order-update@amazon.es`, `digital-no-reply@amazon.es` para Kindle) y casar por fecha/importe.
      No hay reglas automáticas por importe para Amazon: un cargo de 9,99€ puede ser un ebook Kindle y no Kindle Unlimited (cancelado en julio 2026). Siempre verificar en Gmail (decisión 2026-10-07).
   b. Si no es Amazon → buscar recibo del comercio en Gmail por ventana de fecha (±pocos días).
   c. Si no hay nada en Gmail → búsqueda web para identificar la tienda/marca.
   d. Si nada concluyente → dejar la nota en blanco (no inventar).
9. Actualiza `reviewed_movements.json` con todos los presentados (aprobados y rechazados)

**Cambio respecto al flujo anterior (basado en Sheets):** ya no hay concepto de "row" ni rango A1. La página de Notion se localiza por fecha+concepto+monto (misma clave que `reviewed_movements.json`, sin cambios en su formato) y se edita directo con `notion-update-page`, sin GitHub Actions ni `update-sheet-cells.yml` (eliminado el 30/06/2026). Esto elimina el espaciado de 30s entre dispatches y el protocolo de pausar Relay antes de escrituras batch — las escrituras MCP son inmediatas y no disparan workflows.

**Caso de fechas/montos duplicados:** si la query SQL devuelve más de una página con la misma combinación fecha+concepto+monto, Claude debe pedir confirmación al usuario indicando ambas antes de escribir, en vez de asumir cuál corresponde (paralelo al caso NYX*AIRservSpain documentado en el CHANGELOG bajo el flujo anterior).

**Registro:** `reviewed_movements.json` — lista plana de claves: `["fecha|concepto|monto", ...]` (monto como float)

**KPI:** alerta en rojo dentro de la card "Última transacción" del tab Resumen (desde 2026-10-21; antes card propia "Sin analizar por Claude"). Cuenta movimientos candidatos no en `reviewed_movements.json`, mismo criterio que antes.

## Vista ampliada de Viajes — implementado 2026-06-04

**Trigger para iniciar:** "Implementa la vista ampliada de Viajes en el tab Categorías"

**Contexto:** Al filtrar por categoría "Viajes" en el tab Categorías, debe aparecer una sección adicional debajo del gráfico que agrupa los movimientos por viaje y muestra el desglose por subcategoría.

**Fuente de datos de viajes:** Los viajes se definen por eventos del Google Calendar. Para el dashboard (sin acceso al calendar en runtime), los viajes se hardcodean como constante `TRIP_WINDOWS` en `app.js` — lista de objetos `{ name, start, end }`. Se actualiza manualmente cuando se añaden viajes nuevos. Viajes confirmados a incluir (con movimientos reales en el dataset):

```js
const TRIP_WINDOWS = [
  { name: 'Gijón',         start: '2025-07-06', end: '2025-07-11' },
  { name: 'Spain Run',     start: '2025-09-12', end: '2025-09-14' },
  { name: 'Hotel Natursun (oct)', start: '2025-10-25', end: '2025-10-26' },
  { name: 'Bagger Racing', start: '2025-11-07', end: '2025-11-09' },
  { name: 'Toledo',        start: '2025-12-08', end: '2025-12-14' },
  { name: 'Alojamiento en Francia', start: '2026-03-25', end: '2026-03-29' },
  { name: '45 Aniversario París',   start: '2026-04-18', end: '2026-04-18' },
  { name: 'Málaga',        start: '2026-05-01', end: '2026-05-03' },
  { name: 'Viaje a Portugal', start: '2026-05-08', end: '2026-05-10' },
];
```

**Subcategorías** (inferidas del concepto, función `tripSubcategory(concepto)`):
- Combustible: repsol, shell, esso, moeve, sanse, ballenoil, p.serv, certif, galp
- Peajes: autopista, bidegi, cofiroute, atlandes, autoroutes, ap-
- Alojamiento: hotel, airbnb, hostal, apartamento, booking
- Transporte: iberia, vueling, ryanair, renfe, ouigo, blabla, uber, parking
- Comida: (resto de gastos negativos)
- Otros: lo que no encaje

**Comportamiento UI:**
- Solo visible cuando `activeCatBarFilter === 'Viajes'` en `renderCategorias()`
- Selector de mes existente aplica también a esta sección
- Por cada viaje dentro del período filtrado: card con nombre, fechas, total y tabla de subcategorías (nombre + importe)
- Debajo de cada card: lista colapsable de transacciones individuales del viaje
- Viajes sin movimientos en el período filtrado no se muestran
- Estilo: mismas cards del design system, sin librerías nuevas

**Archivos a modificar:** solo `js/app.js` (añadir `TRIP_WINDOWS`, `tripSubcategory()`, y sección en `renderCategorias()`) e `index.html` si hace falta un contenedor HTML nuevo.

**Criterio de categorización comida-en-viajes (2026-08-25, ver `DECISIONS.md`):** todo gasto de comida cuya fecha caiga dentro de una ventana de `TRIP_WINDOWS` (con el buffer de 3 días de `getTripForDate()`) va a categoría "Viajes", no "Comer afuera" — antes de esta fecha el criterio era inconsistente entre viajes. Excepción: SERVIMATIC (máquina expendedora de un trabajo anterior de Mati) permanece siempre en "Comer afuera". Antes de recategorizar un gasto de comida como parte de un viaje, verificar que el comercio tenga sede en el destino (cadenas con múltiples sucursales en España — McDonald's, Café&Té, New York Burger, etc. — son la fuente más común de falsos positivos por caer dentro del buffer sin ser del viaje real).

---

## Categorías reembolsables

Las categorías listadas en `reimbursableCategories` (state.js) aplican netting: los ingresos de esa categoría restan al gasto bruto para calcular el gasto neto. Estas categorías son: Viajes, Club, Combustible, Comer afuera, Salidas, Gastos en conjunto.

La función canónica es `netExpenseByCategory(data)` en `charts.js`. No duplicar esta lógica en otros módulos.

El netting es siempre por categoría: un reembolso solo resta hasta el gasto bruto de su propia categoría. El gráfico Ingresos vs gastos suma `netExpenseByCategory()` por mes (DECISIONS 2026-12-04).

Los ingresos de categorías reembolsables **no** se suman a los ingresos totales en KPIs ni en el gráfico mensual.

La tabla de transacciones individuales siempre muestra los movimientos sin modificar — el netting es solo en los agregados.

---

## Convenciones importantes

- `formatEUR` vive solo en `charts.js`. No duplicar.
- `filteredData()` es la función canónica para obtener datos filtrados en el tab Resumen.
- El periodo "Todo" usa valor numérico `999` en `setPeriod`.
- Los gastos en KPIs se muestran como positivos — el color rojo comunica el signo.
- `populateCatMonthSelector()` se llama en `init()` Y en `switchTab('categorias')`.
- El gráfico de Guille necesita `type: 'bar'` a nivel raíz aunque use datasets mixtos.

---

## Estado actual del sistema

Dashboard sin bugs conocidos. Todos los tabs operativos, incluido el tab Inversiones (ya implementado, ver especificación de "Tab Inversiones" en este documento).

Próxima fase posible:
- Insights automáticos vía Claude API — ya implementado en js/insights.js (2026-07-03)
- Detección de anomalías — ya implementado (alertas media+2σ, js/insights.js)
- Capa de verificación (verification_data.json) — pendiente, sin implementar
- Ver docs/ROADMAP.md para el resto de pendientes

---

## Regla de trabajo obligatoria

1. Revisar todos los docs/ antes de implementar
2. Registrar decisiones en DECISIONS.md
3. Implementar
4. Actualizar CHANGELOG.md
5. Actualizar ROADMAP.md si aplica
6. Actualizar este documento si el contexto general cambia

---

## Mobile responsive (estado actual)

Breakpoints activos:
- `@media(max-width:640px)` — layout principal mobile
- `@media(max-width:380px)` — pantallas muy pequeñas (oculta header-meta)

Alturas de charts:
| Clase | Desktop | Mobile (≤640px) |
|---|---|---|
| `.chart-wrap` | 260px | 200px |
| `.chart-wrap-tall` | 320px | 240px |
| `.chart-wrap-xtall` | 340px | 260px |

Patrones CSS establecidos:
- Tabs: `width:100%`, cada `.tab` con `flex:1`
- Filtros: `flex-wrap:wrap` en `.filter-row`
- Selects: `flex:1; min-width:0; max-width:220px`
- KPIs con valores monetarios: `font-size: clamp(16px, 4vw, 22px)`

---

## Gráfico Guille — especificación actual

- **Ventana temporal:** últimos 12 meses disponibles en los datos
- **Saldo acumulado:** calculado desde el origen histórico completo, recortado a los últimos 12 para visualización
- **Ejes:** Y izquierdo = barras (dep/gas), Y derecho = línea saldo acumulado
- **Tipo raíz Chart.js:** `type:'bar'` obligatorio


---

## Migración Inversiones: Sheets → Notion (COMPLETA, 10/07/2026)

**Objetivo (cumplido):** reemplazar la hoja `Inversiones` del Sheet por la DB Notion `Rendimiento Inversiones` (data source `93eda06b-9207-4589-b3f0-66be10ab9caf`, dentro de Finance Tracker), como única fuente de capital y rendimiento del tab Inversiones.

**Schema:** Fecha (título), Plataforma (select: Peerberry/MyInvestor), Periodo (select: Semanal/Mensual), Ganancia (number, €), Capital total (number, € — capital de esa plataforma específica, no combinado), Fecha reporte (date).

**Fuente de los datos — correos, NO la antigua columna "Rendimiento %" del Sheet:**
- Peerberry: `info@peerberry.com`, asunto "Account summary overview", semanal. Campo "Interest income" = rendimiento de esa semana en €. Campo "Profit" (bloque Portfolio) = acumulado desde el origen de la cuenta. Capital de Peerberry en un momento = Invested funds + Available balance.
- MyInvestor: `comunicaciones@myinvestor.es`, asunto "Rentabilidad de tu cartera en [mes]", mensual. Campo "GANANCIAS ... En [mes]" = rendimiento neto de aportaciones de ese mes en €, directo, sin cálculo. Campo "VALOR DE TU CARTERA" = capital.

**Por qué no la columna "Rendimiento %" del Sheet:** mezclaba depósitos y rentabilidad real — el valor mensual que cargaba era el balance total de la cartera, no un % de retorno puro. Verificado empíricamente el 10/07/2026 comparando ambos cálculos mes a mes: diferencias de decenas de puntos porcentuales en varios meses (ej. junio 2026 Peerberry: 126,42% en el Sheet vs. 0,31% con la fórmula correcta).

**Backfill:** MyInvestor 19 meses (dic 2024–jun 2026), Peerberry 18 meses (dic 2024–may 2026), ambos sin huecos, sin cambios respecto a la carga inicial.

**Migración de `build_inversiones()` (10/07/2026, auditoría fila 4):** reescrita para derivar `capital` y `rendimiento` de `by_month` (la misma estructura que ya construye `_aggregate_rendimiento_by_month()` para `ganancia`/`kpi`/`rendimiento_mensual`), en vez de leer la hoja Sheets. Eliminados del script: `get_service()`, `read_range()`, `SHEET_ID`, `FINANZAS_SHEET`, `GOOGLE_SERVICE_ACCOUNT`/`SA_JSON`, los imports `google.oauth2`/`googleapiclient`, y las funciones de parseo posicional (`parse_amount`, `parse_pct`, `parse_mes_label`, `parse_date`) que solo servían para leer el Sheet. El workflow `sync-finance-data.yml` ya no instala `google-auth`/`google-api-python-client` ni pasa `GOOGLE_SERVICE_ACCOUNT`/`SHEET_ID`.

**Rendimiento %:** ahora usa la misma fórmula que `build_rendimiento_mensual()` (ganancia del mes / saldo medio, promedio entre capital de cierre del mes anterior y el actual) — metodología de MyInvestor, ya usada en el KPI de Resumen. Los valores históricos cambiaron respecto a la versión anterior por el motivo explicado arriba.

**Limitación aceptada (decisión explícita del usuario, 10/07/2026):** el backfill de Notion solo llega hasta diciembre 2024; el Sheet tenía historial de capital desde marzo 2024. El gráfico de Capital del tab Inversiones ahora arranca en diciembre 2024 (9 meses menos de historial). No se hizo backfill adicional a Notion para esos 9 meses.

**Validación pre-despliegue:** capital y rendimiento generados por la nueva función se compararon mes a mes contra el `finance_data.json` de producción (fuente Sheets) antes de desplegar. Detalle completo en `docs/DECISIONS.md`, entrada `[2026-07-10]`.

**Secret `GOOGLE_SERVICE_ACCOUNT_JSON`:** ya no se usa en ningún workflow del repo (verificado). Pendiente de borrado manual por el usuario desde GitHub → Settings → Secrets (acción de configuración de seguridad, no delegable).

---

## Tab Inversiones — especificación actual

**Fuente de datos:** `window.FINANCE_STATE.inversiones`, populado en `init()` desde `finance_data.json`. Se actualiza automáticamente con el sync diario — no requiere intervención manual.

**KPIs (4):**
- Capital total = Peerberry + MyInvestor último mes
- MyInvestor capital (último mes)
- Peerberry capital (último mes, muestra '—' si es 0)
- Rendimiento acumulado MyInvestor: producto de (1 + r/100) para todos los meses con % disponible

**Gráfico 1 — Capital apilado:**
- Tipo: `bar` apilado (`stack: 'capital'`)
- Datasets: Peerberry (ámbar), MyInvestor (verde)
- Tooltip muestra total apilado en footer
- Peerberry: activa, con reportes semanales vía Notion — capital de 11.720,08 € reportado el 05/07/2026 (no liquidada; corregido 10/07/2026)

**Gráfico 2 — Rendimiento %:**
- Tipo: `bar` agrupado
- MyInvestor negativo → rojo; MyInvestor positivo → verde
- Peerberry negativo → ámbar tenue; positivo → ámbar sólido
- Eje Y formateado con signo (+/-)
- Desde 10/07/2026: % = ganancia del mes / saldo medio (promedio capital mes anterior/actual), fuente DB Notion "Rendimiento Inversiones". Antes venía de la columna "Rendimiento %" del Sheet (mezclaba depósitos con rentabilidad real).

**Ventana temporal:** dinámica — todos los meses disponibles en la DB Notion "Rendimiento Inversiones" (desde diciembre 2024). Se extiende automáticamente con cada sync.

---

## Tab Préstamos — implementado 2026-08-03

**Objetivo:** seguimiento de préstamos personales pendientes (capital, cuota, capital pendiente, cuadro de amortización).

**DB Notion "Prestamos"** (bajo Finance Tracker, data source `ddce76bd-0a56-4b41-8721-92af35bcd83f`):
Schema: Nombre (title), Entidad (rich text), Capital inicial (number, €), Cuota mensual (number, €), TIN (number, formato percent — se guarda como fracción, ej. 0.055 = 5,5%), Plazo meses (number), Fecha inicio (date), Fecha fin (date), Día de cobro (number, desde 2026-10-21: día del mes del cargo; vacío = día de Fecha inicio; los cuatro préstamos activos = 1, verificado con los cargos de Movimientos: PRES.80194189697, PRES.32664031137 y PRES.32334358886 el día 1; SABADELL CONSUMER entre el 1 y el 5, día contractual 1 según Fecha fin 01/08/2034), Nº préstamo (rich text), Finalidad declarada (rich text), Uso real (select: Talho Argentino/Vehículo/Personal/Otro), Estado (select: Activo/Cancelado), Notas (rich text).

**Préstamos activos cargados (03/08/2026):**
1. MicroBank (CaixaBank) — 15.000€, cuota 246,83€, TIN 5,75%, fin 04/2030, uso Personal.
2. CaixaBank — 15.000€, cuota 193,49€, TIN 5,5%, fin 05/2034. Finalidad declarada en el contrato: Vehículos. Uso real: Talho Argentino (confirmado por el usuario — coincide con `PRES.32664031137` ya categorizado como financiación de Talho en las reglas de "Organizar Movimientos"; no hay conflicto entre ambas fuentes, solo aclaración documental sobre el destino real del dinero vs. el motivo original de la solicitud).
3. CaixaBank abono inmediato — 10.000€, cuota 277,95€, TIN 14,93%, fin 11/2027, uso Personal. Hoy en Notion como "CaixaBank - Moto de Guille" (uso Otro, se descuenta de los ingresos de Guille), contrato 9620.323-343588-86. Amortización parcial de 300 € el 21/10/2026 (reducir cuota): cuota vigente 252,82 €, ver DB "Amortizaciones anticipadas".
4. Sabadell Consumer Finance (financiación VW Golf vía Flexicar) — 16.761,37€, cuota 218,12€, TIN 7,99%, fin 08/2034, uso Vehículo.

**Sync (`scripts/sync_finance_data.py`):** `fetch_prestamos_notion()` + `build_prestamos()` leen la DB vía API REST y excluyen préstamos con Estado = Cancelado. Salida: clave `prestamos` en `finance_data.json`, un array de objetos `{nombre, entidad, capital_inicial, cuota_mensual, tin, plazo_meses, fecha_inicio, fecha_fin, numero_prestamo, finalidad_declarada, uso_real, estado, notas, dia_cobro, amortizaciones_anticipadas}`. Requiere env var `NOTION_PRESTAMOS_DATA_SOURCE_ID` (ya seteada en `sync-finance-data.yml`).

**DB Notion "Amortizaciones anticipadas"** (desde 2026-10-21, bajo Finance Tracker, data source `03d6c0a0-3bc5-4bc5-88b3-e26cad479e88`, ID con fallback en `NOTION_AMORTIZACIONES_DS_ID`): una fila por amortización parcial. Schema: Nombre (title), Préstamo (relación con Préstamos), Fecha (date), Importe amortizado, Intereses liquidados, Comisión, Total liquidado, Nueva cuota, Capital pendiente tras amortización (number, €), Tipo (select: Reducir cuota/Reducir plazo), Vencimientos pendientes (number), Justificante (Drive) (url), Notas (rich text). `fetch_amortizaciones_notion()` + `build_amortizaciones()` las agrupan por préstamo. "Cuota mensual" de Préstamos queda como la cuota original del contrato. Ver `DECISIONS.md` 2026-10-21 (amortizaciones anticipadas).

**Cálculo del cuadro de amortización — decisión clave:** no se sincronizan las cuotas individuales desde Notion (evita cientos de filas por préstamo). En su lugar, `js/app.js` calcula todo en el cliente:
- `computeAmortizacion(prestamo)`: sistema francés estándar — interés mensual = saldo × (TIN/12), amortización = cuota − interés, iterando `plazo_meses` veces desde `fecha_inicio`. Puede diferir en céntimos del cuadro real del banco por convenciones de conteo de días, aceptado como suficiente para seguimiento personal.
- `computeAmortizacion()` aplica las amortizaciones anticipadas antes de la primera cuota posterior: "Reducir cuota" toma la "Nueva cuota" del banco (o la recalcula sobre las cuotas restantes), "Reducir plazo" mantiene la cuota y acorta el cuadro.
- `capitalPendienteHoy(prestamo, schedule)`: recorre el cuadro calculado y devuelve el saldo de la última cuota con fecha ≤ hoy, menos las amortizaciones anticipadas hechas entre esa cuota y hoy.
- Fechas de cuota: `fechaCuotaPrestamo()` (usa `dia_cobro` si existe) y `fechaLocalISO()`; no usar `toISOString()` para fechas del cuadro (en horario de Madrid resta un día). El cuadro (`filasCuadroPrestamo()`) muestra cada amortización anticipada en fila propia con su fecha real.
- `cuotaVigente(prestamo, schedule)`: cuota de la próxima cuota del cuadro (la usan la card y los totales de `renderDeuda()`).
- `renderPrestamos()`: desde 2026-10-21 ya no pinta KPIs (los unifica `renderDeuda()`); devuelve totales (pendiente, cuotas y tipo ponderado de préstamos con capital pendiente) y pinta una tarjeta por préstamo (barra de progreso, cuota, TIN, fecha fin, notas si existen, botón para expandir/colapsar el cuadro de amortización completo vía `togglePrestamoTabla()`).

**Mantenimiento:** no hay sync automático de bancos — actualizar manualmente en Notion si cambian las condiciones de un préstamo (refinanciación) o al dar de alta uno nuevo (Estado = Activo se sincroniza; Cancelado se excluye). Las amortizaciones anticipadas se cargan como fila nueva en la DB "Amortizaciones anticipadas", con los datos del justificante del banco, sin tocar la fila del préstamo.

---

## Tab Tarjeta de Crédito — implementado 2026-09-02

**Objetivo:** seguimiento de tarjetas de crédito revolving (aplazado), a diferencia de Préstamos que es cuota fija/plazo cerrado.

**DB Notion "Tarjetas de Crédito Revolving"** (bajo Finance Tracker, data source `7ca19b93-347f-4cbf-8dde-753d16babf77`): una fila por tarjeta por periodo de liquidación. Schema: Nombre (title), Tarjeta (select: IKEA/Visa Classic), Contrato (rich text), Periodo liquidación (date, rango), Fecha de cargo (date), Cuota mensual elegida (number), Aplazado periodo anterior (number), Operaciones del periodo (number), Amortización (number), Intereses del periodo (number), Aplazado próximo periodo (number), CER % (number), TIN mensual % (number), TIN anual % (number), TAE % (number), Límite crédito inicial (number), Límite disponible (number), Fecha proyectada cierre deuda (date), Notas (rich text).

**Tarjetas cargadas (02/09/2026):**
1. IKEA (CaixaBank Payments & Consumer, contrato WY 7230097) — límite 1.200€, TIN 1,74%/20,88%, TAE 23%. 4 periodos (may–ago 2026); los primeros 3 sin actividad revolving (solo 2 compras fraccionadas a 0% TIN — IKEA SAN SEBASTI y ECOMMERCE NEW), el 4º arranca la disposición revolving de 1.000€.
2. Visa Classic (CaixaBank Payments & Consumer, contrato 9613.18.0486311-07) — límite 3.000€ (compartido entre todas las tarjetas del contrato), TIN 1,20%/14,40%, TAE 15,39%. 3 periodos (jun–ago 2026), saldos encadenados sin huecos.

**Nota sobre otras tarjetas del usuario:** existe una tercera tarjeta "MyCard" (contrato 9613.18.9260197-98) que opera en modalidad "pago total" (no revolving, sin interés) — sus movimientos ya se cargan vía el CSV de Movimientos, por lo que deliberadamente NO se incluye en esta DB (evitar duplicar). Al procesar extractos nuevos de esta carpeta de Drive, verificar siempre el número de contrato contra los dos conocidos arriba antes de cargar.

**Sync (`scripts/sync_finance_data.py`):** `fetch_tarjetas_credito_notion()` + `build_tarjetas_credito()` leen la DB vía API REST. Salida: clave `tarjetas_credito` en `finance_data.json`, lista plana de objetos (uno por tarjeta por periodo), ordenada por tarjeta y periodo_inicio. Data source ID hardcodeado con fallback vía env var `NOTION_TARJETAS_CREDITO_DATA_SOURCE_ID` (mismo patrón que Nominas — no requiere secret nuevo de GitHub Actions).

**Diferencia clave con Préstamos:** el saldo aplazado NO se recalcula en cliente — se toma tal cual viene de Notion (que a su vez viene tal cual del extracto del banco). No hay `computeAmortizacion()` equivalente para estas tarjetas.

**Frontend:**
- `renderTarjetasCredito()` (`js/app.js`): agrupa `tarjetasCredito` por campo `tarjeta`, ordena periodos por `periodo_inicio`. Usa el último periodo de cada tarjeta para la tarjeta individual (saldo, barra límite disponible/dispuesto, TAE, cuota aplicada y elegida si difiere, fecha de cierre proyectada) y expone un histórico colapsable (`toggleTarjetaHistorico()`) con todos los periodos cargados. KPIs: saldo aplazado total (suma del último periodo de cada tarjeta), intereses pagados histórico (suma de `intereses_periodo` de TODOS los periodos cargados, no solo el último), TAE promedio ponderado por saldo actual. Desde 2026-10-21 solo pinta la card de intereses históricos en `tarjetas-kpis`; saldo, cuotas aplicadas (máximo entre elegida y amortización + intereses del último extracto, `DECISIONS.md` 2026-12-02), TAE ponderada y estado de extractos los devuelve a `renderDeuda()`.
- `renderTarjetasChart()` (`js/charts.js`): línea de evolución de `aplazado_proximo` por tarjeta, eje X = mes de cierre del periodo (`periodo_fin`). Si una tarjeta no tiene fila en un mes dado, mantiene el último saldo conocido (no corta la línea) — el saldo real no cambia hasta el próximo extracto.

**Mantenimiento:** no hay sync automático de bancos — actualizar Notion manualmente al recibir un extracto nuevo (skill `organizar-tarjetas-credito`).

**Aviso de extracto faltante:** `tarjetaExtractoStatus()` (KPI "Estado extractos") y `find_pending.py` (skill `organizar-movimientos`) usan la misma regla: próximo cierre de periodo (mismo día del mes siguiente al último `periodo_fin`) + 3 días. `find_pending.py` además confirma con el cargo de la tarjeta en Movimientos. Ver `DECISIONS.md` 2026-12-02.

### Operaciones individuales — implementado 2026-09-03

**DB Notion "Operaciones Tarjetas de Crédito"** (data source `a7826aab-f105-4096-91f5-27903d97d60c`), relacionada (relation dual) con "Tarjetas de Crédito Revolving" vía la propiedad "Periodo liquidación" / "Operaciones". Schema: Concepto (title), Tarjeta (select: IKEA/Visa Classic), Fecha operación (date), Importe (number), Tipo (select: Compra normal/Fraccionada 0%/Disposición revolving/Otro), Cuotas (rich text), Periodo liquidación (relation), Notas (rich text).

**Criterio clave:** una operación es un evento único (la compra o disposición original), no una fila por cuota mensual. Una fraccionada a 10 cuotas es UNA fila, vinculada al periodo donde aparece por primera vez; el campo Cuotas guarda el progreso (ej. "8/10").

**Sync:** `fetch_tarjetas_operaciones_notion()` + `build_tarjetas_operaciones()` en `sync_finance_data.py`. Clave `tarjetas_credito_operaciones` en `finance_data.json`. Data source ID hardcodeado con fallback vía env var `NOTION_TARJETAS_OPERACIONES_DATA_SOURCE_ID` (mismo patrón que Tarjetas de Crédito Revolving).

**Frontend:** `renderTarjetasCredito()` agrega un segundo desplegable "Ver operaciones (n)" por tarjeta (`toggleTarjetaOperaciones()`), filtrando por nombre de tarjeta y ordenando por fecha descendente.

**Ingesta:** skill `organizar-tarjetas-credito` ampliado para extraer y cargar operaciones individuales de cada extracto nuevo, además del resumen de periodo.

---

## Escritura de notas en Movimientos — obsoleto (migrado a Notion)

Esta sección describía el flujo antiguo por Google Sheets (`update-sheet-cells.yml`, modo `FIND_AND_UPDATE`, columna K). Ese workflow se eliminó el 30/06/2026. El flujo vigente escribe directo en la DB Notion "Movimientos" vía `notion-update-page` (propiedad Nota, rich text), localizando la página por Fecha+Concepto+Monto exactos. Ver sección "Flujo Organizar Movimientos" más arriba para el detalle completo, incluida la identificación de compras Amazon vía Gmail y el criterio de nota para cuotas/pagos fraccionados.

