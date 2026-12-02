---
name: organizar-movimientos
description: Usar SIEMPRE que Matias pida "organizar movimientos", "revisar movimientos pendientes", "qué falta categorizar", o cualquier variante sobre el flujo de revisión de movimientos del Finance Dashboard (repo Matias1661/finance-dashboard). Este skill fuerza el orden completo de fases (PayPal, Uber, Amazon, Viajes, residual) y NO debe saltearse ninguna, en particular el cruce contra TRIP_WINDOWS de js/app.js, que es fácil de olvidar porque no vive en ningún doc central del repo.
---

# Organizar Movimientos — Finance Dashboard

Flujo de revisión periódica de movimientos bancarios sin categorizar o sin confirmar,
del repo `Matias1661/finance-dashboard`. Repo es fuente de verdad (`docs/PROJECT_MEMORY.md`,
`DECISIONS.md`, `CHANGELOG.md`, `ROADMAP.md`) — leer eso primero si hay dudas de arquitectura
antes de asumir nada del historial de chat.

## Antes de empezar

1. Obtener el token de GitHub de la página Finance Tracker de Notion indicada en las
   preferencias de Matias (`notion-fetch`). Usarlo sin repetirlo en texto plano y sin
   guardarlo en memoria; no borrarlo de Notion, lo borra Matias cuando deja de usarlo.
2. Leer `docs/PROJECT_MEMORY.md` del repo (vía API autenticada de GitHub, nunca
   `raw.githubusercontent.com` si luego vas a editar — cache puede estar desactualizado).
3. Disparar el workflow `sync-finance-data` (ID 286832931:
   `POST /repos/Matias1661/finance-dashboard/actions/workflows/286832931/dispatches` con
   `{"ref":"main"}`) y esperar a que la ejecución quede en `status: completed` con
   `conclusion: success`. Paso obligatorio en cada ejecución (DECISIONS 2026-09-07):
   `find_pending.py` lee `finance_data.json`, que es un snapshot, y sin sync no refleja las
   correcciones manuales hechas en Notion desde el último sync.
4. Correr `scripts/find_pending.py` (bundled en este skill) para obtener el listado de
   movimientos pendientes YA cruzado contra viajes. No arrastres una lista hecha a mano en
   una sesión anterior — el repo puede haber cambiado.

```bash
python3 scripts/find_pending.py --github-token TOKEN
# o export GITHUB_TOKEN=... antes de correrlo (solo lectura, no hace falta para repos públicos)
```

Esto genera `pending_movements.json` y una tabla en consola con una columna `Viaje` que
indica si el movimiento cae dentro de una ventana de `TRIP_WINDOWS` (con el buffer de 3 días
que usa el propio dashboard para cargos de tarjeta demorados). **Esta es la fase que se había
olvidado antes** — el script la hace obligatoria porque no depende de la memoria de la sesión.

5. Revisar el bloque "EXTRACTOS DE TARJETA FALTANTES" que el script imprime al inicio. Si
   aparece alguna tarjeta, avisar a Matias antes de empezar las fases: qué extracto falta
   (tarjeta, mes y periodo), que lo suba a la carpeta "Tarjetas de crédito" de Drive y que
   corra "Organizar tarjetas de crédito". La regla es la misma que el KPI "Estado extractos"
   del dashboard: próximo cierre de periodo (mismo día del mes siguiente al último
   `periodo_fin`) + 3 días. Si además hay un cargo de la tarjeta en Movimientos posterior al
   último `fecha_cargo` cargado, el script lo muestra como confirmación. Ver DECISIONS.md
   2026-12-02.

## Fases del flujo (en este orden)

