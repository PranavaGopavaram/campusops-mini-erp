# CampusOps Mini ERP

## Overview
SAP-inspired ITSM mini-ERP modeling assets, tickets, approvals, and SLA KPIs. (FastAPI, SQLite, OpenUI5.)

## ✅ COMPLETED - Phase 2 Backend Development

### PRIORITY 1 - Data Foundation ✅
- **Database Setup**: Moved database logic from `main.py` to `backend/database.py` for better organization
- **Enhanced Schema**: Extended database tables with additional fields:
  - Users: email, full_name, department, created_at
  - Assets: purchase_date, warranty_expiry, serial_number, created_at
  - Tickets: resolution_notes, created_at
  - Approvals: created_at
- **Sample Data Seeding**: Implemented comprehensive seeding with realistic test data:
  - 5 users (staff, admin, approver roles)
  - 10 assets (various types, locations, criticality levels)
  - 15 tickets (various statuses and priorities)
  - 8 approval records
- **Seed Endpoint**: Added `/seed-data` POST endpoint for easy data initialization

### PRIORITY 2 - Complete CRUD APIs ✅
- **Users API**: Full CRUD implementation
- **Assets API**: Full CRUD implementation with filtering
- **Approvals API**: Full CRUD implementation with decision workflow

### PRIORITY 3 - Real KPI Implementation ✅
Replaced stub dashboard metrics with actual calculations:
- **MTTR (Mean Time To Resolve)**: Calculates average resolution time in hours
- **Open High-Priority Tickets**: Real-time count of critical/high priority open tickets
- **Most Problematic Assets/Locations**: Top 5 by ticket count

### PRIORITY 4 - Enhanced Ticket Operations ✅
- **Advanced Filtering**: Multiple criteria filtering (status, priority, assigned_to)
- **Ticket Updates**: Status, priority, assignment changes
- **Ticket Close Endpoint**: Convenient closing with resolution notes

## 🚀 Quick Start
1. **Start the server**:
   ```bash
   ./run_server.sh
   ```
   Or manually:
   ```bash
   cd backend && pip install -r requirements.txt
   python -c "import uvicorn; import sys; sys.path.append('backend'); from main import app; uvicorn.run(app, host='0.0.0.0', port=8001)"
   ```

2. **Initialize with sample data**:
   ```bash
   curl -X POST http://localhost:8001/seed-data
   ```

3. **Access API Documentation**: http://localhost:8001/docs

4. **Run comprehensive tests**:
   ```bash
   python test_api.py
   ```

## 📊 API Endpoints Summary
**Total: 21 production-ready API endpoints**
- Health & Utilities: 2 endpoints
- Tickets: 6 endpoints (CRUD + filtering + close)
- Users: 4 endpoints (CRUD)
- Assets: 5 endpoints (CRUD + delete)
- Approvals: 4 endpoints (CRUD + decisions)
- Dashboard: 1 endpoint (real KPI metrics)

## Phases
- ✅ Phase 1: Modeling & planning — roles, ERD, KPIs
- ✅ Phase 2: Backend API (FastAPI + SQLite) — **COMPLETED**
- Phase 3: Automation (SLA escalation, approval trigger, KPI calc)
- Phase 4: Fiori-style dashboard (OpenUI5)
- Phase 5: Packaging & storytelling (README polish, screenshots, pitch)
