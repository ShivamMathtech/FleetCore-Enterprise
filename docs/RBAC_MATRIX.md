# Role and Permission Matrix

The backend permission source is `apps/api/app/core/rbac.py`. The following summary describes intended access.

| Role | Users | Branches | Fleet | Bookings | Payments | Inspections | Maintenance | Support | Operations | Analytics | Audit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| System administrator | RW | RW | RW | RW/Operate | RW/Refund | RW | RW | RW | RW | R | R |
| Branch manager | R | R | RW | RW/Operate | R | RW | RW | RW | RW | R | — |
| Reservation agent | R | R | R | RW | — | — | — | RW | — | — | — |
| Fleet manager | — | R | RW | R | — | R | RW | — | RW | R | — |
| Inspection officer | — | — | R | R | — | RW | — | — | R | — | — |
| Maintenance technician | — | — | R | — | — | — | RW | — | R | — | — |
| Finance officer | — | — | — | R | RW/Refund | — | — | — | RW | R | — |
| Support agent | R | — | R | R | — | — | — | RW | RW | — | — |
| Driver | — | — | R | Assigned/Operate | — | — | — | RW | Own RW | — | — |
| Vehicle owner | — | — | Own RW | R | R | — | R | — | Own RW | — | — |
| Corporate administrator | R | — | R | RW | R | — | — | RW | RW | — | — |
| Customer | — | — | R | Own RW/limited actions | Own RW | — | — | Own RW | — | — | — |
| Auditor | R | R | R | R | R | R | R | R | R | R | R |

`R` means read, `W` means write, and `RW` means read/write. Ownership checks are enforced on customer bookings, driver assignments and partner-owned vehicles.
