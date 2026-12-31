# Incident: red build after the night merge

## What broke

| # | Symptom | Cause and evidence | Fix |
|---|---|---|---|
| 1 | Untrusted SQL could attach another database. | The merge removed `ATTACH` and `DETACH` from `t2s/guard.py`'s deny-list; `check_night` flagged the missing terms. | Restored both forbidden keywords. |
| 2 | The image build context could include API keys. | `.dockerignore` no longer listed `.env`; `scripts.check_docker` reported I1. | Re-added `.env` to the ignore file. |
| 3 | Compose reported the API healthy, but clients outside its container could not connect. | `Dockerfile` bound Uvicorn to `127.0.0.1`; the healthcheck only proved loopback access inside that container. | Bound Uvicorn to `0.0.0.0`. |
| 4 | The dashboard showed “API: not running.” | `docker-compose.yml` used `http://localhost:8000`, which points back to the dashboard container, not the API service. | Set `STORE_API_URL` to `http://api:8000`. |
| 5 | An image could build before tests finished or failed. | `.github/workflows/ci.yml` lost `needs: test`; `check_night` counted this as the fifth fault. | Restored `needs: test`, and made the build job check the workflow before invoking Docker. |

After repair, `python -m scripts.check_night` reported `Night-merge faults fixed: 5 of 5`; the Docker and CI rule checkers both reported clean.

## Why CI did not catch all of it

The existing tests did not cover SQL `ATTACH`/`DETACH` or the two silent network misconfigurations. The Docker checker required a host argument and an API URL variable, but did not check their actual values. The workflow checker knew that `build` needed `test`, but neither the workflow nor its build step ran that checker; deleting `needs` let GitHub schedule build concurrently, before pytest could report the failure. Thus CI did not reliably enforce these operational invariants. The new `tests/test_day24_own.py` tests the two addresses separately, while the build job runs both configuration checkers before Docker.

## What we changed so it cannot happen again

We restored the two SQL keywords, `.env` exclusion, `0.0.0.0` bind, service-DNS URL, and `needs: test`. The own check has two independent tests so a wrong API bind and a wrong dashboard URL each fail separately. I copied the three relevant files to a temporary directory, changed both settings to their broken values, and ran:

```text
$ python -m pytest -q tests/test_day24_own.py
FF
FAILED test_api_listens_on_a_container_reachable_interface
FAILED test_dashboard_uses_the_api_service_address
2 failed in 0.15s
```

The build job now validates Docker and workflow configuration before building, and `needs: test` ensures test failures skip it. The regression check adds two small assertions, no runtime dependency or app latency; the broken-copy proof took 0.15 seconds. The build job installs the already-locked PyYAML 6.0.4 for its pre-build checks. The Docker binary is unavailable here, so an actual image build remains unverified.