1. **PayPal** — cruzar contra Gmail si hay movimientos con concepto PAYPAL.
2. **Uber** — distinguir Uber Rides vs Uber Eats vía Gmail si hace falta.
3. **Amazon** — Gmail + reglas automáticas (ver abajo), distinguir compras de reembolsos.
4. **Viajes** — cualquier movimiento cuya fecha caiga dentro de una ventana de
   `TRIP_WINDOWS` (columna `Viaje` del script) es candidato a categoría "Viajes". OJO:
   la ventana solo indica coincidencia de fecha, no causalidad — hay gastos recurrentes
   (cuotas, financiaciones) que caen ahí por casualidad del ciclo de tarjeta. Confirmar
   con el usuario cuáles son realmente del viaje antes de escribir en Notion.
   - Cruzar con Google Calendar las fechas reales del viaje (hora de salida y de vuelta).
     Si hay un viaje en el calendario que no está en `TRIP_WINDOWS`, proponer agregarlo a
     `js/app.js` con un `name` distinto de los existentes (`renderTripBreakdown()` agrupa
     por `name`). Ver DECISIONS 2026-10-12.
   - Verificar la geografía del comercio (nombre + ubicación conocida) antes de pasar un
     movimiento a "Viajes". Las cadenas con locales en el destino y cerca de casa
     (McDonald's, Café&Té, farmacias, supermercados, gasolineras) son la fuente más común
     de falsos positivos por caer dentro del buffer.
   - Comida y gastos durante el viaje van a "Viajes", no a "Comer afuera" (DECISIONS
     2026-08-25). Excepción: SERVIMATIC queda siempre en "Comer afuera".
5. **Residual** — el resto de los movimientos pendientes, uno por uno o en bloque si ya
   tienen categoría/nota razonable.

## Reglas automáticas de categorización (sin verificar por Gmail)

- `AMAZON.ES` o `WWW.AMAZON` a ±9.99€: NO es regla automática. Kindle Unlimited está
  cancelado desde julio 2026 y los ebooks Kindle a 9.99€ son habituales (ej. "No Hero",
  07/10/2026). Verificar siempre en Gmail (`digital-no-reply@amazon.es`). Ebook →
  Compras, nota "Libro Kindle '<título>'". Ver DECISIONS.md 2026-10-07.
- `APPLE.COM/BILL`: -22€ Claude Pro, -3.49€ Hevy Pro, -2.99€ iCloud+, -29.99€ LinkedIn
  Premium Career (revisar periódicamente por cambios de precio).
- Pares de cargo/reembolso idénticos el mismo día o días cercanos (mismo concepto, mismo
  monto con signo opuesto) → probable cargo duplicado. Confirmar con el usuario cuál de
  los cargos negativos es la compra real antes de anotar "duplicado, reembolsado".

## Categorías siempre excluidas de "pendiente" (salvo flag forzado)

`Guille`, `Inversion`, `Talho Argentino`, `Suscripciones` — excepto si el concepto matchea
`PAYPAL`, `UBR`, `UBER `, `AMAZON`, `AMZN`, `WWW.AMAZON`, que se flaggean siempre.

## Escritura (solo tras confirmación del usuario)

1. **Notion**: `notion-query-data-sources` (SQL) sobre el data source de Movimientos
   (`367d58ce-928b-4e31-832d-07707f876365`) para localizar la página exacta por
   Fecha + Concepto + Monto. Si hay duplicados de esa clave (mismo concepto/monto/fecha),
   preguntar antes de escribir — no asumir cuál es cuál.
   `notion-update-page` con `command: update_properties` para Categoria y/o Nota.
   Esperar ~8 segundos entre llamadas sucesivas (rate limit de Notion).
2. **`reviewed_movements.json`** (GitHub): agregar la clave `fecha|concepto|monto` (monto
   como float) de CADA movimiento presentado, haya cambiado o no su categoría/nota.
   Usa el token de GitHub obtenido en "Antes de empezar" (página de Notion; nunca se
   guarda en memoria ni se repite en texto plano). Patrón: GET fresco del SHA → editar en memoria
   → PUT con ese SHA (nunca reusar un SHA de antes en la sesión).

## Al terminar

Si el flujo generó una decisión de categorización nueva y no obvia (ej. una regla automática
que no coincidía exactamente, un patrón de duplicado nuevo), registrarla en `docs/DECISIONS.md`
para que quede disponible para la próxima sesión, no solo en este skill.
