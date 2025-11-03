# Sample Data Plan

## users
- alice (staff)
- bob (admin)
- dora (approver)

## assets
- "Core Router" (Router, Data Center, In Use, High)
- "Lab Laptop 3" (Laptop, Lab 3, In Use, Medium)

## tickets (examples)
- T1: asset=Core Router, created_by=alice, status=Open, priority=Low, opened_at=now-50h, cost_estimate=250
- T2: asset=Lab Laptop 3, created_by=alice, status=Pending Approval, priority=High, opened_at=now-5h, cost_estimate=300

## approvals
- For T2: approver=dora, status=Pending
