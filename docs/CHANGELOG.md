## 2026-12-04 Curva del ratio: histórico y pronóstico unidos

- `js/charts.js` (`renderDebtRatioChart()`): la serie del pronóstico arranca en el último mes
  cerrado con su valor histórico (sin punto ni tooltip), así la línea sólida y la punteada quedan
  unidas. Pedido por Matías.

## 2026-12-04 Curva del ratio: tope 55 %, eje Y fijo en 60 %

- `js/charts.js`: `TOPE_RATIO_REAL` pasa de 100 a 55 y nuevo `MAX_EJE_RATIO = 60` como máximo del
  eje Y. Pedido por Matías. Ver `DECISIONS.md` 2026-12-04.

## 2026-12-04 Curva del ratio: histórico real, tope 100 %

- `js/charts.js`: nuevas `ingresoRealMes()` y `computeDebtRatioReal()`; `renderDebtRatioChart()`
  dibuja el histórico con el ratio real topado en 100 % (triángulo si se topa) y arranca el
  pronóstico en el mes en curso con el ratio bancario; eje Y con máximo 100 %. La tarjeta del
  Resumen muestra los meses anteriores con el ratio real.
- `js/app.js` (`renderDeuda()`): el KPI del ratio muestra cuotas / nómina de referencia y el ratio
  real del último mes cerrado si difiere más de 5 pp. Pedido por Matías. Ver `DECISIONS.md`
  2026-12-04.

## 2026-12-04 Nómina prevista por contrato (Krown) y no habituales en la DB Nominas

- `scripts/sync_finance_data.py`: nueva `NOMINA_PREVISTA` y `_nomina_prevista_activa()`;
  `_nomina_habitual()` la usa como referencia hasta la primera nómina de Krown; `insumos` del
  forecast registra `nomina_prevista`; `finance_data.json` exporta `nomina_prevista`.
  `build_nominas()` marca `habitual: false` las nóminas de la DB que coinciden en mes e importe con
  un movimiento con Nota "No habitual" (Segula 27/11).
- `js/charts.js`: `nominaPrevistaActiva()` en `nominaHabitual()`; la tarjeta del ratio indica
  "(prevista Krown)". `js/app.js` carga `nominaPrevista`. Pedido por Matías. Ver `DECISIONS.md`
  2026-12-04.

## 2026-12-04 Gasto neto mensual por categoría en el gráfico Ingresos vs gastos

- `js/charts.js` (`renderMonthly()`): el gasto neto de cada mes, el rombo de ritmo promedio y el
  rombo de proyección se calculan sumando `netExpenseByCategory()` en vez de restar todos los
  reembolsos del total. Un ingreso reembolsable ya no puede anular gastos de otras categorías.
  Pedido por Matías. Ver `DECISIONS.md` 2026-12-04.

## 2026-12-02 Nómina de referencia: no habituales y paro provisional

- `scripts/sync_finance_data.py` (`build_nominas()`, `_nomina_habitual()`) y `js/charts.js`
  (`nominaHabitual()`): las entradas de `detalle` marcan `tipo: "paro"` (concepto DESEMPLEO, también
  en meses con nómina en la DB) y `habitual: false` (Nota "No habitual"). La referencia usa el pago
  de empleador del mes o, si no hay, el paro.
- Dato en Notion: NOMINA (TRF) 551,50 € (27/11) con Nota "No habitual. Pago Segula...". Pedido por
  Matías. Ver `DECISIONS.md` 2026-12-02.

## 2026-12-02 Cuota aplicada de tarjetas revolving

- `js/charts.js`: nueva `cuotaAplicadaTarjeta()` (máximo entre cuota elegida y amortización +
  intereses del último extracto); el pronóstico del saldo aplazado la usa en vez de la elegida.
- `js/app.js`: el KPI "Cuota mensual total" suma la cuota aplicada; la ficha de cada tarjeta muestra
  "Cuota aplicada" y la elegida debajo cuando difiere.
- `scripts/sync_finance_data.py`: nueva `_cuota_aplicada_tarjeta()` en `_proyeccion_tarjetas()` y en
  `insumos.tarjetas`. Pedido por Matías. Ver `DECISIONS.md` 2026-12-02.

## 2026-12-02 Extractos de noviembre y corrección de Visa Classic octubre

- Cargados en Notion IKEA - Noviembre 2026 y Visa Classic - Noviembre 2026 (sin operaciones nuevas).
  Las dos tarjetas pasan a cuota elegida de 5 € y el banco aplica la cuota mínima.
- Dato corregido en Notion: Visa Classic - Octubre 2026 se había cargado con cuota de 100 €. El cargo
  real del 01/11 fue de 56,44 € (Movimientos), así que amortización pasa de 67,25 a 23,69, aplazado
  próximo de 2.475,34 a 2.518,90 (coincide con el aplazado anterior del extracto de noviembre) y
  cuota elegida de 100 a 5. Sin cambios de código.

## 2026-12-02 Aviso de extracto de tarjeta faltante

- `js/app.js` (`tarjetaExtractoStatus()`): el KPI "Estado extractos" calcula la fecha esperada desde
  el último `periodo_fin` (próximo cierre + 3 días) en vez de `fecha_cargo` + 5 días. Con los datos
  del 02/12 marca pendientes IKEA y Visa Classic de noviembre.
- `docs/skills/organizar-movimientos/scripts/find_pending.py`: nuevo bloque "EXTRACTOS DE TARJETA
  FALTANTES" al inicio, con la misma regla y confirmación por cargo de la tarjeta en Movimientos.
- `docs/skills/organizar-movimientos/SKILL.md`: paso 5, avisar a Matías del extracto faltante antes
  de las fases. Pedido por Matías. Ver `DECISIONS.md` 2026-12-02.

## 2026-11-16 — Categoría de la tarjeta IKEA revolving

- Dato corregido en Notion: CAIXABANK PAYMENT -104,75 € (05/11) pasa de Gastos coche a Tarjeta, nota
  "Tarjeta IKEA". Sin cambios de código. Ver `DECISIONS.md` 2026-11-16.

## 2026-11-02 — Pronóstico del saldo aplazado (solapa Deuda)

- `js/charts.js` (`renderTarjetasChart()`): el gráfico pasa a ene 2026 - dic 2028, con saldo
  real sólido y pronóstico punteado por tarjeta a partir del último extracto (saldo, TIN mensual
  y cuota elegida leídos del extracto). Se elimina la serie de fraccionado 0% de IKEA. Pedido por
  Matías. Ver `DECISIONS.md` 2026-11-02.

## 2026-10-30 Corte de recurrentes inactivos a 120 días

- `js/insights.js`: `RECURRING_HIDE_DAYS` baja de 180 a 120 días. Aplica a Suscripciones y a
  "Otros cargos recurrentes". Pedido por Matías. Ver `DECISIONS.md` 2026-10-30.

## 2026-10-22 — Tooltip de cambios en el pronóstico del ratio

- `scripts/sync_finance_data.py` (`build_debt_forecast()`, `_proyeccion_tarjetas()`): cada mes
  de `deuda_forecast.meses` incluye `detalle` por préstamo y tarjeta.
- `js/charts.js` (`renderDebtRatioChart()`, nueva `sumarMesRatio()`): el tooltip del pronóstico
  muestra los cambios contra el mes anterior por préstamo o tarjeta y la variación del ratio.
  Ver `DECISIONS.md` 2026-10-22.

## 2026-10-21 — Curva ideal de inversiones desde septiembre 2026

- `js/app.js` (`renderInvPlanChart()`): la curva ideal se dibuja desde septiembre 2026 (mes
  base, igual al capital real), sin repetir el histórico anterior. Pedido por Matías.

## 2026-10-21 — Capital total vs plan (solapa Inversiones)

- `index.html`: card "Capital total vs plan" (`#chart-inv-plan`) arriba de los gráficos de la
  solapa Inversiones.
- `js/app.js`: `renderInvPlanChart()` y `CURVA_IDEAL_INV` (serie fija). Ver `DECISIONS.md`
  2026-10-21 (curva ideal de inversiones).

## 2026-10-21 — Curva ideal v2 (deuda 0 en diciembre 2028)

- `js/charts.js`: `CURVA_IDEAL_RATIO_DEUDA` recalculada con amortización fija de 787,69 €/mes
  desde abril 2027 para llegar a deuda 0 en diciembre 2028. Ver `DECISIONS.md` 2026-10-21
  (curva ideal v2).

## 2026-10-21 — Card de ratio del Resumen sin objetivo

- `js/charts.js` (`renderKPIs()`): la card "Ratio de endeudamiento" del Resumen deja de mostrar
  "· objetivo 30%" en el subtítulo, pedido por Matías; queda "cuotas / nómina". Se mantienen
  el semáforo de color y el borde rojo por encima de 35% (`OBJETIVO_RATIO_DEUDA` ya no se
  muestra en ningún texto del dashboard).

## 2026-10-21 — KPI de ratio en la solapa Deuda sin objetivo

- `js/app.js` (`renderDeuda()`): el KPI "Ratio de endeudamiento" deja de mostrar el subtítulo
  "Objetivo 30% · x pp por encima / cumplido", pedido por Matías. Se mantienen el valor, el
  semáforo de color y el borde rojo por encima de 35%. La card del Resumen no cambia.

## 2026-10-21 — Curva ideal en el gráfico del ratio de endeudamiento

- `js/charts.js`: `renderDebtRatioChart()` reemplaza la línea "Objetivo 30%" por "Curva ideal"
  (`CURVA_IDEAL_RATIO_DEUDA`, serie fija); se quitan la marca y el texto de llegada al
  objetivo y las banderitas de cambios de pronóstico.
- `index.html`: se quita `#ratio-deuda-llegada`.
- Ver `DECISIONS.md` 2026-10-21 (curva ideal).

## 2026-10-21 — Forecast del ratio de endeudamiento

- `scripts/sync_finance_data.py`: `build_debt_forecast()` (port a Python de
  `fechaCuotaPrestamo()`, `computeAmortizacion()` y `nominaHabitual()`, más proyección de
  tarjetas revolving) y `update_debt_forecast_history()`. Nueva clave `deuda_forecast` en
  `finance_data.json`.
- Nuevo `debt_forecast_history.json` (raíz del repo), primera entrada 21/10/2026 con llegada
  diciembre 2027. `.github/workflows/sync-finance-data.yml` lo agrega al commit.
- `js/charts.js`: `renderDebtRatioChart()` con eje ene 2026 a dic 2028
  (`FIN_CURVA_RATIO_DEUDA`), histórico, pronóstico, mes de llegada y banderitas de cambios.
- `js/app.js`: `FINANCE_STATE.deudaForecast`. `index.html`: línea de texto con la llegada
  estimada (`#ratio-deuda-llegada`).
- Ver `DECISIONS.md` 2026-10-21 (forecast del ratio de endeudamiento).

## 2026-10-21 — Día de cobro de los préstamos restantes

- Notion: "Día de cobro" = 1 en MicroBank - SEAT Ibiza, Sabadell Consumer Finance - VW Golf y
  CaixaBank - Talho Argentino, según los cargos reales en Movimientos. Solo cambia el cuadro
  del Golf (antes día 25); Ibiza y Talho ya caían el día 1.

## 2026-10-21 — Cuadro de préstamos: día de cobro, fechas locales, fila de amortización anticipada

- Notion: propiedad "Día de cobro" en Préstamos; "CaixaBank - Moto de Guille" = 1.
- `scripts/sync_finance_data.py`: `build_prestamos()` exporta `dia_cobro`.
- `js/app.js`: nuevas `fechaLocalISO()`, `fechaCuotaPrestamo()` y `filasCuadroPrestamo()`;
  `computeAmortizacion()` y `capitalPendienteHoy()` dejan de usar `toISOString()` (restaba un
  día). El cuadro muestra las amortizaciones anticipadas en fila propia y quita la columna
  "Anticipada".
- Ver `DECISIONS.md` 2026-10-21 (día de cobro).

## 2026-10-21 — Amortizaciones anticipadas de préstamos

- Notion: nueva DB "Amortizaciones anticipadas" (data source
  `03d6c0a0-3bc5-4bc5-88b3-e26cad479e88`) con relación a Préstamos. Primera fila: Moto de
  Guille, 21/10/2026, 300 € (reducir cuota, nueva cuota 252,82 €). En Préstamos se completó
  el Nº préstamo de "CaixaBank - Moto de Guille" (9620.323-343588-86).
- `scripts/sync_finance_data.py`: `fetch_amortizaciones_notion()` y
  `build_amortizaciones()`; `build_prestamos()` agrega `amortizaciones_anticipadas` a cada
  préstamo. Nueva constante `NOTION_AMORTIZACIONES_DS_ID` con fallback (sin cambios en el
  workflow).
- `js/app.js`: `computeAmortizacion()` aplica las amortizaciones anticipadas (campo
  `anticipada` por cuota), `capitalPendienteHoy()` las descuenta hasta hoy, nueva
  `cuotaVigente()`. `renderPrestamos()` usa la cuota vigente en card y totales, muestra lo
  amortizado y la columna "Anticipada" en el cuadro.
- Ver `DECISIONS.md` 2026-10-21 (amortizaciones anticipadas).

## 2026-10-21 — Card de ratio del Resumen: objetivo 30%

- `js/charts.js` (`renderKPIs()`): el subtítulo de la card "Ratio de endeudamiento" muestra
  "objetivo 30%" (constante `OBJETIVO_RATIO_DEUDA`) en lugar de "límite 35%". Semáforo y
  borde sin cambios.
- Ver `DECISIONS.md` 2026-10-21 (solapa Deuda).

## 2026-10-21 — Solapa Deuda (unifica Préstamos y Tarjeta de Crédito)

- `index.html`: los botones y paneles `tab-prestamos` y `tab-tarjetas` se reemplazan por
  `tab-deuda` (KPIs `deuda-kpis`, gráfico `chart-ratio-deuda`, secciones Préstamos y
  Tarjetas de crédito). CSS: `.kpis.kpis-5` y `.deuda-seccion`.
- `js/app.js`: nueva `renderDeuda()` con 5 KPIs unificados. `renderPrestamos()` y
  `renderTarjetasCredito()` ya no pintan KPIs propios (salvo la card de intereses
  históricos de tarjetas) y devuelven sus totales. `switchTab()` llama a `renderDeuda()`.
- `js/charts.js`: nueva `renderDebtRatioChart()` y constantes `OBJETIVO_RATIO_DEUDA` (30) e
  `INICIO_CURVA_RATIO_DEUDA` ('2026-01').
- `docs/PROJECT_MEMORY.md`, `docs/ROADMAP.md`: actualizados.
- Ver `DECISIONS.md` 2026-10-21 (solapa Deuda).

## 2026-10-21 — Proyección de fin de mes corregida

- `js/insights.js` (`detectRecurring()`): agrupación por concepto con tolerancia de importe
  del 6% (`RECURRING_AMT_TOLERANCE`); devuelve `diaHabitual` e `items`. Nueva constante
  `RECURRING_DUE_MARGIN_DAYS` (3).
