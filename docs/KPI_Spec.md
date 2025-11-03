
1) MTTR (Mean Time To Resolve)  
- Definition: average of (closed_at - opened_at) across **Resolved** tickets. Primary SLA metric. :contentReference[oaicite:9]{index=9}
- Output fields: { metric: "mttr_hours", value: number }

2) Open High-Priority Tickets  
- Definition: count of tickets with status = 'Open' and priority in ('High','Critical'). :contentReference[oaicite:10]{index=10}
- Output fields: { metric: "open_high_priority", value: integer }

3) Most Problematic Asset / Location  
- Definition: ranking by number of linked tickets, top N. :contentReference[oaicite:11]{index=11}
- Output fields: 
  - assets_top: [{ asset_id, asset_name, ticket_count }]
  - locations_top: [{ location, ticket_count }]