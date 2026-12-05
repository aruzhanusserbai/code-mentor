# Ticket 15 — Service does not start

**Type:** bug · **Reported by:** DevOps

## Description

After the last deploy the service does not come up: the health check never answers and every request fails with "connection refused".

## Steps to reproduce

```bash
curl -i http://localhost:8080/actuator/health
```

## Acceptance criteria

- The service starts, `GET /actuator/health` → `200` with `"status": "UP"`.
- `GET /products` returns the catalogue.