- `js/charts.js` (`renderMonthly()`): proyección = gasto real del mes + recurrentes
  pendientes cuyo día habitual + 3 no pasó + variable medio de los días restantes en los
  3 meses anteriores. Octubre 2026 al 20/10: 5.881,88 € → 4.558,56 €.
- `docs/PROJECT_MEMORY.md`: descripción de `detectRecurring()` y de la proyección.
- Ver `DECISIONS.md` 2026-10-21.

## 2026-10-21 — Ratio de endeudamiento y alerta de Organizar movimientos en el Resumen

- `js/charts.js`: eliminada la card "Sin analizar por Claude". La card "Última
  transacción" muestra borde rojo y "Pendiente ejecutar Organizar movimientos en Claude
  (N movimientos)" cuando hay pendientes.
- `js/charts.js`: nueva card "Ratio de endeudamiento" (mes en curso + 3 meses anteriores)
  y funciones `computeDebtRatio()` y `nominaHabitual()`.
- `docs/PROJECT_MEMORY.md`: actualizada la descripción de `renderKPIs()` y del KPI de
  pendientes.
- Ver `DECISIONS.md` 2026-10-21.

## 2026-10-21 — Eliminada la solapa Talho Argentino

- `index.html`: quitados el botón y el panel `tab-talho`.
- `js/app.js`: quitados `renderTalho()`, `fetchSociedadData()`, `renderSociedad()` y la
  llamada en `switchTab()`.
- `.github/workflows/sync-sociedad-data.yml`: solo corre `process_gastos_talho.py`; ya
  no genera `sociedad_data.json` ni dispara `deploy-pages`.
- `.github/workflows/deploy-pages.yml`: ya no copia `sociedad_data.json`.
- Eliminados `scripts/sync_sociedad_data.py` y `sociedad_data.json`.
- Notion, "Gastos del local": fechas corregidas de 2025 a 2026 en "Amazon - taquilla,
  tacho de basura..." (25/08) y "Diego Rotulos - montaje" (30/05).
- Ver `DECISIONS.md` 2026-10-21.

## 2026-10-21 — Skill organizar-movimientos alineado con decisiones vigentes

- `docs/skills/organizar-movimientos/SKILL.md`: token de GitHub desde la página de Notion;
  dispatch de `sync-finance-data` y espera antes de `find_pending.py`; fase Viajes con
  cruce de Google Calendar, verificación geográfica del comercio y criterio comida-en-viajes
  (SERVIMATIC siempre en Comer afuera).
- `docs/PROJECT_MEMORY.md`: formato real de `reviewed_movements.json` (lista plana).
- `docs/skills/organizar-movimientos/scripts/find_pending.py`: lee `GITHUB_TOKEN` del
  entorno si no se pasa `--github-token`.
- Ver `DECISIONS.md` 2026-10-21.

## 2026-10-21 — Organizar movimientos

- Organizar movimientos (4 movimientos): notas en UBR* PENDING.UBER -20,95
  (UberX 13/10 al taller a buscar la moto, sigue en Gastos moto) y AMAZON.ES
  -9,49 (libro Kindle "Inside Mercedes F1", sigue en Compras); Telpark -0,40 y
  -0,01 sin cambios.

## 2026-10-12 — Viaje a Málaga (octubre) en TRIP_WINDOWS

- `js/app.js`: nueva ventana `Viaje a Málaga (octubre)`, 09/10 a 12/10/2026.
- Organizar movimientos (7 movimientos): REPSOL WAYLET -37,27 y E.S. GARCERAN
  1 S -3,10 del 11/10 de Combustible a Viajes; notas en PAYPAL *PAGO 3 PL
  (cuota 2/3 Motocard), PAYPAL *PLACASDEH (pedido 5752, pendiente reintegro de
  tesorería) y UBR* PENDING.UBER (taller moto); VIENA CORNERS REN y Cuota club
  sin cambios. Ver `DECISIONS.md` 2026-10-12.

## 2026-10-07 — Ebooks Kindle fuera de detectRecurring() y prompt Amazon actualizado

- `js/insights.js`: nueva constante `RECURRING_EXCLUDED_NOTE_PREFIXES =
  ['Libro Kindle']` y filtro en `detectRecurring()`. Kindle Unlimited vuelve a
  "Inactivas" (último cargo real 22/06/2026); antes figuraba activa por el libro
  del 07/10.
- Notion, prompt "Pasar extracto bancario a Notion": AMAZON a 9,99 € pasa de
  Suscripciones (Kindle Unlimited) a Compras.
- Ver `DECISIONS.md` 2026-10-07.

## 2026-10-07 — Regla AMAZON -9,99€ = Kindle Unlimited retirada

- `docs/skills/organizar-movimientos/SKILL.md`: la regla automática de Kindle
  Unlimited por importe pasa a "verificar siempre en Gmail".
- `docs/PROJECT_MEMORY.md`: nota en el paso 8a del flujo Organizar Movimientos.
- Organizar movimientos (7 movimientos, viaje a Lloret de Mar): AMAZON.ES -9,99
  del 07/10 recategorizado de Suscripciones a Compras (libro Kindle "No Hero");
  MOEVE PINA I, MOEVE ARIZA II y REPSOL WAYLET del 06/10 de Combustible a Viajes
  (vuelta del viaje, verificado con Waylet y calendario); SEITT R2 en Viajes;
  CAIXABANK PAYMENT -104,68 en Tarjeta (recibo IKEA septiembre); SANITAS -12,00
  con nota "Seguro dental Sanitas". Ver `DECISIONS.md`.

## 2026-10-05 — Categoría "Amortización deuda" excluida de ingresos y gastos

- `js/state.js`: `Amortización deuda` añadida a `excludedCategories`.
- `js/insights.js`: añadida a `RECURRING_EXCLUDED_CATS` (`detectRecurring()` y
  proyección de fin de mes). Comentario actualizado en `js/charts.js`.
- Notion: nueva opción en el select Categoria de Movimientos y regla nueva en
  el prompt "Pasar extracto bancario a Notion".
- Alcance: solo pagos extraordinarios de deuda y el ingreso por la venta del
  Golf. Ver `DECISIONS.md`.

## 2026-09-30 — Nóminas: paso de Actions desactivado, carga por Claude

- `.github/workflows/sync-finance-data.yml`: desactivado el paso "Process new
  nominas (Drive -> Notion)" (reemplazado por un comentario). `scripts/process_nominas.py`
  y `processed_nominas.json` quedan en el repo sin uso.
- Diagnóstico: el script listaba 0 archivos nuevos en cada corrida desde al menos
  el 26/09 y no había cargado agosto ni septiembre. Causa sin confirmar (hipótesis:
  la cuenta de servicio no ve los PDFs nuevos de la carpeta "Nominas").
- DB Nominas: cargadas a mano las nóminas de agosto (31/08/2026, 2.648,99 EUR) y
  septiembre (30/09/2026, 2.648,99 EUR), empresa "LUZUTANIA GROUP".
- Pendiente: crear la tarea programada de Claude en Cowork. Control de duplicados
  manual por ahora. Ver `DECISIONS.md`.

## 2026-09-07 — Rombo de proyección de fin de mes en gráfico Ingresos vs Gastos

- `js/charts.js` (`renderMonthly`): nuevo rombo azul "Proyección fin de mes",
  junto al rombo rojo "Ritmo promedio" ya existente. Fórmula: fijos conocidos
  (recurrentes activos vía `detectRecurring()` de `js/insights.js`, ya cobrados
  este mes no se tocan, pendientes se suman completos) + run-rate del gasto
  variable restante hasta fin de mes. Ver `DECISIONS.md` para el detalle.

## 2026-09-07 — Carpeta "Procesados" en Drive para extractos de tarjetas ya cargados

- Nueva subcarpeta "Procesados" dentro de "Tarjetas de crédito" en Drive
  (`16-QivysQ_0iFdclW7D5Tv2WL_IyG6RLO`). Los 11 extractos ya cargados
  (verificados contra Notion en vivo, no había backlog real) se movieron
  ahí; la carpeta raíz queda solo con extractos pendientes.
- `docs/skills/organizar-tarjetas-credito/SKILL.md`: nuevo, fuente de
  verdad del skill (antes solo existía como plugin instalado). Agrega paso
  8 (archivar a "Procesados" tras sync/deploy) y paso 0 (verificar que la
  copia activa del plugin coincide con la del repo antes de correr el
  flujo).

## 2026-09-03 — Recordatorio de extracto pendiente por tarjeta

- Nuevo cartel en la solapa Tarjeta de Crédito, arriba de los KPIs:
  ámbar "⚠ Cargar extracto de {tarjeta} y correr el flujo..." si el
  extracto más reciente esperado (según la cadencia mensual observada de
  cada tarjeta + 5 días de gracia) no está cargado; verde
  "✓ Información de tarjetas al día" si todo está al día.
- `js/app.js`: nueva `tarjetaExtractoStatus()`.

## 2026-09-03 — Desplegable "Ver operaciones" por tarjeta de crédito

- Nueva DB Notion "Operaciones Tarjetas de Crédito", relacionada con
  "Tarjetas de Crédito Revolving": una fila por operación individual
  (compra, fraccionada, disposición revolving), no por cuota mensual.
- Carga retroactiva de 7 operaciones detectadas en los 11 extractos ya
  cargados (IKEA y Visa Classic).
- `scripts/sync_finance_data.py`: nueva clave `tarjetas_credito_operaciones`
  en `finance_data.json`.
- `js/app.js` (`renderTarjetasCredito`): nuevo botón "Ver operaciones (n)"
  por tarjeta, junto al de "Ver histórico" existente, con tabla de fecha,
  concepto, importe y tipo.
- Skill `organizar-tarjetas-credito` ampliado para cargar operaciones
  individuales también en extractos futuros.

## 2026-09-02 — KPIs de Guille aclaran desde qué fecha cuentan

- `js/app.js` (`renderGuille`): "Total depositado" y "Total gastado" ahora
  muestran debajo "desde el {fecha}", tomando la fecha del primer
  movimiento de categoría "Guille" — mismo criterio de transparencia que
  el KPI de intereses pagados de la solapa Tarjeta de Crédito.

## 2026-09-02 — KPI "Intereses pagados" aclara desde qué periodo cuenta

- `js/app.js` (`renderTarjetasCredito`): el KPI "Intereses pagados (histórico)"
  ahora muestra debajo una aclaración "desde el periodo iniciado el
  {fecha}", tomando el `periodo_inicio` más antiguo entre todas las
  tarjetas cargadas — evita que se lea como "interés pagado en la vida del
  contrato" cuando en realidad solo cuenta lo cargado en Notion hasta ahora.

## 2026-09-02 — Curva de fraccionado 0% independiente + limpieza del header

- Nueva columna "Fraccionado pendiente" en la DB Notion "Tarjetas de
  Crédito Revolving", poblada para IKEA (4 periodos).
- `scripts/sync_finance_data.py`: agrega `fraccionado_pendiente` al output
  de `build_tarjetas_credito()`.
- `js/charts.js` (`renderTarjetasChart`): curva punteada extra por tarjeta
  con compras fraccionadas a 0% TIN, separada de la curva de saldo
  revolving (mismo color, distinto trazo).
- `index.html`: eliminado el link "↗ Sheets" del header (sin uso desde la
  migración completa a Notion).

## 2026-09-02 — Nueva solapa "Tarjeta de Crédito" (revolving)

- Nueva DB Notion "Tarjetas de Crédito Revolving" (data source
  `7ca19b93-347f-4cbf-8dde-753d16babf77`), una fila por tarjeta por periodo
  de liquidación. Cargadas IKEA (4 periodos, may–ago 2026) y Visa Classic
  (3 periodos, jun–ago 2026), con saldos encadenados sin huecos.
- `scripts/sync_finance_data.py`: `fetch_tarjetas_credito_notion()` +
  `build_tarjetas_credito()` leen la DB y agregan la clave
  `tarjetas_credito` a `finance_data.json`.
- `index.html`: nueva solapa "Tarjeta de Crédito" con KPIs, gráfico de
  evolución (`chart-tarjetas`) y lista de tarjetas.
- `js/app.js` (`renderTarjetasCredito`): agrupa por tarjeta, tarjeta
  individual con saldo actual, barra límite disponible/dispuesto, TAE,
  cierre proyectado, e histórico desplegable por periodo. KPIs: saldo
  aplazado total, intereses pagados histórico, TAE promedio ponderado.
- `js/charts.js` (`renderTarjetasChart`): línea de evolución del saldo
  aplazado por tarjeta, mes a mes.
- A diferencia de Préstamos (sistema francés calculado en cliente vía
  `computeAmortizacion()`), el saldo de estas tarjetas se toma tal cual del
  extracto del banco — no se recalcula. Ver `docs/DECISIONS.md`
  (2026-09-02).

## 2026-09-01 — Gráfico "Gastos de Matias" (Talho Argentino) neto de reembolsos de socios

- `js/app.js` (`renderTalho`): el gasto semanal ahora resta los ingresos de
  categoría "Talho Argentino" (reembolsos/aportes de Willy o Miguel) dentro
  de la misma semana calendario, en vez de contarlos como cero. Caso que lo
  motivó: toldo del local (-2.020,85€, 20/08/2026) reembolsado íntegramente
  por Willy vía 3 movimientos (950€ + 1.000€ + 70,85€ Bizum) — antes se
  contaba como gasto propio de Matias.
- Ver `docs/DECISIONS.md` (2026-09-01) para el criterio completo. Sin floor
  en 0: una semana puede netear en cero o negativo si el reembolso supera el
  gasto de esa semana.

## 2026-09-01 — Selector de rango también en gráfico semanal de la sociedad

- `index.html`: agregado selector `sociedad-week-range` (6 / 12 / Todas
  semanas) junto al título "Gastos de la sociedad por semana", mismo patrón
  que el selector de Talho Argentino.
- `js/app.js` (`renderSociedad`): gráfico usa arrays recortados
  (`labelsDisplay`, `totalsBySocioDisplay`, `cumulativeDisplay`); la línea
  de presupuesto se regenera con el largo visible. Acumulado sigue
  calculado sobre el historial completo. Pie chart de % por socio no
  afectado (usa `allRows` sin filtrar).

## 2026-09-01 — Selector de rango en gráfico semanal de Talho Argentino

- `index.html`: agregado selector `talho-week-range` (6 / 12 / Todas
  semanas) junto al título del gráfico "Gastos Talho Argentino por semana".
- `js/app.js` (`renderTalho`): el gráfico usa arrays recortados
  (`labelsDisplay`, `weekTotalsDisplay`, `cumulativeDisplay`) según el rango
  elegido; el acumulado sigue calculado sobre el historial completo, no se
  reinicia al filtrar.
- Default: últimas 6 semanas (motivo original: el gráfico se había vuelto
  difícil de leer con todo el historial).

