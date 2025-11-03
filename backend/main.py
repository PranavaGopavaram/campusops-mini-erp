# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import datetime
import uvicorn
from database import get_db_connection, create_tables, seed_sample_data, init_database

app = FastAPI(title="CampusOps Mini ERP API")

# --- Pydantic Models ---
class TicketCreate(BaseModel):
    asset_id: int
    description: str
    created_by_user_id: int
    cost_estimate: float = 0.0

class Ticket(TicketCreate):
    id: int
    status: str = "Open"
    priority: str = "Low"
    opened_at: str
    closed_at: str | None = None

class UserCreate(BaseModel):
    username: str
    role: str
    email: str | None = None
    full_name: str | None = None
    department: str | None = None

class User(UserCreate):
    id: int
    created_at: str | None = None

class AssetCreate(BaseModel):
    name: str
    type: str
    location: str
    status: str = "In Use"
    criticality: str = "Medium"
    purchase_date: str | None = None
    warranty_expiry: str | None = None
    serial_number: str | None = None

class Asset(AssetCreate):
    id: int
    created_at: str | None = None

class ApprovalCreate(BaseModel):
    ticket_id: int
    approver_user_id: int
    notes: str | None = None

class Approval(ApprovalCreate):
    id: int
    status: str = "Pending"
    decision_time: str | None = None
    created_at: str | None = None

class TicketUpdate(BaseModel):
    status: str | None = None
    priority: str | None = None
    assigned_to: int | None = None
    resolution_notes: str | None = None

class ApprovalDecision(BaseModel):
    status: str  # "Approved" or "Rejected"
    notes: str | None = None

# Initialize DB on startup
create_tables()

# --- API Endpoints ---
@app.get("/health")
def health_check():
    return {"status": "ok", "service": "CampusOps Mini ERP"}

@app.post("/seed-data")
def seed_data():
    """Seed database with sample data"""
    try:
        result = seed_sample_data()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to seed data: {str(e)}")

# TICKETS ENDPOINTS
@app.post("/tickets/", response_model=Ticket)
def create_ticket(ticket: TicketCreate):
    conn = get_db_connection()
    c = conn.cursor()
    now = datetime.datetime.now().isoformat()

    try:
        c.execute("""
          INSERT INTO tickets (asset_id, description, status, priority, opened_at, cost_estimate, created_by_user_id)
          VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (ticket.asset_id, ticket.description, "Open", "Low", now, ticket.cost_estimate, ticket.created_by_user_id))

        conn.commit()
        new_id = c.lastrowid
        row = c.execute("SELECT * FROM tickets WHERE id = ?", (new_id,)).fetchone()
        conn.close()

        if not row:
            raise HTTPException(status_code=500, detail="Failed to retrieve new ticket.")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/tickets/", response_model=list[Ticket])
def list_tickets(status: str | None = None, priority: str | None = None, assigned_to: int | None = None):
    conn = get_db_connection()
    query = "SELECT * FROM tickets"
    params = []
    conditions = []
    
    if status:
        conditions.append("status = ?")
        params.append(status)
    if priority:
        conditions.append("priority = ?")
        params.append(priority)
    if assigned_to:
        conditions.append("assigned_to = ?")
        params.append(assigned_to)
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    
    query += " ORDER BY opened_at DESC"
    
    try:
        rows = [dict(r) for r in conn.execute(query, params).fetchall()]
        conn.close()
        return rows
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: int):
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/tickets/{ticket_id}", response_model=Ticket)
def update_ticket(ticket_id: int, updates: TicketUpdate):
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        # Check if ticket exists
        row = c.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Build update query
        update_fields = []
        params = []
        
        if updates.status is not None:
            update_fields.append("status = ?")
            params.append(updates.status)
            # If closing ticket, set closed_at
            if updates.status.lower() in ["resolved", "closed"]:
                update_fields.append("closed_at = ?")
                params.append(datetime.datetime.now().isoformat())
        
        if updates.priority is not None:
            update_fields.append("priority = ?")
            params.append(updates.priority)
        
        if updates.assigned_to is not None:
            update_fields.append("assigned_to = ?")
            params.append(updates.assigned_to)
        
        if updates.resolution_notes is not None:
            update_fields.append("resolution_notes = ?")
            params.append(updates.resolution_notes)
        
        if not update_fields:
            conn.close()
            raise HTTPException(status_code=400, detail="No fields to update")
        
        # Execute update
        params.append(ticket_id)
        query = f"UPDATE tickets SET {', '.join(update_fields)} WHERE id = ?"
        c.execute(query, params)
        conn.commit()
        
        # Return updated ticket
        row = c.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        conn.close()
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/tickets/{ticket_id}/close", response_model=Ticket)
def close_ticket(ticket_id: int, resolution_notes: str | None = None):
    """Close a ticket with optional resolution notes"""
    return update_ticket(ticket_id, TicketUpdate(
        status="Resolved", 
        resolution_notes=resolution_notes
    ))

# USERS ENDPOINTS
@app.post("/users/", response_model=User)
def create_user(user: UserCreate):
    conn = get_db_connection()
    c = conn.cursor()
    now = datetime.datetime.now().isoformat()
    
    try:
        c.execute("""
            INSERT INTO users (username, role, email, full_name, department, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user.username, user.role, user.email, user.full_name, user.department, now))
        
        conn.commit()
        new_id = c.lastrowid
        row = c.execute("SELECT * FROM users WHERE id = ?", (new_id,)).fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=500, detail="Failed to retrieve new user.")
        return dict(row)
    except Exception as e:
        conn.close()
        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(status_code=400, detail="Username already exists")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/users/", response_model=list[User])
