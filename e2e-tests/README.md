# Kubernetes E2E Tests

Automated end-to-end tests to verify the health and proper functioning of a Kubernetes cluster.

## Prerequisites

- Python 3.9+
- `uv` package manager
- Access to a Kubernetes cluster (kubeconfig configured)

## Setup

```bash
cd e2e-tests
uv sync
```

## Running Tests

Run all tests:
```bash
uv run pytest
```

Run specific test class:
```bash
# Task 1: Cluster status
uv run pytest -k "TestClusterStatus"

# Task 2: Pod status
uv run pytest -k "TestPodStatus"

# Task 3: HealthChecks
uv run pytest -k "TestPodHealthChecks"

# Task 4: Liveness failure simulation
uv run pytest -k "TestLivenessProbeFailure"

# Task 5: Cleanup
uv run pytest -k "TestCleanup"
```

Run with verbose output:
```bash
uv run pytest -v
```

## Test Structure

| Test Class | Description |
|------------|-------------|
| `TestClusterStatus` | Verifies K8s API accessibility and node Ready status |
| `TestPodStatus` | Lists pods and confirms nginx is Running |
| `TestPodHealthChecks` | Verifies Liveness/Readiness probes configuration |
| `TestLivenessProbeFailure` | Simulates probe failure and verifies restart |
| `TestCleanup` | Verifies pod deletion capability |

## Namespace

Tests run in the `test-auto` namespace (created automatically if not exists).