## 2026-08-31 — Organizar Movimientos: 25 pendientes revisados, 3 recategorizados, nueva ventana de viaje

- Notion (Movimientos): 2 movimientos recategorizados de "A revisar"/"Comer
  afuera" a "Viajes" (SARRAC N - DIR.MA -24.18€, ADENOR ITZIAR 2 -28.24€),
  verificados geográficamente como parada y gasolinera de la vuelta de
  "Hells Week 2026". 1 movimiento recategorizado de "Compras" a "Gastos en
  conjunto" (WWW.AMAZON -16.72€, gorra Levi'S pagada por la pareja vía Bizum).
- `js/app.js`: nueva entrada en TRIP_WINDOWS — "Viaje a Lloret de Mar"
  (2026-09-29 a 2026-10-04).
- `reviewed_movements.json`: 25 claves nuevas agregadas (total 2457).
- `docs/DECISIONS.md`: registrado el criterio de verificación geográfica
  para movimientos dentro de TRIP_WINDOWS que caen ahí solo por coincidencia
  de fecha (Farmacia Trébol, Ayto Madrid Pago quedaron sin cambios tras
  verificar que no son del viaje).

## 2026-08-25 — Criterio unificado comida-en-viajes + recategorización retroactiva de 12 movimientos

- Notion (Movimientos): 12 movimientos recategorizados de "Comer afuera" a
  "Viajes" (Gijón x2, Hotel Natursun x1, Bagger Racing x2, Alojamiento en
  Francia x1, Portugal x1, Hells Week 2026 x5), cada uno con nota indicando
  el motivo y la verificación aplicada. Total recategorizado: 429,04€.
- Nuevo criterio (ver DECISIONS.md 2026-08-25): comida dentro de ventana de
  `TRIP_WINDOWS` (con buffer de 3 días) va a "Viajes"; excepción SERVIMATIC
  (máquina expendedora trabajo anterior) permanece en "Comer afuera".
- 5 movimientos evaluados y descartados explícitamente por no ser del viaje
  pese a caer en la ventana con buffer (McDonald's Leganés, Café&Té Plaza
  Norte 2, Bodega de los Secretos, New York Burger, Uber Eats límite de
  buffer en Hotel Natursun) — quedan en "Comer afuera".

## 2026-08-24 — Cierre formal del plan de migración Relay → GitHub Actions

- Confirmado por el usuario que Relay.app dejó de funcionar definitivamente
  (venció el plan gratuito, fecha límite 15/08/2026). La migración técnica ya
  estaba documentada como completa desde el 22/08 (ver entrada de esa fecha).
- DB Notion "Plan de migración Relay → nueva plataforma": filas 5 (Validación
  en paralelo) y 6 (Apagado de Relay) pasadas a "Completado" — quedaban
  abiertas pese a que MyInvestor y Nóminas ya estaban validados.
- `docs/ROADMAP.md`: cerrado el checklist de migración Relay → GitHub Actions
  (ítem principal y el paso 5 de validación).
- Confirmado por el usuario: la cuenta de Relay (run.relay.app) está borrada.
  Plan de migración cerrado en su totalidad, sin pasos pendientes.

## 2026-08-24 — Fix desglose de viajes: regex tripSubcategory() y recategorización BEMTOURS

- `js/app.js`: ampliadas las regex de `tripSubcategory()` — Combustible
  ahora reconoce Total/Station Avia; Peajes reconoce Escota Vinci;
  Transporte reconoce Yego. Antes caían en el cajón "Comida y otros".
- Movimiento BEMTOURS (-300€, 10/08/2026) recategorizado de "Viajes" a
  "Guille" en Notion (no relacionado con Hells Week 2026).
- Efecto en el desglose de "Hells Week 2026": total baja de 875,51€ a
  575,51€; "Comida y otros" baja de 624,54€ a ~203€ (tras mover 121,56€
  a Combustible/Peajes/Transporte y 300€ a Guille).

## 2026-08-24 — Organizar Movimientos: 12 movimientos revisados, viaje Hells Week 2026 agregado

- 12 movimientos pendientes (20/08–23/08 y 11/08) recategorizados en Notion:
  AliExpress → Guille (con nota), 4 movimientos "A revisar" + 2 "Comer
  afuera" del viaje a Francia → Viajes, factura del toldo (-2.020,85€) →
  Talho Argentino, y los 3 ingresos que la financiaron (cajero+bizum+transf)
  también recategorizados a Talho Argentino. TRANSF. A SU FAVOR de 0,01€ →
  Inversion (corrección de error de categorización).
- Nuevo gasto en DB "Talho Argentino gastos": Toldo del local, 2.020,85€,
  pagado por Willy.
- `TRIP_WINDOWS` en `js/app.js`: agregado "Hells Week 2026" (10-23/08/2026).
- `reviewed_movements.json` actualizado con los 14 movimientos presentados.
- Detalle completo del criterio de financiación cruzada en `docs/DECISIONS.md`.

---

## 2026-08-22 — Relay retirado por completo, Guard G eliminado, fix reintentos en categorizar_movimientos

- Confirmado por el usuario: Relay.app ya no está en uso (no solo el flujo de
  Movimientos, dado de baja el 23/07 — el cierre completo del servicio ya se
  dio). Ingesta de Movimientos: CSV exportado del banco, subido a mano a
  Drive, procesado por `process_bank_statements.py` sin cadencia fija.
- **Bug encontrado (runs del 21 y 22/08 fallidos):** `categorizar_movimientos()`
  recibía respuesta vacía/no-JSON de la API de Anthropic al categorizar un
  CSV real, crasheando todo el script y salteando Peerberry, MyInvestor,
  nóminas y el deploy.
- `scripts/sync_finance_data.py`: eliminado el Guard G de `check_relay_gaps()`
  (avisaba si Movimientos no tenía carga nueva hace >5 días — ya no aplica
  sin cadencia fija de subida). Guards E (Peerberry) y F (MyInvestor) sin
  cambios.
- `scripts/process_bank_statements.py`: `categorizar_movimientos()` reintenta
  hasta 3 veces ante JSON inválido; el loop principal salta el archivo (sin
  marcarlo procesado) si sigue fallando, en vez de frenar todo el workflow.
- Pendiente del usuario: 4 fotos de extractos acumuladas en Drive desde
  julio/agosto siguen sin procesar (formato no soportado desde el 23/07) —
  reexportar como CSV si se quieren cargar esos movimientos.

## 2026-08-15 — Fix: promedio por categoría (Resumen) calculado sobre meses transcurridos reales

- `js/charts.js`, `renderCategoryAvgTable()`: el promedio Ø año anterior / Ø
  año actual ahora divide la suma entre los meses TRANSCURRIDOS del periodo
  (12 fijos para año anterior completo; enero..mes anterior para año actual),
  en vez de dividir solo entre los meses que tuvieron movimientos en esa
  categoria. Corrige el sesgo al alza en categorias esporadicas (detectado
  con "Donativos": Ø2026 coincidia exactamente con el gasto de julio por
  tener un solo mes con datos).
- Ver `docs/DECISIONS.md` [2026-08-15] para el detalle completo.

## 2026-08-07 — Nueva categoria "Donativos" en Movimientos, separada de "Inversion"

- Notion "Movimientos": agregada opcion "Donativos" al select "Categoria".
- Notion "Movimientos": recategorizados los 2 movimientos historicos de
  "TRASPASO DONATIVO" (-2.300 EUR 27/10/2025, -350 EUR 08/07/2026), de
  "Inversion" a "Donativos".
- Notion "Prompts para Relay": prompt de categorizacion actualizado —
  "Donativos" agregada a categorias validas y regla dura para
  "TRASPASO DONATIVO"; removida de la lista de keywords de "Inversion".
- Sin cambios de codigo: "Donativos" cae dentro del calculo estandar de
  gastos del dashboard (excluye solo "Guille" e "Inversion").
- Ver docs/DECISIONS.md [2026-08-07].

## 2026-08-05 (4) — Ajuste sync_finance_data.py: Ganancia semanal Peerberry ya no se resta contra la fila anterior

- scripts/sync_finance_data.py: `_peerberry_semanal_con_retorno()` ya no
  calcula delta (ganancia_real = r["ganancia"] directo). Necesario porque
  el fix (2) de hoy ya corrigio el dato en origen (Notion) y la resta
  duplicaba la correccion.
- Ver docs/DECISIONS.md [2026-08-05] (4).

## 2026-08-05 (3) — Correccion retroactiva completa y archivado de duplicados Peerberry

- DB Notion Rendimiento Inversiones: las 23 filas semanales de Peerberry
  (2026-03-02 a 2026-08-03) recalculadas con el Interest income real de
  cada email (antes tenian el Profit acumulado de Portfolio, ver (2)).
- Nueva DB Notion "Staging - Filas archivadas" (bajo Finance Tracker) para
  paginas removidas de otras DBs sin poder borrarlas via API.
- Movidas ahi 2 filas Mensuales de Peerberry (marzo y abril 2026) que
  duplicaban informacion ya cubierta por las filas semanales de esos
  meses. Pendiente: Matias borra la DB de staging manualmente cuando
  quiera.
- Ver docs/DECISIONS.md [2026-08-05] (2).

## 2026-08-05 (2) — Fix Ganancia semanal Peerberry (Profit acumulado -> Interest income)

- scripts/process_peerberry_emails.py: EXTRACTION_PROMPT corregido. Ganancia
  ahora extrae "Interest income" de la seccion Account summary del email, no
  "Profit" de la seccion Portfolio (que es un acumulado historico desde el
  inicio de la cuenta, no la ganancia del periodo).
- DB Notion Rendimiento Inversiones: recalculadas las filas semanales
  (Periodo=Semanal, Plataforma=Peerberry) desde 2026-03-02 hasta 2026-08-03
  con el Interest income real de cada email original.
- Ver docs/DECISIONS.md [2026-08-05] (2).

## 2026-08-05 — Categorización de cuotas IKEA (financiación fija + tarjeta revolving)

- DB Notion Movimientos: corregidos 7 movimientos de la financiación fija
  IKEA (-12,90 €, día 30, ene-jul 2026) → Categoria=Departamento,
  Nota="Compra IKEA".
- DB Notion Movimientos: corregidos 17 movimientos de la tarjeta revolving
  IKEA (importe variable, día 5-9, mar 2025-jul 2026) → Categoria=
  Departamento, Nota="Tarjeta IKEA". Verificado contra capturas del
  calendario de cuotas de la app de la entidad.
- DB Notion Prompts ("Pasar extracto bancario a Notion"): agregadas dos
  reglas duras para CAIXABANK PAYMENT distinguidas por día de cargo (día
  30 = financiación fija; días 5-9 = revolving), para categorizar
  automáticamente las próximas cuotas.
- Ver docs/DECISIONS.md [2026-08-05].

## 2026-08-04 (3) — Rediseño de datalabels del pie de Sociedad (etiquetas internas)

- js/app.js: el fix (2) (clamp + padding) no alcanzo — Willy (71.3%) sigue
  cayendo sobre la leyenda y Miguel se cortaba arriba. Se reemplazan las
  etiquetas externas por etiquetas dentro del anillo (solo %, blanco con
  stroke oscuro). Nombre completo → leyenda; monto exacto → tooltip.
  Slices <6% no muestran etiqueta interna. Layout padding vuelto a 10px.
- Ver docs/DECISIONS.md [2026-08-04] (3).

## 2026-08-04 (2) — Fix superposicion de etiquetas en pie chart de Sociedad

- js/app.js: pie chart "porcentaje por socio" (tab Sociedad) — agregado
  `clamp: true` a datalabels para que las etiquetas no se salgan del area
  del canvas y pisen la leyenda. Padding inferior del layout: 10px → 40px.
  Offset de datalabels: 10 → 8.
- Ver docs/DECISIONS.md [2026-08-04] (2).

## 2026-08-04 (1) — Soporte de tercer socio (Miguel) en tab Sociedad

- js/app.js (renderSociedad()): reemplazados los 4 bloques hardcodeados a
  "Mati"/"Willy" (rango de fechas, grafico de barras semanal, alerta de
  sin-responsable + pie chart, tabla de transacciones) por un array
  `SOCIOS` generico. Agrega a Miguel (color rosa) sin duplicar codigo.
- Verificado contra el schema de Notion (DB "Gastos del local") que el
  valor exacto del select es "Miguel".
- Sin cambios en sync_finance_data.py ni en sociedad_data.json.
- Ver docs/DECISIONS.md [2026-08-04] (1).

## 2026-08-03 (5) — Nuevo tab "Prestamos"

- Nueva DB Notion "Prestamos" (bajo Finance Tracker) con los 4 prestamos
  personales activos encontrados en Drive (MicroBank, CaixaBank x2, Sabadell
  Consumer Finance). Ver docs/DECISIONS.md [2026-08-03] (5) para el detalle.
- scripts/sync_finance_data.py: fetch_prestamos_notion() + build_prestamos(),
  nueva clave "prestamos" en finance_data.json.
- .github/workflows/sync-finance-data.yml: nueva env var
  NOTION_PRESTAMOS_DATA_SOURCE_ID.
