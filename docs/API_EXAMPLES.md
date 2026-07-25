# API Examples

## Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@rental.local","password":"Demo@123"}'
```

Save `access_token` from the response.

```bash
TOKEN="paste-token-here"
```

## List vehicles

```bash
curl http://localhost:8000/api/v1/fleet/vehicles \
  -H "Authorization: Bearer $TOKEN"
```

## Create a booking

```bash
curl -X POST http://localhost:8000/api/v1/bookings \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 12,
    "branch_id": 1,
    "category_id": 4,
    "rental_model": "self_drive",
    "start_at": "2026-08-10T10:00:00",
    "end_at": "2026-08-13T10:00:00",
    "pickup_location": "Dehradun Central",
    "return_location": "Dehradun Central"
  }'
```

## Assign a vehicle

```bash
curl -X POST http://localhost:8000/api/v1/bookings/2/actions \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"action":"assign","vehicle_id":5}'
```

## Create a maintenance work order

```bash
curl -X POST http://localhost:8000/api/v1/maintenance \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": 7,
    "title": "Tyre replacement",
    "priority": "high",
    "description": "Replace front tyres and complete wheel alignment",
    "estimated_cost": 18000
  }'
```

## View API contract

The complete exported OpenAPI contract is stored in `docs/openapi.json`. The live interactive version is available at `/docs` while the API is running.
