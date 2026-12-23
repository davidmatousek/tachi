# Parcel Desk architecture

An invented delivery planning service.

## Public zone (Untrusted)

- Dispatch Clerk: books deliveries through a web form.

## Edge zone (Semi-Trusted)

- Intake API: accepts booking requests over HTTPS.
- Partner Gateway: exchanges booking updates with carriers.

## Reasoning zone (Trusted)

- Planning Agent: plans delivery routes from the current request alone.
- Routing Agent: assigns each planned route to a depot.
- Rule Catalog: holds the delivery rules.
  - Kind: process

## Reporting zone (Semi-Trusted)

- Report Builder: compiles the daily delivery report.
- Chart Renderer: draws the charts of the daily report.

## Data zone (Trusted)

- Ledger Store: keeps the delivery ledger.
- Search Index: answers lookups over past deliveries.
- Tile Store: holds the map tiles.
- Map Service: looks up distances between depots.

## Operations zone (Trusted)

- Queue Worker: runs the queued background jobs.
- Status Board: shows the state of each delivery.
- Alert Dispatcher: sends arrival notices to customers.
- Batch Archiver: packs old records into archive files.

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
  qw[Queue Worker]
  sb[Status Board]
  ns[Alert Dispatcher]
  ba[Batch Archiver]
  dc --> ia
  ia --> pa
  pa --> ra
  rc --> pa
  pg --> ra
  ls --> rb
  rb --> cr
  si --> rb
  ms --> si
  qw --> sb
  sb --> ns
  ra --> ls
```

## Controls

- Delivery records are encrypted in the Ledger Store.
- Rate limits are enforced on the Partner Gateway.
- All services write their logs to one central sink.