- index.html: nuevo tab "Prestamos" (#tab-prestamos, #prestamos-kpis,
  #prestamos-list).
- js/app.js: computeAmortizacion(), capitalPendienteHoy(), renderPrestamos(),
  togglePrestamoTabla(). Cuadro de amortizacion y capital pendiente
  calculados en el cliente (sistema frances), no sincronizados desde Notion.

## 2026-08-03 (4) — Recategorizacion: aporte pareja alquiler y devolucion fianza

- Movimiento BIZUM RECIBIDO 500e (2025-12-01): recategorizado de Departamento
  a Gastos en conjunto (aporte de la pareja al alquiler). Nota agregada en
  Notion.
- Movimiento ANUL.DEVOL.BE CAS 1000e (2026-02-10): categoria sin cambios,
  nota agregada en Notion aclarando que es devolucion de fianza (no ingreso
  recurrente).
- Ver docs/DECISIONS.md [2026-08-03] (4).

## 2026-08-03 (3) — Linea de promedio de gastos (12 meses completos)

- js/charts.js, renderMonthly(): agregado dataset Promedio gastos (12m),
  linea horizontal punteada gris, calculada excluyendo el mes actual
  (currentMonthIdx) del array expense.
- Deploy-pages disparado para publicar.

## 2026-08-03 (2) — Grafico mensual Ingresos vs Gastos: barras -> lineas

- Cambio pedido por el usuario tras ver una preview en el chat con lineas
  en vez de barras.
- js/charts.js, renderMonthly(): datasets Ingresos y Gastos netos pasan de
  type bar a type line (linea solida, relleno transparente, tension 0.25,
  puntos radio 3). El rombo de Ritmo promedio (scatter) no se modifico.
- Pendiente: confirmar visualmente en GitHub Pages tras el proximo deploy.

## 2026-08-03 — Organizar Movimientos: 15 movimientos revisados

- Sync-finance-data disparado y validado (success) antes de correr find_pending.py.
- 15 movimientos pendientes cruzados: sin coincidencias PayPal/Uber, sin ventanas
  de viaje activas.
- Amazon (WWW.AMAZON -14.99, AMAZON.ES -16.56) verificados por Gmail: no son la
  suscripcion Kindle Unlimited (-9.99), sino un pedido fisico (ROXUN Mangas de
  Brazo) y una compra puntual de ebook Kindle. Notas agregadas en Notion.
- Aclarado con el usuario: "Gastos conjuntos" es cuenta compartida con pareja,
  no Talho/sociedad (ver DECISIONS.md). Nota agregada en Notion.
- reviewed_movements.json actualizado: 2335 -> 2350 claves.

## 2026-07-31 (3) — Reforzado prompt "Extraer datos de nomina" (normalizacion Empresa)

- Prompt en DB Notion "Prompts" ya tenia la regla de normalizar variantes de
  "LUZUTANIA GROUP", pero la corrida del 31/07 la ignoro y devolvio
  "LUZUTANIAES GROUP SLU" tal cual. Se reescribio la regla con enfasis
  explicito ("OBLIGATORIA", "SIEMPRE", sin excepcion) y un paso de
  autoverificacion antes de generar el JSON final.
- No se corrigio retroactivamente el valor "LUZUTANIAES GROUP SLU" ya
  guardado en la pagina de Nominas de julio 2026 (pendiente si se quiere
  consistencia con meses anteriores).

## 2026-07-31 (2) — Fila 4 (Nominas) del plan de migracion Relay: Completado

- Usuario borro la pagina duplicada en Notion y desactivo en Relay.app los
  dos flujos de Nominas (email de Beatriz -> Drive, Drive -> Notion).
- Se disparo manualmente `sync-finance-data` (run #413) para validar:
  todos los pasos en success, sin duplicados nuevos.
- Fila 4 (Nominas) del plan de migracion Relay -> GitHub Actions: Completado.
- Pendiente menor: revisar normalizacion de "Empresa" en el prompt de
  extraccion (salio "LUZUTANIAES GROUP SLU" en vez de "LUZUTANIA GROUP").
- Ver docs/DECISIONS.md 2026-07-31 (2).

## 2026-07-31 — Hallazgo: duplicado en Nominas por Relay no desactivado

- Al validar el flujo de Nominas con la nomina real de julio 2026, aparecieron
  dos paginas en la DB Notion "Nominas" (mismo mes, mismo total). Diagnostico
  del usuario: los flujos de Relay para Nominas (email de Beatriz -> Drive,
  y Drive -> Notion) nunca fueron desactivados en Relay.app; Relay proceso el
  PDF automaticamente y luego el usuario lo subio de nuevo a mano, disparando
  tambien `process_nominas.py` via GitHub Actions.
- `scripts/process_nominas.py` no tiene bug confirmado — no se pudo validar
  de forma aislada porque Relay siguio escribiendo en paralelo.
- Fila 4 (Nominas) del plan de migracion de Relay sigue sin marcarse
  Completado. Pendiente: usuario desactiva ambos flujos de Nominas en
  Relay.app, luego se repite la validacion solo con GitHub Actions.
- Ver docs/DECISIONS.md 2026-07-31.

## 2026-07-27 (2) — Fix grafico Evolucion por categoria no restaba reembolsos

- `js/charts.js` (`renderCategoryTrend()`): `monthTotals` ahora se calcula
  con `netExpenseByCategory()` por mes en vez de sumar solo montos negativos.
- Afecta la linea principal del grafico y "Promedio anual"; el rombo "Ritmo
  promedio" ya restaba reembolsos y no cambio.
- Ver docs/DECISIONS.md 2026-07-27 (2).

## 2026-07-27 — Fix reintegro no visible en Gastos moto

- `js/state.js`: `reimbursableCategories` ahora incluye "Gastos moto"
  (antes: Viajes, Club, Combustible, Comer afuera, Salidas, Gastos en
  conjunto).
- Causa: `renderCatTxTable()` en js/app.js solo muestra montos positivos de
  una categoria si esta en `reimbursableCategories`; el reintegro de
  Klarna*Motea (+117.66e, 25/07/2026) no aparecia en la lista ni restaba del
  total de la categoria en el tab Categorias.
- Ver docs/DECISIONS.md 2026-07-27.


## 2026-07-23 (4) — Fix rango de semanas en grafico Talho Argentino (Sociedad)

- `js/app.js` (`renderSociedad()`): `firstDate` ahora se calcula solo sobre
  filas con `pagado` en (Mati, Willy), no sobre todo `sociedad_data.json`.
- Causa: un registro con fecha `2024-01-01` y `pagado: null` arrastraba el
  inicio del grafico casi año y medio antes del primer gasto real. Ese
  registro sigue apareciendo en la alerta de "sin responsable asignado".
- Ver docs/DECISIONS.md 2026-07-23 (4).


## 2026-07-23 (3) — CSV unico formato en Movimientos, se elimina rama PDF

- `scripts/process_bank_statements.py`: eliminada `extraer_movimientos()`
  (extraccion via Claude leyendo el PDF) e import de `base64` sin uso.
- El loop principal ya no rama por extension: archivos que no sean `.csv`
  se omiten con un aviso en el log, sin marcarse como procesados.
- Docstrings actualizados (modulo, `parse_csv_extracto`,
  `categorizar_movimientos`) para reflejar que CSV es el unico camino.
- Corregida la tabla de estado de la migracion Relay en `PROJECT_MEMORY.md`:
  Movimientos ya tenia su flujo de Relay dado de baja desde el mismo 23/07,
  la tabla no lo reflejaba. Ver docs/DECISIONS.md 2026-07-23 (3).


## 2026-07-23 (2) — Alerta de nomina faltante en Insights

- Nueva funcion `checkNominaFaltante()` en `js/insights.js`: compara el mes
  calendario anterior con `window.FINANCE_STATE.nominas`; si falta, devuelve
  el mes sin cubrir (margen de gracia de 5 dias desde el inicio del mes en
  curso).
- `renderInsights()` integra el aviso dentro de `#insights-card` (no una
  tarjeta nueva); ahora se muestra tambien cuando solo hay alerta de nomina
  aunque `computeInsights()` devuelva null.
- Sin cambios en el backend: reutiliza el campo `nominas` que ya genera
  `sync_finance_data.py`. Ver docs/DECISIONS.md 2026-07-23 (2).


## 2026-07-23 — Soporte CSV en process_bank_statements.py (en paralelo con PDF)

- Nuevas funciones `parse_csv_extracto()` (parseo deterministico local, sin Claude,
  con chequeo de continuidad de Saldo) y `categorizar_movimientos()` (categorizacion
  via Claude sobre datos ya parseados, no sobre el PDF crudo).
- El loop principal ahora rama por extension de archivo (`.csv` vs `.pdf`); la rama
  PDF sigue exactamente igual.
- Probado con extracto real de CaixaBank (27 movimientos, 0 discontinuidades de Saldo).
- Pendiente: validacion en paralelo unos dias antes de dar de baja la rama PDF. Ver
  docs/DECISIONS.md 2026-07-23 y docs/ROADMAP.md.


## 2026-07-22 — Validacion real Talho Argentino + fix + carga manual

- Validado `process_gastos_talho.py` con los 33 comprobantes reales de la carpeta Drive:
  29 duplicados detectados correctamente, 1 creado bien, 3 marcados para revision manual.
- Fix: un comprobante sin fecha extraible frenaba todo el script (crash en consulta a
  Notion con fecha null) y salteaba el resto del workflow. Ahora se maneja por archivo,
  sin frenar el batch, y avisa con `::warning::` en el log.
- Cargados a mano en Notion los 3 comprobantes que necesitaban revision (fecha 27/06/2026,
  confirmada por el usuario) y actualizado `processed_gastos_talho.json`.
- Usuario corrigio a mano la fecha de "Pinturas Muller" (habia quedado en 2026-01-01).


## 2026-07-22 — Flujo Gastos Talho Argentino (paso 4.5 migracion Relay)

- Nuevo `scripts/process_gastos_talho.py`: reemplaza el flujo de Relay que crea gastos en
  la DB "Gastos del local" a partir de un comprobante subido a Drive (imagen o PDF).
  Extraccion via Claude con prompt nuevo en Notion "Prompts" ("Extraer gastos Talho
  Argentino"). Deja "Pagado por" sin completar, igual que Relay. Registro de duplicados
  por Drive file ID (`processed_gastos_talho.json`) + chequeo por Fecha+Costo en Notion.
- `sync-sociedad-data.yml`: agregado el paso nuevo antes de generar `sociedad_data.json`,
  mas instalacion de `requests`/`google-auth`.
- Hallazgo: el otro sub-flujo de Relay para este paso (edicion manual en Notion con
  "Pagado por") no necesita reemplazo -- ya lo cubre el cron diario existente de
  `sync_sociedad_data.py`.
- Pendiente accion manual: compartir la carpeta Drive "Gastos Talho Argentino" con la
  cuenta de servicio de `GOOGLE_SERVICE_ACCOUNT`. Ver `DECISIONS.md`.

## 2026-07-22 (2)

- Implementado el flujo Nominas (paso 4 del plan de migracion Relay -> GitHub Actions): nuevo `scripts/process_nominas.py` (mismo patron que `process_bank_statements.py`), prompt "Extraer datos de nomina" creado en la DB Notion "Prompts para Relay", `processed_nominas.json` sembrado con los 38 archivos ya existentes en la carpeta Drive "Nominas" (no hace falta backfill, ya estaban todos cargados en la DB Nominas salvo un duplicado de subida). Se agrego ademas un chequeo de duplicados por Fecha de pago en Notion, y se fijo el nombre de empresa a "LUZUTANIA GROUP" (habia inconsistencia entre las dos filas mas recientes: "LUZUTANIAES GROUP SLU" vs "LUZUTANIAESP GROUP SLU"). Paso agregado a `sync-finance-data.yml`. Pendiente de validar con la proxima nomina real (julio 2026). Ver `DECISIONS.md` 2026-07-22.

## 2026-07-22 (1)

- Flujo "Organizar Movimientos": procesados 58 movimientos pendientes (16/12/2024 en adelante hasta 20/07/2026). Se detectó que la fase de cruce contra `TRIP_WINDOWS` (viajes) se había estado omitiendo — se aplicó ahora para el viaje "Granada" (18-19/07, buffer 3 días): 6 movimientos recategorizados a "Viajes" (Repsol Waylet, E.S. Orellana Per, Orellana Perdiz, La Cueva de 1900, Bonif. 2% Galp, Bonif.3%Shelldisa). Resueltos también 2 pares de reembolso: WWW.AMAZON ±9.99€ (Kindle Unlimited, cargo/reembolso del mes) y Kerastase ±47€ (cargo duplicado del 02/07, reembolsado el mismo día; queda un -47€ del 29/06 como compra real "Regalo Joha"). `reviewed_movements.json` actualizado con las 58 claves.
- Nuevo: skill `docs/skills/organizar-movimientos/` (con script `find_pending.py`) para que el cruce de pendientes, incluyendo la fase de viajes, se haga mecánicamente en toda sesión futura y no dependa de que el agente se acuerde. Ver `DECISIONS.md` 2026-07-22.

## 2026-07-21 (1)

- Eliminado el boton "Actualizar" de `index.html` (HTML, CSS y el bloque `<script>` con `GH_REPO`/`GH_WF`/`GH_TOKEN`/`triggerRefresh()`). Estaba roto desde antes (token revocado, ver `ROADMAP.md`) y el token seguia expuesto en texto plano en el archivo pese a estar revocado; se elimino sin reemplazarlo. Header simplificado a fecha de ultima actualizacion + link a Sheets. Los workflows de sync se disparan manualmente via `gh workflow run` o la UI de GitHub Actions mientras no se decida una alternativa server-side. Ver `DECISIONS.md` 2026-07-21.

## 2026-07-20 (2)

- Corregido bug critico en `scripts/sync_finance_data.py`: la Ganancia mensual de Peerberry (mayo 2026 en adelante, meses sin fila Mensual de respaldo) sumaba el Profit acumulado crudo de cada semana en vez de la ganancia real de esa semana. En produccion esto mostraba mayo=2.841,92€/55,06% y junio=3.714,93€/44,04% de rentabilidad; corregido a mayo=31,09€/0,60% y junio=34,21€/0,58%. Nueva funcion `_peerberry_semanal_con_retorno()` calcula el delta real y el retorno semanal; `build_rendimiento_mensual()` y `build_inversiones()` ahora encadenan (TWR) esos retornos semanales para el % de Peerberry en vez de promediar solo capital de inicio/fin de mes, lo que de paso reduce la distorsion por aportes grandes a mitad de mes (pedido original de Matias). Validado contra los datos reales de Notion antes de subir. Ver `DECISIONS.md` 2026-07-20.

## 2026-07-20 (1)

- Organizar Movimientos: agregado `{ name: 'Viaje a Granada', start: '2026-07-18', end: '2026-07-19' }` a `TRIP_WINDOWS` en `js/app.js`, tomado del evento "Viaje a Granada" en Google Calendar (creado 18/07, no existía cuando arrancó el viaje). Reclasificados a Viajes: BIZUM ENVIADO -35€ 19/07 (nota "Hotel Granada") y SANSE I -23,52€ 18/07 (nota "Combustible viaje Granada"). **Causa raíz de por qué no se detectó solo:** la Fase 4 (Viajes) del flujo depende de que `TRIP_WINDOWS` ya tenga la ventana cargada — no hay chequeo automático contra Google Calendar. A partir de ahora, antes de correr Fase 4 hay que revisar Calendar por viajes nuevos no reflejados todavía en `TRIP_WINDOWS`. Quedan pendientes más cargos del viaje a Granada que aparecerán en los próximos días (dentro del buffer de 3 días desde el 19/07 se detectan solos; más tarde, avisar explícitamente).

## 2026-07-17 (13)

- MyInvestor: corregida la ventana de Gmail (`after:2024/11/25`) tras detectar que el historial traia meses de 2024 con multiples cuentas/carteras conflictivas (confirmado por el usuario). Filas fuera de ventana borradas en Notion; segunda corrida valido los 19 meses conocidos (dic 2024-jun 2026) identicos, sin cambios. Flujo MyInvestor implementado y cerrado. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (12)

- MyInvestor: escrito `scripts/process_myinvestor_emails.py` + paso nuevo en `sync-finance-data.yml`, reusando las credenciales OAuth de Gmail ya generadas para Peerberry. A diferencia de Peerberry, el flujo de Relay/Make para MyInvestor nunca corrio en produccion (solo tests), asi que el riesgo de duplicados por fecha es menor. Validacion con corrida real pendiente. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (11)

- Peerberry: primera corrida real detecto 5 filas duplicadas en Rendimiento Inversiones (semanas ya cargadas antes del fix de prompt del 13/07, con fecha corrida y Ganancia de "Interest income" en vez de "Profit"). Detectado antes de cerrar el paso comparando agregados mensuales contra suma manual. Corregido borrando las filas viejas en Notion; `finance_data.json` regenerado: mayo 2.841,92€, junio 3.714,93€, julio 1.548,24€, todos verificados contra la suma de semanas individuales. Paso Peerberry del plan Relay dado por validado y cerrado. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (10)

- Peerberry: escrito `scripts/process_peerberry_emails.py` + paso nuevo en `sync-finance-data.yml`. Requiere OAuth con refresh_token para Gmail (no cuenta de servicio — Gmail personal no soporta domain-wide delegation). Pendiente: crear OAuth Client ID, correr `scripts/get_gmail_refresh_token.py`, cargar 3 secrets nuevos, y validar con un email real. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (9)

- **Decisión final de arquitectura:** los 4 flujos de email/Drive (Movimientos, Peerberry, MyInvestor, Nóminas) van a GitHub Actions, no Make — límite de tamaño de mensaje de Gmail en Make sin workaround, y objetivo de minimizar herramientas (Make queda con 0 escenarios activos). Nóminas cambia de diseño: carga manual del PDF a Drive en vez de lectura automática del email. Notion actualizado (filas 2, 3, 4). Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (8)

- Construidos vía API de Make los escenarios "Emails financieros" (Peerberry+MyInvestor) y "Nóminas" (separado tras un problema de límite de tamaño de adjunto que tumbaba el trigger compartido). Peerberry validado con email real, con fix de prompt (confundía dos secciones del email). MyInvestor y Nóminas con código listo, validación real pendiente. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (7)

- Flujo de Movimientos: primera validación con extracto real en paralelo con Relay. 7 movimientos extraídos, los 7 coincidieron exactamente con lo ya cargado por Relay (0 duplicados creados). Categorización idéntica. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (6)

- Flujo de Movimientos en GitHub Actions: prueba de humo exitosa (run 29571518185). Google Drive API estaba deshabilitada en el proyecto de la cuenta de servicio, se habilitó. Los 25 extractos históricos ya en la carpeta se pre-cargaron como procesados para que el flujo no los reprocese. Falta probar con un extracto real nuevo. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (5)

- Implementado `scripts/process_bank_statements.py` + paso nuevo en `sync-finance-data.yml`: reemplazo del flujo de Relay para Movimientos (Drive → IA → Notion), con control de duplicados que Relay no tenía. Falta el secret `GOOGLE_SERVICE_ACCOUNT` y la prueba con un extracto real. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (4)

- Reparto final de herramientas para la migración Relay: Make (1 escenario, Peerberry+MyInvestor+Nóminas vía router) + GitHub Actions (Movimientos + Talho Argentino/Gastos del local, reusando la misma infraestructura de polling). 2 herramientas en total, ambas gratis. Plan de Notion actualizado (filas 2, 3, 4, 4.5). Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (3)

- Seguridad: se descarta el parche rápido para el token expuesto en `index.html` (GitHub bloqueó el commit por secret scanning). Se decide el arreglo de fondo: webhook de Make en vez de token embebido en el cliente. El botón "Actualizar" queda roto en producción (token viejo revocado) hasta implementar el webhook. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (2)

- Paso 1 de la migración Relay (Movimientos): decidido GitHub Actions en vez de Make, tras chequear que el plan Free de Make solo permite 2 escenarios activos (se reservan para Peerberry/MyInvestor/Nóminas, con trigger por email). Fila del plan en Notion actualizada. Ver `DECISIONS.md` 2026-07-17.

## 2026-07-17 (1)

- Migración de Relay: export completo del workspace (14 workflows) revisado; 5 descartados por no ser del dashboard. Los 9 relevantes guardados en `docs/relay-export/` con `README.md` documentando trigger/procesamiento/escritura/post-acción de cada uno. Fila "4.5" agregada al plan de Notion (flujo Gastos Talho Argentino / Sync Sociedad Data, no cubierto antes). Ver `DECISIONS.md` 2026-07-17.

## 2026-07-14 (10)

- Card "Incrementos" (tab Inversiones): el renglón del mes en curso se estima con el neto de aportes/retiros (categoría "Inversion") cuando falta el reporte de alguna plataforma (ej. MyInvestor mensual todavía no llegó), en vez de mostrar el delta de capital con fill-forward. Se marca "(estimado por aportes)". Ver `DECISIONS.md` 2026-07-14.

## 2026-07-14 (9)

- Gráfico de nómina: promedio móvil se reinicia por etapa (evita falsos positivos al cambiar de ingresos, ej. paro→Between). Panel de outliers: los meses con IRPF siempre aparecen, sin depender del umbral de 15% (fix del caso junio 2026, que coincide con el primer mes de la etapa Luzutania y por eso el criterio estadístico solo nunca lo iba a detectar). Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, orden 9).

## 2026-07-14 (8)

- Corrección: gráfico de nómina vuelve a un corte, ahora en enero 2025 (18 meses, todo real). `scripts/sync_finance_data.py`: `NOMINA_INICIO="2025-01"`, `HISTORICO_MANUAL` reducido al override de marzo 2025. Ford (~1.115€/mes) y Valeo (~1.961€/mes, corregido por 14 pagas/año) pasan a nota de texto fija en `index.html`, fuera del gráfico. Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, orden 9).

## 2026-07-14 (7)

- Gráfico de nómina: histórico completo 2022-01 a 2026-06 (54 meses), reemplaza el corte de abril 2025. `scripts/sync_finance_data.py`: `HISTORICO_MANUAL` (Ford, Valeo estimado, mudanza, paro sin cobrar, marzo 2025 combinado) + fallback real de Movimientos para paro dic 2024-feb 2025 (filtrado por Concepto, fix de un bug de contaminación de categoría en dic 2024) + nuevos campos `etapa` y `estimado` por mes. `js/charts.js`: sombreado por etapa, puntos huecos para estimado, nueva leyenda `#nomina-etapas-legend`. Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, orden 9).

