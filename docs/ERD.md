# ERD: Entities & Relationships (Phase 1)

## Entities (from guide)
### assets
- id (PK)
- name, type
- location
- status ('In Use','In Maintenance','Retired')
- criticality ('High','Medium','Low') :contentReference[oaicite:4]{index=4}

### users
- id (PK)
- username
- role ('staff','admin','approver') :contentReference[oaicite:5]{index=5}

### tickets
- id (PK)
- asset_id (FK → assets.id)
- created_by_user_id (FK → users.id)
- description, cost_estimate
- status ('Open','In Progress','Pending Approval','Resolved')
- priority ('Low','Medium','High','Critical')
- opened_at, closed_at
- assigned_to (FK → users.id) :contentReference[oaicite:6]{index=6}

### approvals
- id (PK)
- ticket_id (FK → tickets.id)
- approver_user_id (FK → users.id)
- status ('Pending','Approved','Rejected')
- decision_time, notes :contentReference[oaicite:7]{index=7}

## Relationships
- users (1) ──< tickets (created_by_user_id)
- users (1) ──< tickets (assigned_to)
- assets (1) ──< tickets
- tickets (1) ──< approvals