def list_users(role: str | None = None):
    conn = get_db_connection()
    query = "SELECT * FROM users"
    params = []
    
    if role:
        query += " WHERE role = ?"
        params.append(role)
    
    query += " ORDER BY username"
    
    try:
        rows = [dict(r) for r in conn.execute(query, params).fetchall()]
        conn.close()
        return rows
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="User not found")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/users/{user_id}", response_model=User)
def update_user(user_id: int, user: UserCreate):
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        # Check if user exists
        row = c.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        # Update user
        c.execute("""
            UPDATE users SET username = ?, role = ?, email = ?, full_name = ?, department = ?
            WHERE id = ?
        """, (user.username, user.role, user.email, user.full_name, user.department, user_id))
        
        conn.commit()
        
        # Return updated user
        row = c.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        return dict(row)
    except Exception as e:
        conn.close()
        if "UNIQUE constraint failed" in str(e):
            raise HTTPException(status_code=400, detail="Username already exists")
        raise HTTPException(status_code=400, detail=str(e))

# ASSETS ENDPOINTS
@app.post("/assets/", response_model=Asset)
def create_asset(asset: AssetCreate):
    conn = get_db_connection()
    c = conn.cursor()
    now = datetime.datetime.now().isoformat()
    
    try:
        c.execute("""
            INSERT INTO assets (name, type, location, status, criticality, purchase_date, warranty_expiry, serial_number, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (asset.name, asset.type, asset.location, asset.status, asset.criticality, 
              asset.purchase_date, asset.warranty_expiry, asset.serial_number, now))
        
        conn.commit()
        new_id = c.lastrowid
        row = c.execute("SELECT * FROM assets WHERE id = ?", (new_id,)).fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=500, detail="Failed to retrieve new asset.")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/assets/", response_model=list[Asset])
def list_assets(type: str | None = None, location: str | None = None, status: str | None = None, criticality: str | None = None):
    conn = get_db_connection()
    query = "SELECT * FROM assets"
    params = []
    conditions = []
    
    if type:
        conditions.append("type = ?")
        params.append(type)
    if location:
        conditions.append("location = ?")
        params.append(location)
    if status:
        conditions.append("status = ?")
        params.append(status)
    if criticality:
        conditions.append("criticality = ?")
        params.append(criticality)
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    
    query += " ORDER BY name"
    
    try:
        rows = [dict(r) for r in conn.execute(query, params).fetchall()]
        conn.close()
        return rows
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/assets/{asset_id}", response_model=Asset)
def get_asset(asset_id: int):
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Asset not found")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/assets/{asset_id}", response_model=Asset)
def update_asset(asset_id: int, asset: AssetCreate):
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        # Check if asset exists
        row = c.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Asset not found")
        
        # Update asset
        c.execute("""
            UPDATE assets SET name = ?, type = ?, location = ?, status = ?, criticality = ?, 
                            purchase_date = ?, warranty_expiry = ?, serial_number = ?
            WHERE id = ?
        """, (asset.name, asset.type, asset.location, asset.status, asset.criticality,
              asset.purchase_date, asset.warranty_expiry, asset.serial_number, asset_id))
        
        conn.commit()
        
        # Return updated asset
        row = c.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
        conn.close()
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/assets/{asset_id}")
def delete_asset(asset_id: int):
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        # Check if asset exists
        row = c.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Asset not found")
        
        # Check for dependent tickets
        tickets = c.execute("SELECT COUNT(*) as count FROM tickets WHERE asset_id = ?", (asset_id,)).fetchone()
        if tickets['count'] > 0:
            conn.close()
            raise HTTPException(status_code=400, detail="Cannot delete asset with existing tickets")
        
        # Delete asset
        c.execute("DELETE FROM assets WHERE id = ?", (asset_id,))
        conn.commit()
        conn.close()
        
        return {"message": "Asset deleted successfully"}
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

# APPROVALS ENDPOINTS
@app.post("/approvals/", response_model=Approval)
def create_approval(approval: ApprovalCreate):
    conn = get_db_connection()
    c = conn.cursor()
    now = datetime.datetime.now().isoformat()
    
    try:
        c.execute("""
            INSERT INTO approvals (ticket_id, approver_user_id, status, notes, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (approval.ticket_id, approval.approver_user_id, "Pending", approval.notes, now))
        
        conn.commit()
        new_id = c.lastrowid
        row = c.execute("SELECT * FROM approvals WHERE id = ?", (new_id,)).fetchone()
        conn.close()
        
        if not row:
            raise HTTPException(status_code=500, detail="Failed to retrieve new approval.")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/approvals/", response_model=list[Approval])
def list_approvals(status: str | None = None, approver_user_id: int | None = None):
    conn = get_db_connection()
    query = "SELECT * FROM approvals"
    params = []
    conditions = []
    
    if status:
        conditions.append("status = ?")
        params.append(status)
    if approver_user_id:
        conditions.append("approver_user_id = ?")
        params.append(approver_user_id)
    
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    
    query += " ORDER BY created_at DESC"
    
    try:
        rows = [dict(r) for r in conn.execute(query, params).fetchall()]
        conn.close()
        return rows
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/approvals/{approval_id}", response_model=Approval)
def get_approval(approval_id: int):
    conn = get_db_connection()
    try:
        row = conn.execute("SELECT * FROM approvals WHERE id = ?", (approval_id,)).fetchone()
        conn.close()
        if not row:
            raise HTTPException(status_code=404, detail="Approval not found")
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/approvals/{approval_id}", response_model=Approval)
def update_approval_decision(approval_id: int, decision: ApprovalDecision):
    conn = get_db_connection()
    c = conn.cursor()
    
    try:
        # Check if approval exists
        row = c.execute("SELECT * FROM approvals WHERE id = ?", (approval_id,)).fetchone()
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Approval not found")
        
        if row['status'] != 'Pending':
            conn.close()
            raise HTTPException(status_code=400, detail="Approval already processed")
        
        # Update approval
        now = datetime.datetime.now().isoformat()
        c.execute("""
            UPDATE approvals SET status = ?, decision_time = ?, notes = ?
            WHERE id = ?
        """, (decision.status, now, decision.notes, approval_id))
        
        conn.commit()
        
        # Return updated approval
        row = c.execute("SELECT * FROM approvals WHERE id = ?", (approval_id,)).fetchone()
        conn.close()
        return dict(row)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

def calculate_mttr_hours():
    """Calculate Mean Time To Resolve in hours"""
    conn = get_db_connection()
    try:
        # Get resolved tickets with both opened_at and closed_at
        rows = conn.execute("""
            SELECT opened_at, closed_at 
            FROM tickets 
            WHERE status = 'Resolved' AND closed_at IS NOT NULL
        """).fetchall()
        
        if not rows:
            return 0.0
        
        total_hours = 0.0
        count = 0
        
        for row in rows:
            try:
                opened = datetime.datetime.fromisoformat(row['opened_at'])
                closed = datetime.datetime.fromisoformat(row['closed_at'])
                diff = closed - opened
                hours = diff.total_seconds() / 3600  # Convert to hours
                total_hours += hours
                count += 1
            except ValueError:
                continue  # Skip invalid datetime formats
        
        conn.close()
        return round(total_hours / count, 1) if count > 0 else 0.0
    except Exception as e:
        conn.close()
        return 0.0

def get_open_high_priority_count():
    """Get count of open high priority tickets"""
    conn = get_db_connection()
    try:
        row = conn.execute("""
            SELECT COUNT(*) as count 
            FROM tickets 
            WHERE status = 'Open' AND priority IN ('High', 'Critical')
        """).fetchone()
        conn.close()
        return row['count'] if row else 0
    except Exception:
        return 0

def get_most_problematic_assets(limit: int = 5):
    """Get assets with most tickets"""
    conn = get_db_connection()
    try:
        rows = conn.execute("""
            SELECT a.id as asset_id, a.name as asset_name, COUNT(t.id) as ticket_count
            FROM assets a
            LEFT JOIN tickets t ON a.id = t.asset_id
            GROUP BY a.id, a.name
            ORDER BY ticket_count DESC
            LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception:
        return []

def get_most_problematic_locations(limit: int = 5):
    """Get locations with most tickets"""
    conn = get_db_connection()
    try:
        rows = conn.execute("""
            SELECT a.location, COUNT(t.id) as ticket_count
            FROM assets a
            LEFT JOIN tickets t ON a.id = t.asset_id
            GROUP BY a.location
            ORDER BY ticket_count DESC
            LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception:
        return []

@app.get("/dashboard/metrics")
def get_dashboard_metrics():
    """Get real KPI dashboard metrics"""
    try:
        mttr = calculate_mttr_hours()
        open_high_priority = get_open_high_priority_count()
        assets_top = get_most_problematic_assets()
        locations_top = get_most_problematic_locations()
        
        return {
            "mttr_hours": mttr,
            "open_high_priority": open_high_priority,
            "assets_top": assets_top,
            "locations_top": locations_top
        }
    except Exception as e:
        # Fallback to stub data if calculation fails
        return {
            "mttr_hours": 0.0,
            "open_high_priority": 0,
            "assets_top": [],
            "locations_top": []
        }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)