## 2026-07-14 (6)

- Card de nómina (tab Resumen): layout de dos columnas, gráfico + panel lateral `#nomina-outliers` con los meses que superan en más de 15% el promedio móvil 12m (motivo: IRPF si aplica, o "pago adicional" genérico). `js/charts.js`: `maintainAspectRatio:false` para que el canvas llene su columna. Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, orden 9).

## 2026-07-14 (5)

- Gráfico de nómina (tab Resumen): incluye devoluciones de Hacienda (IRPF). `scripts/sync_finance_data.py`: `build_nominas()` recibe `movimientos` y suma al mes de cobro los que tengan categoría Nomina + Nota="IRPF". Marcados en Notion: 2025-04-10 (173,57€) y 2026-06-06 (619,54€). `js/charts.js`: puntos IRPF con forma de rombo más grande, tooltip y nueva leyenda `#nomina-irpf-note` con los meses afectados. Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, orden 9).

## 2026-07-14 (4)

- Corrección sobre la entrada anterior: el gráfico de nómina descarta el histórico de Ford Argentina (2022, conversión ARS→EUR) y arranca en abril 2025. `scripts/sync_finance_data.py`: eliminado `FORD_HISTORICO_EUR`, nueva constante `NOMINA_INICIO = "2025-04"` en `build_nominas()`. Ver `DECISIONS.md` 2026-07-14 (corrección, auditoría 2026-07, orden 9).

## 2026-07-14 (3)

- Tab Resumen: nueva card "Evolución de ingresos (nómina) · interanual" (`index.html`, `#chart-nomina`). Combina la DB Notion "Nominas" (empresa, período) con conversión histórica de las nóminas de Ford Argentina 2022 (ARS → USD dólar blue → EUR, valores fijos en `FORD_HISTORICO_EUR`). Nuevo campo `nominas` en `finance_data.json`, generado por `fetch_nominas_notion()` / `build_nominas()` en `scripts/sync_finance_data.py`. Nueva función `renderNominaTrend()` en `js/charts.js`: serie mensual continua (huecos = período real sin nómina, no huecos de datos), promedio móvil 12m, variación interanual del último mes, período por empresa en texto. Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, orden 9).

## 2026-07-14 (2)

- Tab Inversiones: nueva card "Aportes y retiros (categoría Inversion)" (`index.html`, `#inv-aportes-retiros`) y función `renderInvAportesRetiros()` en `js/app.js`. Separa aportes brutos (monto negativo) de retiros (monto positivo) dentro de la categoría Inversion, mes actual y últimos 12 meses; el neto ya no se usa como medida de ahorro. Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, fila 7).

## 2026-07-14

- Sección "Suscripciones" (`js/insights.js`): agregado total anual proyectado junto al total mensual de suscripciones activas, y "ahorro anual conseguido" por las cancelaciones de Microsoft 365, Kindle Unlimited y Wellhub (515,76€/año, calculado sobre el último cargo real de cada una). Wellhub se canceló en junio 2026 (no julio como figuraba en la auditoría). Ver `DECISIONS.md` 2026-07-14 (auditoría 2026-07, fila 5).

## 2026-07-13 (2)

- `scripts/sync_finance_data.py`: nueva función `check_relay_gaps()` — aborta el sync (exit code distinto de 0) si detecta huecos en la carga de Relay: sin fila Semanal de Peerberry en 10 dias, sin fila Mensual de MyInvestor del mes anterior pasado el dia 10, o sin movimientos nuevos en Movimientos en más de 5 dias. Mensajes con prefijo "HUECO RELAY:" para distinguirlos de un fallo de sync. Ver `DECISIONS.md` 2026-07-13 (auditoria 2026-07, fila 2).

## 2026-07-13

- Flujo "Organizar Movimientos": nuevo paso 2 verifica si hay ediciones manuales en Notion (columna nativa `Last edited time`, agregada a la DB Movimientos) más recientes que el `generated_at` de `finance_data.json`; si las hay, dispara `sync-finance-data` antes de continuar. Ver `DECISIONS.md` 2026-07-13 (auditoria 2026-07, fila 1).

## 2026-07-10 (6)

- Grafico "Acumulado vs Benchmark": sombreado por periodo de cartera MyInvestor (GREY hasta jun-2025, RED desde jul-2025, confirmado por email de rentabilidad mensual). Rangos hardcodeados en js/app.js (no hay campo de cartera en finance_data.json); actualizar manualmente si cambia de nuevo.

## 2026-07-10 (5)

- Grafico "Rentabilidad mensual por plataforma": eliminada la linea "Acumulado" (y su serie auxiliar "Cero (acumulado)") — ahora vive sola en el grafico nuevo "Acumulado vs Benchmark". El grafico mensual queda solo con Peerberry, MyInvestor y el punto "Total del mes".

## 2026-07-10 (4)

- Benchmark MSCI World en tab Inversiones (auditoria fila 8): nuevo grafico "Acumulado vs Benchmark" entre rentabilidad mensual y acumulado por año, comparando el TWR de la cartera contra IWDA.AS (iShares Core MSCI World, EUR) desde enero 2025. Dato del benchmark obtenido automaticamente de la API publica de Yahoo Finance en cada sync (sin carga manual, sin dependencias nuevas). Ver DECISIONS.md.

## 2026-07-10 (3)

- Limpieza de archivos obsoletos (auditoria fila 12): eliminados .github/workflows/read-relay-prompt.yml, update-relay-prompt.yml, prompt_relay_current.txt, scripts/update_sheet_cells.py, scripts/read_relay_prompt.py, scripts/find_and_update_nota.py. El prompt de Relay vive en la DB Notion "Prompts para Relay" desde el 09/07/2026; update-sheet-cells.yml (workflow del que dependian estos scripts) se elimino el 30/06/2026. Verificado: ningun otro workflow los referenciaba. Libera el secret GOOGLE_SERVICE_ACCOUNT para borrado seguro (ya no lo usa nada en el repo).

## 2026-07-10 (2)

- scripts/sync_finance_data.py: `build_inversiones()` migrada de Google Sheets a Notion (DB "Rendimiento Inversiones") — capital y rendimiento (%) del tab Inversiones ya no dependen de Sheets ni de GOOGLE_SERVICE_ACCOUNT. Eliminadas funciones de parseo del Sheet (parse_amount, parse_pct, parse_mes_label, parse_date) y credenciales de Google. Nuevo Guard D en sanity_check(). sync-finance-data.yml simplificado (sin instalar librerias de Google). Validado mes a mes antes de desplegar y ejecutado en produccion con exito (20 meses de capital, dic-2024 a jul-2026). El grafico de Rendimiento % cambia de valores respecto al historico (la columna del Sheet mezclaba depositos con rentabilidad real). El grafico de Capital ahora arranca en dic-2024 en vez de marzo-2024 (decision aceptada por el usuario). Ver DECISIONS.md.
- Pendiente accion manual: borrar secret GOOGLE_SERVICE_ACCOUNT_JSON del repo (ya no se usa).

## 2026-07-10

- docs: sincronizada PROJECT_MEMORY.md con el estado real del sistema — seccion obsoleta de notas por columna K reemplazada por puntero a "Flujo Organizar Movimientos"; "Estado actual del sistema" ya no lista Inversiones/insights/anomalias como pendientes (estan implementados); corregida la afirmacion de que Peerberry esta liquidada (activa, capital 11.720,08€ al 05/07/2026). Sin cambios de codigo. Ver DECISIONS.md.
- docs: ROADMAP.md — la tarea "Panel de revision de transacciones" ya no depende del workflow eliminado `update-sheet-cells.yml`; queda marcada para replantear el mecanismo de escritura antes de implementar.

## 2026-07-09 (3)

- sync_finance_data.py: guard de sanidad antes de escribir finance_data.json (aborta si 0 movimientos, caida >10% del conteo, o ganancia de inversiones vacia teniendo datos previos).
- sync-finance-data.yml: crea una issue automatica si el workflow falla (permiso issues: write). Ver DECISIONS.md.

## 2026-07-09 (2)

- docs: corregido el estado de Relay en PROJECT_MEMORY.md — Relay sigue activo escribiendo en Notion (Movimientos y Rendimiento Inversiones); diagrama de pipeline actualizado (Relay→Notion, sin Sheets ni Action de verificacion); parrafos de automatizacion pendiente de Rendimiento Inversiones marcados como operativos. Sin cambios de codigo. Ver DECISIONS.md.

## 2026-07-09

- js/insights.js: `renderSuscripciones()` aplica el corte `RECURRING_HIDE_DAYS` (180 días sin cobro) también a "Otros cargos recurrentes", antes solo afectaba a Suscripciones. Ver DECISIONS.md.

## 2026-07-08 (8)

- Gráfico de rentabilidad mensual: la línea de Acumulado vuelve a tener eje propio (derecho), mientras que barras y rombo comparten el eje izquierdo. Zona negativa del acumulado sombreada en rojo claro. Línea punteada gris marcando el cero en el eje del acumulado (oculta de leyenda y tooltip). Ver DECISIONS.md.

## 2026-07-08 (7)

