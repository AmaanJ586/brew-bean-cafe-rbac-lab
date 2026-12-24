# Brew & Bean Cafe – Roles & Permissions Map (Task 1)

All testing runs strictly in an isolated local lab (`127.0.0.1:5000`) using synthetic sample data.

| Role | Scope | Read | Create | Update | Delete |
| --- | --- | --- | --- | --- | --- |
| `owner` | All 3 branches | Branches, menu, all orders, staff roster, audit logs | Branches, menu items, staff accounts | Menu pricing/availability, role assignments, order status | Menu items, deactivated staff accounts |
| `branch_manager` | Assigned branch | Own branch menu, orders, staff schedules | Own branch shifts/notes, local promos | Own branch order status, item availability | Cancel unstarted own-branch orders |
| `barista` | Assigned branch | Menu, own branch order queue | Walk-in/counter order tickets | Order status (`queued` → `preparing` → `ready`) | None |
| `customer` | Own account | Menu, own order history/status | Own orders | Own profile details (non-role fields) | Cancel own `queued` order only |