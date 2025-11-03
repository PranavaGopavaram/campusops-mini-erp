# API Contract (Draft)

## Health
GET /health → { status: "ok", service: "CampusOps Mini ERP" }  :contentReference[oaicite:14]{index=14}

## Tickets
POST /tickets/
- Body: { asset_id, description, created_by_user_id, cost_estimate }
- Returns: Ticket object (id, status="Open", priority="Low", opened_at, …)  :contentReference[oaicite:15]{index=15}

GET /tickets/?status=Open
- Returns: [Ticket, …] (filter optional)  :contentReference[oaicite:16]{index=16}

## Dashboard Metrics
GET /dashboard/metrics
- Initially: stub { open_tickets, critical_tickets, avg_close_time_hours }  :contentReference[oaicite:17]{index=17}
- Later (Phase 3): real KPI outputs matching KPI_Spec.md.