- Nuevo gráfico en tab Inversiones: acumulado por año — una curva de TWR compuesto por año calendario (reinicia en 0% cada enero), en vez de un solo acumulado histórico. Permite comparar visualmente 2025 vs 2026 en el mismo tramo del año.
- sync_finance_data.py: nuevo campo `acumulado_anio` en `inversiones.rendimiento_mensual`.
- js/app.js: nueva función `renderInvAcumuladoAnual()`. index.html: nuevo canvas `chart-inv-acumulado-anual`.
- Workflow sync-finance-data disparado manualmente para regenerar finance_data.json.

## 2026-07-08 (6)

- Gráfico de rentabilidad mensual (tab Inversiones): barras y curva de Acumulado ahora comparten un solo eje Y (antes eje dual). Eje X ya no muestra diciembre 2024 (arranca en enero 2025).
- Nuevo indicador: rombo "Total del mes" (rentabilidad combinada Peerberry + MyInvestor, ponderada por capital) sobre cada mes, mismo estilo visual que el rombo de "promedio 3 meses" del gráfico mensual en Resumen.
- sync_finance_data.py: nuevo campo `total` en `inversiones.rendimiento_mensual`.
- Workflow sync-finance-data disparado manualmente para regenerar finance_data.json.

## 2026-07-08 (5)

- Fix: corregido "Fecha reporte" de la fila Notion "Peerberry febrero 2026" (estaba en 2026-03-02, ahora en 2026-02-23). Causaba que febrero 2026 apareciera vacío en el gráfico de rentabilidad y que marzo tuviera la ganancia de Peerberry duplicada (71,66€ en vez de 24,87€). Ver DECISIONS.md.
- Workflow sync-finance-data disparado manualmente para regenerar finance_data.json.

## 2026-07-08 (4)

- Tooltip del gráfico de rentabilidad mensual (tab Inversiones) muestra "(sin aportes ese mes)" cuando la variación de capital de esa plataforma en el mes es puramente de mercado (sin depósitos ni retiros). Confirmado que la caída del acumulado en marzo-abril 2025 fue real (pérdida de -380€ y -229€ en MyInvestor sin aportes), no un error de cálculo. Ver DECISIONS.md.
- sync_finance_data.py: nuevos campos `sin_aportes_pb` y `sin_aportes_mi` en `inversiones.rendimiento_mensual`.
- Workflow sync-finance-data disparado manualmente para regenerar finance_data.json.

## 2026-07-08 (2)

- Fix: rentabilidad mensual de MyInvestor en el gráfico de Inversiones ahora usa saldo medio (promedio capital mes anterior + capital mes actual) en vez de capital del mes anterior, alineado con la metodología que MyInvestor reporta en sus propios mails. Verificado contra el mail de junio (1,8% reportado vs 1,76% calculado). Ver DECISIONS.md.
- Workflow sync-finance-data disparado manualmente para regenerar finance_data.json.

## 2026-07-08

- Nuevo gráfico en tab Inversiones: rentabilidad mensual por plataforma (barras agrupadas Peerberry/MyInvestor + curva de acumulado TWR compuesto). Ver DECISIONS.md.
- sync_finance_data.py: nuevo campo `inversiones.rendimiento_mensual` en finance_data.json.
- js/app.js: nueva función `renderInvRendimiento()`. index.html: nuevo canvas `chart-inv-rendimiento`.
- Workflow sync-finance-data disparado manualmente para regenerar finance_data.json.

## 2026-07-07 (6)

- KPI de rentabilidad de inversiones: ahora siempre muestra el último mes calendario completo (no el mes en curso), y espera a que MyInvestor haya reportado ese mes antes de mostrarlo. Ver DECISIONS.md.

## 2026-07-07 (5)

- Eliminado el campo "Profit acumulado" de la DB Notion "Rendimiento Inversiones" (no lo consumía sync_finance_data.py). Ver DECISIONS.md.

## 2026-07-07 (4)

- Card "Rentabilidad inversiones" ahora muestra el mes real ("· junio") en vez de "· último mes". Ver DECISIONS.md.
- sync_finance_data.py: nuevo campo `periodo_ultimo_mes` en `inversiones.kpi` (total y por plataforma).
- Workflow sync-finance-data.yml disparado manualmente para regenerar finance_data.json.

## 2026-07-07 (3)

- Revertida la unificación de cards: "Patrimonio invertido" y "Rentabilidad inversiones · último mes" vuelven a ser dos cards separadas. Se mantiene sin la línea "Rentabilidad 12m (compuesta)". Ver DECISIONS.md.

## 2026-07-07 (2)

- Unificadas las cards "Patrimonio invertido" y "Rentabilidad inversiones · último mes" (tab Resumen) en una sola card. Se quita la línea "Rentabilidad 12m (compuesta)". Ver DECISIONS.md.
- js/charts.js: `renderKPIs()` modificado, sin cambios en el cálculo de datos.

## 2026-07-07

- Suscripciones inactivas dejan de mostrarse pasados 6 meses (180 días) sin cobros. Antes quedaban visibles para siempre en la sección colapsable "Inactivas". Ver DECISIONS.md.
- js/insights.js: nueva constante `RECURRING_HIDE_DAYS`, campo `diasSinCobro` en cada registro recurrente, filtro en `renderSuscripciones()`.

## 2026-07-06 (5)

- Unificado el cálculo de capital invertido entre Resumen ("Patrimonio invertido") e Inversiones ("Capital total"): ambos usan ahora `fillForwardCapital()` (js/state.js), antes solo Inversiones aplicaba fill-forward. Corrige discrepancia cuando MyInvestor todavía no reportó el mes en curso. Ver DECISIONS.md.

## 2026-07-06 (4)

- KPI "Rentabilidad inversiones": se retira la linea "Aportado (12m)" (total y por plataforma). Motivo: dependia de reconciliar Movimientos contra emails plataforma por plataforma, categoria "Inversion" mezclada con nomina/traspasos/prestamos - no daba resultado confiable a tiempo razonable. Ver DECISIONS.md.
- sync_finance_data.py: `_kpi_from_series()` simplificado, ya no devuelve `aportes_12m`/`aportes_12m_incompleto`.
- js/charts.js: tarjeta de rentabilidad sin fila de aportado ni nota de dato incompleto.

## 2026-07-06 (3)

- Backfill de Aportes historico MyInvestor: 19 meses (dic 2024 - jun 2026), extraidos de los mails de rentabilidad.
- KPI ya no marca aportes incompleto para MyInvestor en la ventana de 12m.

## 2026-07-06 (2)

- KPI "Ahorro real 12m" reemplazado por "Rentabilidad inversiones": % ultimo mes, % 12m compuesto (TWR), y descomposicion aportado vs generado, total con desglose por plataforma.
- sync_finance_data.py: agregacion semanal/mensual unificada de Rendimiento Inversiones (Peerberry Semanal + MyInvestor Mensual), nuevo bloque inversiones.kpi en finance_data.json.
- Verificado en produccion: sync + deploy exitosos.

## 2026-07-06

- DB Notion "Rendimiento Inversiones": agregados campos `Aportes` (number) y `Profit acumulado` (number).
- Backfill Peerberry junio 2026 desde mails semanales reales: 3 filas Semanal nuevas (07/06, 14/06, 21/06) y fila 28/06 completada. Cadena de Profit verificada.
- Convencion nueva documentada: Peerberry semanal, MyInvestor mensual (ver DECISIONS.md 2026-07-06).

## [2026-07-04] (fix)
- Corregida atribucion de mes en `inversiones.ganancia` para Peerberry: reportes que llegan el lunes de los primeros dias de un mes (cadencia semanal fija de Peerberry) ahora se atribuyen al mes que cierran, no al de recepcion. Afecto solo feb/mar 2026.

## [2026-07-04]
- KPI "Ahorro real · ultimos 12 meses" (tab Resumen) ahora usa Ganancia EUR real de la DB Notion "Rendimiento Inversiones" en vez del % de rentabilidad del Sheet (que mezclaba depositos con retorno). Nuevo campo `inversiones.ganancia` en finance_data.json. Ver DECISIONS.md para detalle y limitacion conocida de atribucion de mes en Peerberry.

## [2026-07-03] — Backfill Peerberry Rendimiento Inversiones: Enero 2025 completado, 16 meses pendientes

### Añadido
- 1 registro mensual de Peerberry (enero 2025): Ganancia 20,24€, Capital 2.799,64€, Fecha 2025-01-27.
- Método de extracción de correos de Peerberry validado: `Gmail:get_thread` → plaintextBody (descarte HTML posterior).

### Pendiente
- Peerberry: 16 meses (feb 2025 – may 2026). Todos los thread IDs ya identificados, procesamiento iniciado en tandas de 1-2 meses por sesión para gestionar costo de contexto (~20-30k tokens por correo HTML).

Detalle: `docs/DECISIONS.md`, entrada `[2026-07-03] Backfill Peerberry (sesión 1)`.

## [2026-07-03] — Rendimiento Inversiones: MyInvestor completo (19 meses, dic 2024-jun 2026), Peerberry a 2 meses

### Añadido
- 6 registros mensuales de MyInvestor cargados (dic 2025, ene-may 2026), completando el histórico dic 2024 – jun 2026 sin huecos.
- 1 registro mensual de Peerberry (dic 2024), más el baseline de Profit de nov 2024 (206,73€, no cargado como fila, usado solo para el cálculo).

### Pendiente
- Peerberry: 17 meses (ene 2025 – may 2026). Anchors (thread IDs de Gmail) ya identificados, ver `docs/DECISIONS.md` para la lista completa y el método de cálculo (`Profit(mes) − Profit(mes anterior)`). Pausado por costo de contexto de los correos de Peerberry (HTML completo por correo, no hay forma de pedir solo el texto plano).
- Configurar en Relay.app las reglas de parseo de ambos correos hacia esta DB (especificación completa en `docs/DECISIONS.md`).
- Reescribir `build_inversiones()` en `sync_finance_data.py` para leer de esta DB en vez de la hoja Inversiones, una vez el backfill de Peerberry esté completo.

Detalle en `docs/DECISIONS.md`, entrada `[2026-07-03] Backfill Rendimiento Inversiones: MyInvestor completo`.

## [2026-07-03] — Rendimiento Inversiones: DB creada en Notion, backfill parcial (13 meses MyInvestor)

### Añadido
- Nueva DB Notion "Rendimiento Inversiones" (data source `93eda06b-9207-4589-b3f0-66be10ab9caf`, en Finance Tracker): Fecha, Plataforma (Peerberry/MyInvestor), Periodo (Semanal/Mensual), Ganancia, Capital total, Fecha reporte. Reemplazará la hoja Inversiones de Sheets para capital y rendimiento.
- 13 registros mensuales de MyInvestor cargados (dic 2024, ene-nov 2025, jun 2026), extraídos manualmente de los correos "Rentabilidad de tu cartera en [mes]".
- 1 registro semanal semilla de Peerberry (semana cerrada 28/06/2026).
- `js/insights.js`: `getRendimientoLastMonths` corregido para convertir el campo "Rendimiento %" del Sheet a euros multiplicando por el capital del mes correspondiente, en vez de sumarlo como si ya fuera un importe en euros.

### Pendiente
- Backfill: dic 2025 – mayo 2026 de MyInvestor, historial completo de Peerberry (dic 2024 en adelante).
- Configurar en Relay.app las reglas de parseo de ambos correos hacia esta DB (especificación completa en `docs/DECISIONS.md`).
- Reescribir `build_inversiones()` en `sync_finance_data.py` para leer de esta DB en vez de la hoja Inversiones, una vez el backfill esté completo y Relay esté configurado.

Detalle de la verificación de correos y decisiones en `docs/DECISIONS.md`, entrada `[2026-07-03] Backfill parcial Rendimiento Inversiones`.

## [2026-07-03] — Fase 2: Suscripciones, KPI Ahorro real e Insights automáticos

### Añadido
- `js/insights.js` — nuevo módulo (cargado entre `filters.js` y `charts.js`): detección de cargos recurrentes por cadencia mensual, clasificación suscripciones vs. financiación/recibos, alias de suscripciones conocidas, insights mensuales y helpers de ahorro real.
- Sección "Suscripciones" en el tab Resumen (`#subs-card`): suscripciones activas con total €/mes, inactivas en gris (verificación de cancelaciones — M365, Kindle y Wellhub pasarán a "Sin cobros" al cumplirse 45 días sin cargo), y "Otros cargos recurrentes" colapsado.
- Bloque "Insights" en el tab Resumen (`#insights-card`): variación de gasto del último mes completo vs. el previo, top 3 variaciones por categoría (≥50€) y alertas de gasto fuera de rango histórico (media + 2σ de 6 meses).
- Cuarta tarjeta KPI "Ahorro real · últimos 12 meses" en `renderKPIs` (charts.js): balance líquido + rendimiento de inversiones, con desglose de aportes netos y tasa de ahorro real.

### Cambiado
- `index.html`: import de `js/insights.js` y dos contenedores nuevos en el panel Resumen.
- `js/app.js`: `renderResumen()` llama a `renderInsights()` y `renderSuscripciones()`.

### Validado
- `node --check` sobre los 5 módulos JS.
- Lógica ejecutada contra `finance_data.json` real (2.494 movimientos): 11 suscripciones detectadas, 5 activas (29,96€/mes), insights junio vs mayo coherentes.

Detalle de decisiones en `docs/DECISIONS.md`, entrada `[2026-07-03] Fase 2 analítica`.

## [2026-07-01] — Fix: gráfico Talho Argentino, gasto semanal y acumulado en escalas distintas

### Corregido
- `js/app.js`: chart `chart-talho-bars` (tab Talho Argentino) usaba dos ejes Y (`y` para gasto semanal, `y2` para acumulado), cada uno con su propia escala, dificultando la comparación visual. Ambos datasets ahora comparten el eje `y` con la misma escala. Eje `y2` eliminado de `scales`.

## [2026-06-30] — Fix: KPI "Sin analizar por Claude" mostraba 241 en vez del conteo real

### Corregido
- `deploy-pages.yml`: agregado `reviewed_movements.json` a los archivos copiados a `_site/`. Había quedado afuera al filtrar el artifact (entrada anterior del mismo día), rompiendo el `fetch` que el frontend hace a ese archivo y haciendo que el KPI contara todos los candidatos como no revisados. Detalle en `docs/DECISIONS.md`, entrada `[2026-06-30] Fix: filtrado del artifact rompió el KPI "Sin analizar por Claude"`.



### Agregado
- `deploy-pages.yml`: nuevo step que arma `_site/` con solo `index.html`, `js/`, `finance_data.json`, `sociedad_data.json`, `.nojekyll` antes de publicar.

### Eliminado
- `debug_log.txt` y `tmp_sheet_debug.txt` — archivos sueltos en la raíz con movimientos personales en texto plano, resabios de sesiones de diagnóstico previas.

