# Parcel Desk architecture

An invented delivery planning service.

## Public zone (Untrusted)

- Dispatch Clerk: books deliveries through a web form.

## Edge zone (Semi-Trusted)

- Intake API: accepts booking requests over HTTPS.
- Partner Gateway: exchanges booking updates with carriers.

## Reasoning zone (Trusted)

- Planning Agent: plans delivery routes from an agent memory of past runs.
- Routing Agent: assigns each planned route to a depot.
- Rule Catalog: holds the delivery rules.
  - Kind: data store

## Reporting zone (Trusted)

- Report Builder: compiles the daily delivery report.
- Chart Renderer: draws the charts of the daily report.

## Data zone (Trusted)

- Ledger Store: keeps the delivery ledger.
- Search Index: answers lookups over past deliveries.
- Tile Store: holds the map tiles.
- Map Service: looks up distances between depots.
- Cache Proxy: caches recent distance lookups.

## Operations zone (Trusted)

- Queue Worker: runs the queued background jobs.
- Status Board: shows the state of each delivery.
- Notice Sender: sends arrival notices to customers.
- Legacy Exporter: writes a nightly export file.

## Data flows

```mermaid
flowchart LR
  dc[Dispatch Clerk]
  ia[Intake API]
  pg[Partner Gateway]
  pa[Planning Agent]
  ra[Routing Agent]
  rc[Rule Catalog]
  rb[Report Builder]
  cr[Chart Renderer]
  ls[Ledger Store]
  si[Search Index]
  ts[Tile Store]
  ms[Map Service]
  cp[Cache Proxy]
  qw[Queue Worker]
  sb[Status Board]
  ns[Notice Sender]
  le[Legacy Exporter]
  dc --> ia
  ia --> pa
  pa --> ra
  rc --> pa
  pg --> ra
  ls --> rb
  rb --> cr
  si --> rb
  ms --> si
  ms --> cp
  qw --> ts
  qw --> sb
  sb --> ns
```

## Controls

- Request signatures are verified by the Intake API.
- Delivery records are encrypted in the Ledger Store.
