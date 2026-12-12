# shipwell-api

A small shipment-tracking backend written in plain Python. It exists as a demo project for trying out AI coding tools: it is big enough to feel like a real codebase and small enough to read in ten minutes. It is not meant for real use.

## What it does

You can create shipments, move them through their life (created, packed, in transit, delivered, or cancelled), list them page by page, and ask for a few summary numbers. When a shipment is delivered, a notification job is put on an in-memory queue for a worker to pick up.

## Requirements

Python 3.9 or newer. There are no third-party packages; the standard library is enough.

## Run the tests

```
python3 -m unittest discover -s tests -t .
```

## Run the server

```
python3 -m shipwell.server
```

It listens on `127.0.0.1:8080`. Data lives in memory and disappears when you stop it.

## Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Returns `{"ok": true}` |
| POST | `/shipments` | Create a shipment (`destination`, `weight_kg`, optional `eta`) |
| GET | `/shipments` | List shipments (`page`, `per_page`, optional `status`) |
| GET | `/shipments/with-events` | The same list, with an event count per shipment |
| GET | `/shipments/<id>` | One shipment |
| PUT | `/shipments/<id>/status` | Move a shipment to its next status |
| GET | `/shipments/<id>/history` | The event log for one shipment |
| GET | `/stats` | Totals, counts per status, overdue count, total weight |

Example:

```
curl -s -X POST localhost:8080/shipments -d '{"destination": "Hamburg depot", "weight_kg": 2.5}'
```

## How the code is laid out

- `shipwell/api.py` turns a method, path and body into a status code and JSON.
- `shipwell/service.py` holds the business rules.
- `shipwell/store.py` is the in-memory storage.
- `shipwell/jobs.py` is the job queue and worker.
- `shipwell/cache.py`, `pagination.py`, `timeutil.py` and `validation.py` are small helpers.
- `shipwell/server.py` is a thin wrapper around `http.server`.

## A note on versions

This project is used to compare AI coding tools on the same task. Some versions of it contain mistakes that were put there on purpose so that each tool starts from the same situation. If a test fails, that is often the point.

## License

MIT, see `LICENSE`.