### Corregido
- Causa real de `deployment_queued` indefinido (síntoma recurrente durante toda la sesión, sobrevivió al cambio de Source y al fix del trigger): el environment `github-pages` quedó corrupto por la sucesión de deployments cancelados durante el debugging. Borrado manualmente desde Settings → Environments y recreado limpio. Verificado con ciclo completo exitoso. Detalle en `docs/DECISIONS.md`, entrada `[2026-06-30] Optimización: deploy de Pages filtrado + causa real de deployment_queued resuelta`.

### Resultado
- El sitio público ya no expone `docs/`, `scripts/`, `prompt_relay_current.txt` ni `reviewed_movements.json`.
- Ciclo botón Actualizar → sync → commit → deploy automático → success, confirmado de punta a punta.



### Cambiado
- `.github/workflows/sync-finance-data.yml` y `.github/workflows/sync-sociedad-data.yml`: agregado step `Trigger Pages deploy` que ejecuta `gh workflow run deploy-pages.yml` tras un commit exitoso. Agregado permiso `actions: write` a ambos.

### Corregido
- El botón "Actualizar" disparaba los syncs y estos comiteaban `finance_data.json`/`sociedad_data.json` correctamente, pero el deploy del sitio nunca se activaba — los pushes hechos con `GITHUB_TOKEN` automático no disparan otros workflows por diseño de GitHub (previene loops de automatización). Verificado con ciclo completo: sync → commit → deploy automático → success. Detalle en `docs/DECISIONS.md`, entrada `[2026-06-30] Fix: botón "Actualizar" no disparaba deploy tras el cambio a GitHub Actions`.



### Agregado
- `.github/workflows/deploy-pages.yml` — workflow propio de deploy (trigger: push a `main`, `workflow_dispatch`; usa `actions/configure-pages`, `actions/upload-pages-artifact`, `actions/deploy-pages`; `concurrency` con `cancel-in-progress`).

### Cambiado
- Settings → Pages → Source: de "Deploy from a branch" a "GitHub Actions".

### Corregido
- El intento anterior (`.nojekyll`, ver entrada de abajo) resultó insuficiente: el deployment seguía trabándose en `deployment_queued` indefinidamente. La causa real era el modo legacy "Deploy from a branch", que gestionaba mal la concurrencia entre deployments encadenados (varios commits seguidos de los workflows de sync + docs). El nuevo workflow vía Actions resuelve esto de raíz — verificado con un ciclo completo real (sync → commit → deploy → success en segundos, sin colas). Detalle en `docs/DECISIONS.md`, entrada `[2026-06-30] Fix definitivo: GitHub Pages cambiado a "GitHub Actions" como Source`.

## [2026-06-30] — Fix (insuficiente, ver entrada de arriba): deployment de GitHub Pages bloqueado por build de Jekyll

### Agregado
- `.nojekyll` (archivo vacío en la raíz) — desactiva el procesamiento Jekyll de GitHub Pages, innecesario para este sitio estático puro.

### Corregido
- El botón "Actualizar" del dashboard quedaba bloqueado ~4 minutos en "deployment queued" por builds de Jekyll fallidos en commits previos de documentación. Con `.nojekyll`, los deployments vuelven a completar en segundos. Detalle en `docs/DECISIONS.md`, entrada `[2026-06-30] Fix: GitHub Pages bloqueado por build de Jekyll fallido`.



### Eliminado
- `.github/workflows/update-sheet-cells.yml` — obsoleto, Relay ya no escribe en Sheets.
- `.github/workflows/find-update-nota.yml` — obsoleto por el mismo motivo.

### Cambiado
- Flujo "Organizar Movimientos": la escritura de categoría y nota ahora usa `notion-update-page` vía MCP (localizando la página por fecha+concepto+monto) en vez de `update-sheet-cells.yml`. Detalle completo en `docs/PROJECT_MEMORY.md`, sección "Flujo Organizar Movimientos".
- Relay configurado para escribir solo en Notion (sin paralelo con Sheets, por decisión del usuario — se saltó la fase de validación de 1-2 semanas).

### Sin cambios
- `update-relay-prompt.yml` y `read-relay-prompt.yml` se mantienen activos.
- Hoja Inversiones en Sheets sigue en uso normal — su migración a Notion queda como fase futura sin fecha.

### Estado
- Google Sheet Movimientos deja de recibir escrituras desde hoy. Queda como histórico de solo lectura.
- Migración completa: detalle en `docs/DECISIONS.md`, entrada `[2026-06-30] Migración Sheets → Notion: completada (8/8 pasos)`.



### Añadido
- `sync_finance_data.py` reescrito: la sección Movimientos ahora lee de la API REST de Notion (`POST /v1/data_sources/{id}/query`, `Notion-Version: 2025-09-03`, paginado vía `start_cursor`/`has_more`) en vez de Google Sheets. La sección Inversiones no cambió, sigue leyendo Sheets.
- Workflow `sync-finance-data.yml` actualizado: nuevas env vars `NOTION_TOKEN` (secret existente) y `NOTION_MOVIMIENTOS_DATA_SOURCE_ID`; dependencia `requests` agregada al step de instalación.
- Integración "Notion Talho" (la del secret `NOTION_TOKEN`) conectada manualmente a la página Finance Tracker en Notion — no estaba conectada, causaba 404 en las queries.

### Validado
- 3 dispatches manuales del workflow en producción: 2 fallos diagnosticados (versión de API incorrecta, integración sin conectar) y corregidos, 1 éxito confirmado.
- `finance_data.json` generado con 2473 movimientos (2465 históricos + movimientos del 29/06 cargados en la prueba de Relay→Notion), 28 meses de capital y 11 de rendimiento en Inversiones — estructura idéntica a la versión anterior basada en Sheets.

### Decisión
Se saltó la fase de comparación en paralelo (paso 4 del plan original) y se desplegó directo a producción. Detalle completo en `docs/DECISIONS.md`, entrada `[2026-06-30] Migración Sheets → Notion: pasos 3-4 completados`.

## [2026-06-30] — Verificación de salud: prueba Relay → Notion (29/06/2026)

### Verificado
- 8 movimientos del 29/06/2026 comparados campo por campo entre Google Sheets (origen) y Notion (destino de la prueba del nuevo flujo de Relay): fechas, montos y conceptos coinciden exactos en los 8. Categoría y nota coinciden en 7/8; la discrepancia en "Kerastase" (Compras vs. Salud y Belleza, nota "Regalo Joha" faltante en Notion) se debió a una edición manual posterior en Sheets, no a un fallo del flujo de Relay. Prueba validada como correcta.



### Añadido
- Análisis de los 65 movimientos categorizados como "Otros" entre enero y junio 2025 (35 conceptos únicos).
- Identificación vía búsqueda web de 10 conceptos: SANITAS S A SEG. (seguro médico) → Salud y Belleza; DIGI SPAIN TELEC. y ORANGE JAEN ROLDA (operadores móviles) → Suscripciones; NYX*AIRservSpain (inflado de neumáticos en gasolineras) → Gastos coche; ARBITRADE CENTRO (vending, ya confirmado en lote anterior) → Comer afuera; ESTETICA ECOLOGIC y ROSA CREMA S.L. (cosmética/estética) → Salud y Belleza; JOMISOLEO HOSTALG (gasolinera Repsol, Madridejos) → Combustible; HOTEL PARQUESUR (hotel Leganés) → Salidas; LASER B360 (depilación láser, confianza media) → Salud y Belleza.
- 23 movimientos recategorizados vía `update-sheet-cells.yml` (FIND_AND_UPDATE, columna D), protocolo batch aplicado.
- Caso especial: dos movimientos NYX*AIRservSpain idénticos (misma fecha 10/05/2025, mismo importe -1,50€) requirieron 2 dispatches separados — FIND_AND_UPDATE solo actualiza una coincidencia por llamada cuando hay filas duplicadas exactas.
- Resultado: "Otros" en el rango bajó de 65 a 43 movimientos, y de -881,58€ a -159,31€.

### Sin recategorizar (quedan en "Otros")
25 conceptos sin confirmación suficiente: Ssrr (9 apariciones), BIZUM ENVIADO/RECIBIDO sin comercio identificable (5), HNOS BOLIVAR MAYA, SumUp *Glenhurst, MALAGA EXPESS, Adelanto honorari, PARAISO ESTACION, VALDEPEaAS, OUIGO Espana, Buckaroo *appw, My Investor, CUSTODIA.FONDOS, CA JERO SERVIRED/CAJERO SERVIRED/COSTE USO CA JERO (retiros de cajero), PRECIO SERV.ALERTAS, TRANSF. A SU FAVOR, TRANSFER INMEDIATA, ONE HUNDRED RESTR, MOVILIDAD ACM, TRASPASO, ABON.TARJ.CREDITO (abono sin comercio asociado, correcto como está).

## [2026-06-30] — Recategorización de movimientos "Otros" (últimos 12 meses)

### Añadido
- Análisis de los 39 movimientos categorizados como "Otros" en los últimos 12 meses (22 conceptos únicos, 5 recurrentes investigados una sola vez y aplicados a todas sus apariciones).
- Identificación vía Gmail (cuando había recibo) y búsqueda web (identificación de comercio) de 8 conceptos: MARVIZA (barbería/estética, Sanse) → Salud y Belleza; MYCARD (cuota tarjeta crédito CaixaBank) → Tarjeta; DELIKIA SP y ARBITRADE CENTRO (vending, café/snacks) → Comer afuera; BALCON DEL PARQUE y CASA CARMEN (restaurantes) → Comer afuera; SERICA SUBIRATS S (gasolinera) → Combustible; SOBRIAUTO (taller chapa y pintura, Leganés) → Gastos coche.
- 15 movimientos recategorizados vía `update-sheet-cells.yml` (FIND_AND_UPDATE, columna D), protocolo batch aplicado (Relay pausado antes de los 15 dispatches, reactivado después).
- Movimientos marcados en `reviewed_movements.json` (2318 entradas).
- Movimiento UBER * EATS PEN (29/06/2026, -23,89€) marcado como revisado — ya estaba correctamente categorizado, solo faltaba el registro.

### Sin recategorizar (quedan en "Otros")
14 conceptos sin confirmación suficiente: CAIXABANK PAYMENT (probable cuota DIGI móvil, sin recibo directo), RUKITECH (única empresa con ese nombre encontrada es japonesa, no aplica), DAILY, MADRI, TCB 2025 GIRA 2, COBRO, CUSTODIA.FONDOS, PRECIO SERV.ALERTAS, P.SERV.CERTIF., CAZALEGAS, DONAELIA SL, T214, SARANDRE SL, ESTANCO ALCOBENDA, ESTETICA ECOLOGIC, CRED MA JADAHONDA, AMAZON* ZL2PP1154.

## [2026-06-30] — Migración Sheets → Notion: inicio (pasos 1-2)

### Añadido
- DB `Movimientos` creada en Notion (hija de Finance Tracker), schema: Fecha, Concepto, Monto, Categoria (select, 20 opciones), Nota.
- 2.465 movimientos históricos importados manualmente vía CSV exportado del Sheet.
- Verificación de integridad post-importación: conteo exacto (2.465/2.465), distribución por categoría coincide a centavo en las 19 categorías presentes, patrón de duplicados idéntico al origen.

### Corregido
- Nota residual "TEST — borrar" en AMAZON.ES (4/06/2026, -6,49€) — arrastrada de una prueba anterior no limpiada antes de exportar el CSV. Corregida a "Libro Kindle 'Inside Delta Force'" directamente en Notion.

### Pendiente
- Eliminar manualmente página vacía `[BORRAR — creada por error]` en la DB Movimientos (creada por error de tooling, sin herramienta de borrado vía MCP).
- Pasos 3-8 del plan de migración: reescritura de `sync_finance_data.py`, configuración de Relay→Notion en paralelo, validación, desactivación de Sheets como destino de escritura, actualización del flujo "Organizar Movimientos".

## [2026-06-29] — Auditoría y corrección de notas (col K)

### Corregido
- Auditadas las 52 notas de la columna K cruzando con Gmail, Calendar y verificación de comercios.
- Detectado desfase sistemático: notas de compras Amazon/ropa duplicadas o desplazadas a movimientos vecinos no relacionados.
- 19 correcciones aplicadas vía FIND_AND_UPDATE (14 limpiezas + 5 reubicaciones), trigger Relay pausado, espaciado 30s.
- APPLE.COM/BILL -29,99€ reetiquetado como LinkedIn Premium Career (verificado en factura Apple).
- Notas con valor: 52 → 43. Verificado contra JSON regenerado tras sync.

## [2026-06-24] — Tab Talho: sección Gastos de la sociedad

### Añadido
- Segunda sección en el tab Talho Argentino: `Gastos de la sociedad`.
- Gráfico de barras apiladas por semana: columna Mati (rojo) y Willy (ámbar), sobre eje Y izquierdo.
- Curva de acumulado (azul, eje Y derecho) con relleno, igual que el gráfico de Matias.
- Línea horizontal discontinua en 75.000€ con leyenda `Presupuesto`.
- Tabla de transacciones con columna `Pagado por` y selector de mes.
- Pie de tabla desglosa total Mati / Willy.
- Datos obtenidos en runtime desde Notion DB `Gastos del local` (ID `38933ce50e6880b9899beedec9156145`) vía REST API.
- Constantes `NOTION_TOKEN` y `NOTION_DB_ID` añadidas al bloque `<script>` de `index.html`.
- Función `renderSociedad()` en `app.js`; caché en `_sociedadData` para evitar re-fetch en cada renderizado.
- El gráfico de Matias se renombra visualmente con cabecera de sección `GASTOS DE MATIAS` y el nuevo bloque lleva `GASTOS DE LA SOCIEDAD`.

## [2026-06-23] — Tab Talho Argentino

### Añadido
- Nueva solapa `Talho Argentino` en el dashboard.
- Gráfico de barras (Jan–mes actual) con gasto mensual de la categoría `Talho Argentino`.
- Lista de transacciones con selector de mes para filtrar.
- `renderTalho()` en `app.js`; dispatch en `switchTab`.
- Sin cambios en el tratamiento de `Talho Argentino` en el resto del dashboard.

## 2026-06-23 — Organizar Movimientos

### change
- Movimientos del 22/06/2026 revisados: AMAZON.ES (-9,99€ Compras), Heladeras Talho A (-6.723,97€ Talho Argentino), Gastos conjuntos (-50€), 2x TRANSFER INMEDIATA Guille.
- PAYPAL EUROPE S. del 12/06 (-197,37€) consolidado con reintegro TRANSFER. EN DIV. del 22/06 (+164,43€): fila del reintegro eliminada, fila original actualizada a neto -32,94€. Nota en col K explicando el cobro anual erróneo de Relay.
- Mayo 2026: Amazon Prime (-4,99€, 05/05) y RECIBO VIVAGYM (-34,9€, 04/05) marcados como revisados.
- `reviewed_movements.json`: +8 entradas.

## 2026-06-18 — Organizar Movimientos

