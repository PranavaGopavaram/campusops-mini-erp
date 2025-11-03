# Roles & Permissions (Authoritative)

## Roles (from project guide)
- Student/Staff (Basic User): create a Ticket; view **own** tickets only.
- IT Admin (SystemOperator): view **all** Tickets; update statuses; assign; manage Assets; close tickets.
- Dept Head (Approver): view **Pending Approval** items; set Approved/Rejected. :contentReference[oaicite:2]{index=2}

## Permission Matrix
| Action                              | Staff | Admin | Approver |
|-------------------------------------|:-----:|:-----:|:--------:|
| Ticket: Create                      |  ✅   |  ✅   |    ❌    |
| Ticket: View own                    |  ✅   |  ✅   |    ✅    |
| Ticket: View all                    |  ❌   |  ✅   |    ✅*   |
| Ticket: Update status               |  ❌   |  ✅   |    ❌    |
| Ticket: Assign                      |  ❌   |  ✅   |    ❌    |
| Ticket: Close                       |  ❌   |  ✅   |    ❌    |
| Asset: Create/Update                |  ❌   |  ✅   |    ❌    |
| Approvals: View “Pending Approval”  |  ❌   |  ✅   |    ✅    |
| Approvals: Decide (Approve/Reject)  |  ❌   |  ❌   |    ✅    |

\* Approver can see tickets at least in the context of approvals; broaden if needed.