### change
- Ejecutadas las 4 fases del flujo: PayPal y Uber sin pendientes (al día). Amazon: 1 movimiento procesado. Viajes: 4 movimientos reclasificados.
- `WWW.AMAZON -6,84` (16/06, Compras): nota añadida en col K tras confirmar en Gmail el pedido (BEAST RAGE Guantes de Fitness, 14/06, importe exacto).
- 4 movimientos de Combustible (12/05: MOEVE TRUJILLO II x2, BP CAIADA, MOEVE ESTREMOZ N) reclasificados a Viajes — corresponden al viaje a Portugal (08-10/05) dentro del buffer de 3 días.
- Verificado Google Calendar hasta 18/06: no hay viajes nuevos pendientes de añadir a `TRIP_WINDOWS`.
- `reviewed_movements.json`: +5 entradas.

## 2026-06-10

### fix: KPI "Sin analizar por Claude" siempre incorrecto
- `js/app.js`: `reviewed_movements.json` es un array plano; el código leía `rrData.reviewed` (undefined) → `reviewedMovements` siempre vacío → KPI nunca marcaba nada como revisado. Corregido a `Array.isArray(rrData) ? rrData : (rrData.reviewed || [])`.

### fix: Update Sheet Cells workflow fallaba por secret incorrecto
- `.github/workflows/update-sheet-cells.yml`: referenciaba `secrets.GOOGLE_SERVICE_ACCOUNT` en lugar de `secrets.GOOGLE_SERVICE_ACCOUNT_JSON`. Causa directa de todos los errores de email de GitHub Actions.
## 2026-06-09 — Fix workflows: control de concurrencia y versiones de actions

### fix
- `sync-finance-data.yml`: añadido bloque `concurrency` (group: sync-finance-data, cancel-in-progress: false) para evitar colisiones en git push cuando se lanzan varias ejecuciones simultáneas. Las ejecuciones concurrentes fallaban con exit code 128 (git push rechazado por no-fast-forward).
- `read-relay-prompt.yml`: ídem concurrencia + actualización de actions obsoletos: `checkout@v3` → `@v4`, `setup-python@v4` → `@v5`, `python-version: '3.11'` → `'3.12'`. Los actions v3/v4 corren sobre Node 20, que GitHub Actions depreca el 16 jun 2026.

### root cause
Los fallos del 4 jun 2026 tuvieron dos causas distintas:
1. **Sync Finance Data**: múltiples ejecuciones manuales simultáneas durante una sesión de desarrollo. La primera en completar el push bloqueaba a las demás (non-fast-forward), provocando exit code 128 en el step "Commit and push".
2. **Read Relay Prompt**: workflow en desarrollo iterativo (3 ejecuciones con errores en 2 minutos) antes de estabilizarse. Mismo patrón de conflicto en push. Adicionalmente, usaba actions Node 20 ya advertidos como deprecados.

---

## 2026-06-05 — Mejoras prompt de categorización Relay

### change
- `Suscripciones`: añadidos SANITAS (seguro médico) y DIGI SPAIN (telco)
- `Suscripciones`: eliminado MOVILIDAD ACM (era incorrecto)
- `Gastos coche`: añadido MOVILIDAD ACM (parking/movilidad)
- `Inversion`: añadido CUSTODIA.FONDOS (comisión custodia de fondos)
- `Supermercado`: eliminado SANSE I (era ambiguo con Combustible)
- `Casos especiales`: SANSE I → Combustible por defecto, Supermercado si contexto de alimentación; PAYPAL EUROPE ≤15€ recurrente → Suscripciones

---

## 2026-06-05 — Notas en el flujo + correcciones

### change
- Fase 5 "Notas (col K)" añadida formalmente al flujo "Organizar Movimientos": enriquecimiento en cascada Amazon→Gmail / recibo→Gmail / tienda→web / blanco
- Movimiento Microsoft 365 (PAYPAL EUROPE, fila 279) reclasificado de Compras a Suscripciones

---

## 2026-06-05 — Nota en el flujo + recategorización Microsoft

### feat
- El enriquecimiento de Nota (col K) se incorpora como paso 7 del flujo "Organizar Movimientos" (Amazon/Gmail → recibo Gmail → web → blanco)

### fix
- `PAYPAL EUROPE -10,00` (Microsoft 365 Personal) recategorizado de Compras a Suscripciones

---

## 2026-06-05 — Campo Nota en movimientos

### feat
- Columna **K "Nota"** en hoja Movimientos: texto libre por movimiento, visible en tablas de transacciones (tab Categorías y explorador principal)
- `sync_finance_data.py` mapea la cabecera "nota" e incluye `nota` en cada movimiento de `finance_data.json`
- Backfill de notas en *Compras* de los últimos 3 meses, enriquecidas cruzando con Gmail (productos Amazon, recibos) y búsqueda web de tiendas

### fix
- Restaurada la columna E (filtro de positivos para gráficos) tras sobrescritura accidental: valores recompuestos como importe>0 ? importe : 0. Documentado que E–J están en uso y K es la primera columna libre

---

## 2026-06-04 — Flujo "Organizar Movimientos" + KPI pendientes

### feat
- Trigger "Organizar Movimientos" en el chat de Claude ejecuta flujo de 4 fases: PayPal+Gmail, Uber, Amazon, Viajes
- `reviewed_movements.json` registra qué movimientos ya fueron presentados al usuario — persiste entre sesiones
- KPI "Sin analizar por Claude" en tab Resumen: muestra en ámbar con borde si hay pendientes, verde si está al día
- Al iniciar el dashboard se carga `reviewed_movements.json` para el cálculo del KPI
- El KPI incluye el trigger como recordatorio inline

---

## 2026-06-04 — Vista ampliada de Viajes en tab Categorías

### feat
- Al filtrar por "Viajes" en el tab Categorías aparece una sección con desglose por viaje
- Cada viaje muestra: nombre, fechas, total gastado, desglose por subcategoría (Combustible, Peajes, Alojamiento, Transporte, Comida y otros) y lista colapsable de transacciones individuales
- `TRIP_WINDOWS` en `app.js` define los viajes conocidos — actualizar manualmente al añadir nuevos
- `tripSubcategory(concepto)` infiere la subcategoría a partir del concepto del movimiento
- `renderTripBreakdown(data)` renderiza las cards, respeta el filtro de mes activo
- Contenedor `#trip-breakdown` añadido en `index.html`, oculto por defecto

---

## 2026-06-03 — Gasto neto en categorías reembolsables

### feat
- Los ingresos categorizados en Viajes, Club, Combustible, Comer afuera, Salidas o Gastos en conjunto restan al gasto de esa categoría
- El gráfico mensual, el donut, la tabla de categorías y los KPIs muestran gasto neto
- Los ingresos de estas categorías no cuentan como ingreso real en los totales
- `netExpenseByCategory()` centraliza el cálculo en `charts.js`
- `reimbursableCategories` declarado en `state.js` — editable sin tocar lógica

---

## 2026-06-03 — Botón Actualizar

### feat
- Botón "↻ Actualizar" en el header: dispara el workflow `Sync Finance Data` via GitHub Actions API
- Muestra countdown de 90s y recarga la página automáticamente al completarse
- Mensaje de estado inline ("Sincronizando · recargando en Xs") durante la espera
- En caso de error muestra mensaje y resetea el botón a los 6s

---

## 2026-06-02 — Click-to-filter en gráfico de categorías

### feat
- Tab Categorías: click en una barra filtra la tabla de transacciones inferior a esa categoría
- Toggle: click en la misma barra (o en área vacía) limpia el filtro
- Barras no seleccionadas se atenúan (opacidad 0.25) para indicar el filtro activo
- Header del card de transacciones actualizado dinámicamente: muestra categoría activa, nº de movimientos y botón "Ver todas"
- Click en fila de la tabla de resumen por categoría también activa el filtro
- `activeCatBarFilter` se resetea al cambiar de mes o al salir del tab

---

## 2026-06-02

### fix
- Gráfico mensual (Ingresos vs Gastos) fijado a los últimos 12 meses del dataset, sin depender de ningún filtro.
- Eliminadas las pills de periodo (6m / 12m / Todo) del tab Resumen — eran redundantes dado el comportamiento fijo.
- Selector de mes en tab Resumen movido al interior del card «Gastos por categoría» y desconectado del gráfico mensual; solo afecta al donut.
- `filteredData()` en `filters.js` simplificado: ya no aplica `activePeriod` (el gráfico mensual usa directamente `getLast12MonthsData()`).

---

## 2026-06-02

### fix
- `sync_finance_data.py`: corregido bug en `build_inversiones` donde Peerberry y MyInvestor se sobreescribían mutuamente al estar en filas separadas del mismo mes. Ahora se acumula el último valor no-nulo de cada columna (D=Peerberry, E=MyInvestor) de forma independiente por mes.
- Corregido nombre de hoja: `finanzas` → `Inversiones`.

---

## 2026-06-02

### fix
- Corregido nombre de hoja en sync_finance_data.py: `FINANZAS_SHEET = "Inversiones"` → `"finanzas"`. El script intentaba leer una hoja inexistente, causando que inversiones (Peerberry y MyInvestor) no se cargaran en finance_data.json.
## [2026-06-04]
### Eliminado
- Gráfico "Rendimiento mensual por plataforma" (chart-inv-pct) eliminado del tab Inversiones. No aportaba valor práctico; se sustituirá en sesión futura por una visualización más útil.

## [2026-06-02] — Inversiones: datos dinámicos desde el sheet

### Cambio arquitectónico
- Los datos de inversión ya **no están hardcodeados** en `renderInversiones()`
- El workflow diario `sync-finance-data.yml` ahora lee también la hoja `Inversiones` del Finance Tracker
- `finance_data.json` pasa a tener estructura `{ movimientos: [...], inversiones: { capital: [...], rendimiento: [...] } }`
- El frontend detecta automáticamente el formato nuevo vs. el legado (array plano)
- `renderInversiones()` lee de `window.FINANCE_STATE.inversiones`

### Detalles técnicos
- Hoja `Inversiones`: col A = fecha, D = Peerberry capital, E = MyInvestor capital
- Script toma el último registro de cada mes (datos semanales)
- Tabla de rendimiento % detectada por cabecera con "peerberry" + "%"
- Lectura de hoja `finanzas` con fallback graceful si falla
- Resultado verificado: 26 meses de capital, 11 meses de rendimiento %

## [2026-06-02] — Tab Inversiones

### Nuevas funcionalidades
- Nuevo tab **Inversiones** con tres secciones:
  - **4 KPIs**: Capital total, MyInvestor capital, Peerberry capital, Rendimiento acumulado MyInvestor
  - **Gráfico de barras apiladas**: evolución mensual del capital por plataforma (Peerberry + MyInvestor), jul-25 → jun-26
  - **Gráfico de rendimiento %**: barras mensuales de % por plataforma; barras negativas en rojo para MyInvestor, en ámbar tenue para Peerberry

### Fuente de datos
- Datos embebidos en `renderInversiones()` desde la hoja `finanzas` del Finance Tracker (lectura 01/06/2026)
- Col D = Peerberry capital (último registro del mes), Col E = MyInvestor capital
- Peerberry liquidó en diciembre 2025 (capital = 0 desde dic-25)
- El rendimiento acumulado se calcula como producto de (1 + r/100) sobre todos los meses con datos de %

## [2026-06-02]

### Gráfico Guille
- El gráfico de barras/línea del tab Guille ahora muestra solo los últimos 12 meses disponibles en los datos
- El saldo acumulado (línea) sigue calculándose desde el origen completo para que el valor sea correcto, pero solo se visualizan los últimos 12 puntos
- El título del card se actualizó para reflejar el filtro

### Mobile responsive
- Header: padding lateral reducido a 24px (desktop) / 14px (mobile); altura 52px
- Tabs: `width:100%` con `flex:1` en cada tab — ocupan todo el ancho en cualquier pantalla
- `.filter-row`: `flex-wrap:wrap` para evitar overflow en pantallas estrechas
- `select`: `flex:1; min-width:0; max-width:220px` — se adapta al espacio disponible
- `.card`: padding reducido a `14px 12px` en mobile
- `.chart-wrap-xtall`: reducido de 420px a 340px (desktop) y 260px (mobile)
- `.chart-wrap-tall`: 240px en mobile; `.chart-wrap`: 200px en mobile
- Tablas: font-size 12px, padding celdas `8px 8px` en mobile
- KPIs Guille: `font-size: clamp(16px, 4vw, 22px)`
- `.cat-badge`: `font-size:11px; white-space:nowrap`
- Media query `@media(max-width:380px)`: oculta header-meta, reduce font de tabs a 11px

# Changelog

## 2026-06-02 (mejora visual gráfico Guille)
- feat: Gráfico Guille — eje Y dual: barras en eje izquierdo (escala depósitos/gastos ~300–2000€), línea de saldo en eje derecho (escala acumulada ~-2700 a +11000€). Ambos ejes formateados en EUR.
- feat: Área rellena bajo la línea de saldo acumulado (fill: true, rgba azul suave).
- feat: Puntos de la línea con borde azul y fondo blanco para mejor legibilidad sobre las barras.
- feat: Tooltip unificado (mode: index) — muestra Depositado, Gastado y Saldo acumulado al pasar por cualquier mes.
- feat: Tooltip con fondo blanco y borde sutil, consistente con el design system.
- feat: Bordes redondeados en barras (borderRadius: 3).
- feat: Grid del eje X oculto; grid del eje Y izquierdo con color suave rgba(0,0,0,0.05).
- feat: Nueva clase CSS `.chart-wrap-xtall` (420px) aplicada al gráfico de Guille para dar espacio a 18 meses.

## 2026-06-02 (auditoría completa)
- fix: renderMonthly usaba getLast12MonthsData() ignorando filtros activos. Ahora consume filteredData().
- fix: formatEUR duplicado en app.js eliminado. Fuente única en charts.js.
- fix: Pill "Todo" llamaba setPeriod(24) en lugar de setPeriod(999).
- fix: Header #last-updated nunca se rellenaba. Ahora muestra fecha del movimiento más reciente.
- feat: KPIs de Resumen con font-size:22px, font-weight:600 y color semántico.
- feat: Nuevo KPI "Tasa de ahorro" (balance / ingresos %).
- feat: Eje Y del gráfico mensual formateado en EUR.
- feat: Media query KPI grid mobile: 4 columnas → 2 columnas en ≤640px.
- feat: Filtro por categoría en tab Transacciones.
- feat: Tabla resumen por categoría en tab Categorías (cat / nº movimientos / total / %).

## 2026-06-02
- fix: index.html no cargaba js/app.js — switchTab() indefinida en Safari.
- feat: tab Categorías — barras horizontales, selector mes, tabla resumen, lista transacciones.
- feat: tab Guille — chart mixto inicial.

## 2026-06-01
- Created technical memory system. Added PROJECT_MEMORY.md.
- fix: renderDonut() añadido a charts.js.
- feat: Guille tab — KPIs, gráfico barras, línea acumulada, tabla filtrable.

