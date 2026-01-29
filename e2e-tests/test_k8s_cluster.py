"""
E2E Tests for Kubernetes Cluster Health Verification
=====================================================

Tests:
1. Verify cluster status (API accessible, nodes Ready)
2. Verify Pod status (nginx pod Running in test-auto namespace)
3. Test Pod HealthChecks (Liveness and Readiness probes)
4. Simulate Liveness Probe failure and verify restart
5. Cleanup (delete pod after tests)
"""

import time
import pytest
import yaml
from pathlib import Path
from kubernetes import client, config
from kubernetes.client.rest import ApiException


# Constants
NAMESPACE = "test-auto"
POD_NAME = "nginx-healthcheck"
MANIFEST_PATH = Path(__file__).parent / "manifests" / "nginx-healthcheck.yaml"


@pytest.fixture(scope="module")
def k8s_api():
    """Initialize Kubernetes API clients."""
    config.load_kube_config()
    return {
        "core": client.CoreV1Api(),
        "api_client": client.ApiClient(),
    }


@pytest.fixture(scope="module")
def setup_namespace(k8s_api):
    """Create the test namespace if it doesn't exist."""
    core_api = k8s_api["core"]

    try:
        core_api.read_namespace(name=NAMESPACE)
    except ApiException as e:
        if e.status == 404:
            namespace = client.V1Namespace(
                metadata=client.V1ObjectMeta(name=NAMESPACE)
            )
            core_api.create_namespace(body=namespace)
            time.sleep(2)

    yield NAMESPACE


@pytest.fixture(scope="module")
def nginx_pod(k8s_api, setup_namespace):
    """Deploy the nginx-healthcheck pod and clean up after tests."""
    core_api = k8s_api["core"]

    # Load pod manifest
    with open(MANIFEST_PATH, "r") as f:
        pod_manifest = yaml.safe_load(f)

    # Create the pod
    try:
        core_api.create_namespaced_pod(namespace=NAMESPACE, body=pod_manifest)
    except ApiException as e:
        if e.status == 409:  # Already exists
            core_api.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
            time.sleep(5)
            core_api.create_namespaced_pod(namespace=NAMESPACE, body=pod_manifest)
        else:
            raise

    # Wait for pod to be running
    for _ in range(30):
        pod = core_api.read_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
        if pod.status.phase == "Running":
            break
        time.sleep(2)

    yield pod_manifest

    # Cleanup: Delete pod after tests (Task 5)
    try:
        core_api.delete_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
    except ApiException:
        pass


# =============================================================================
# Task 1: Verify Cluster Status
# =============================================================================

class TestClusterStatus:
    """Task 1: Verify cluster status."""

    def test_kubernetes_api_accessible(self, k8s_api):
        """Check if the Kubernetes API is accessible."""
        core_api = k8s_api["core"]

        # Try to get API version - if this works, API is accessible
        version_api = client.VersionApi()
        version_info = version_api.get_code()

        assert version_info is not None
        assert version_info.git_version is not None
        print(f"\nKubernetes API is accessible. Version: {version_info.git_version}")

    def test_cluster_nodes_ready(self, k8s_api):
        """Check if the cluster node(s) are in Ready state."""
        core_api = k8s_api["core"]

        nodes = core_api.list_node()
        assert len(nodes.items) > 0, "No nodes found in the cluster"

        for node in nodes.items:
            node_name = node.metadata.name
            conditions = {c.type: c.status for c in node.status.conditions}

            assert conditions.get("Ready") == "True", \
                f"Node {node_name} is not in Ready state"
            print(f"\nNode '{node_name}' is Ready")


# =============================================================================
# Task 2: Verify Pod Status
# =============================================================================

class TestPodStatus:
    """Task 2: Verify Pod status."""

    def test_list_pods_in_namespace(self, k8s_api, nginx_pod, setup_namespace):
        """List Pods in the test-auto namespace."""
        core_api = k8s_api["core"]

        pods = core_api.list_namespaced_pod(namespace=NAMESPACE)
        pod_names = [pod.metadata.name for pod in pods.items]

        print(f"\nPods in namespace '{NAMESPACE}': {pod_names}")
        assert len(pods.items) > 0, f"No pods found in namespace {NAMESPACE}"

    def test_nginx_pod_running(self, k8s_api, nginx_pod, setup_namespace):
        """Confirm that the nginx Pod is in the Running state."""
        core_api = k8s_api["core"]

        pod = core_api.read_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)

        assert pod.status.phase == "Running", \
            f"Pod {POD_NAME} is not Running. Current state: {pod.status.phase}"
        print(f"\nPod '{POD_NAME}' is in Running state")


# =============================================================================
# Task 3: Test Pod HealthChecks
# =============================================================================

class TestPodHealthChecks:
    """Task 3: Test Pod HealthChecks."""

    def test_pod_has_liveness_probe(self, k8s_api, nginx_pod, setup_namespace):
        """Verify that the nginx Pod has a Liveness probe."""
        core_api = k8s_api["core"]

        pod = core_api.read_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
        container = pod.spec.containers[0]

        assert container.liveness_probe is not None, \
            f"Pod {POD_NAME} does not have a Liveness probe configured"
        print(f"\nPod '{POD_NAME}' has Liveness probe: {container.liveness_probe.http_get}")

    def test_pod_has_readiness_probe(self, k8s_api, nginx_pod, setup_namespace):
        """Verify that the nginx Pod has a Readiness probe."""
        core_api = k8s_api["core"]

        pod = core_api.read_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
        container = pod.spec.containers[0]

        assert container.readiness_probe is not None, \
            f"Pod {POD_NAME} does not have a Readiness probe configured"
        print(f"\nPod '{POD_NAME}' has Readiness probe: {container.readiness_probe.http_get}")

    def test_readiness_probe_passes(self, k8s_api, nginx_pod, setup_namespace):
        """Confirm that the Readiness Probe passes (Pod is Ready)."""
        core_api = k8s_api["core"]

        # Wait a bit for readiness probe to execute
        time.sleep(10)

        pod = core_api.read_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
        conditions = {c.type: c.status for c in pod.status.conditions or []}

        assert conditions.get("Ready") == "True", \
            f"Pod {POD_NAME} is not Ready. Readiness probe may have failed."
        print(f"\nPod '{POD_NAME}' Readiness probe passes - Pod is Ready")

    def test_liveness_probe_works(self, k8s_api, nginx_pod, setup_namespace):
        """Verify that the Liveness Probe works (container not restarted unexpectedly)."""
        core_api = k8s_api["core"]

        pod = core_api.read_namespaced_pod(name=POD_NAME, namespace=NAMESPACE)
        container_status = pod.status.container_statuses[0]

        # If liveness probe is working correctly, container should be running
        # and not have excessive restarts
        assert container_status.state.running is not None, \
            "Container is not running - Liveness probe may have failed"
        assert container_status.restart_count == 0, \
            f"Container has restarted {container_status.restart_count} times unexpectedly"
        print(f"\nLiveness probe is working. Container restart count: {container_status.restart_count}")


# =============================================================================
# Task 4: Simulate Liveness Probe Failure
# =============================================================================

class TestLivenessProbeFailure:
    """Task 4: Simulate a Liveness Probe failure."""

    def test_liveness_probe_failure_triggers_restart(self, k8s_api, setup_namespace):
        """
        Modify Pod configuration to force Liveness Probe failure
        and verify that Kubernetes automatically restarts the Pod.
        """
        core_api = k8s_api["core"]

        # Create a pod with a failing liveness probe
        failing_pod_name = "nginx-failing-liveness"
        failing_pod = client.V1Pod(
            metadata=client.V1ObjectMeta(name=failing_pod_name, namespace=NAMESPACE),
            spec=client.V1PodSpec(
                containers=[
                    client.V1Container(
                        name="nginx",
                        image="nginx",
                        ports=[client.V1ContainerPort(container_port=80)],
                        liveness_probe=client.V1Probe(
                            http_get=client.V1HTTPGetAction(
                                path="/nonexistent-path-that-will-fail",
                                port=80
                            ),
                            initial_delay_seconds=2,
                            period_seconds=3,
                            failure_threshold=2,
                        ),
                    )
                ]
            ),
        )

        # Delete if exists
        try:
            core_api.delete_namespaced_pod(name=failing_pod_name, namespace=NAMESPACE)
            time.sleep(5)
        except ApiException:
            pass

        # Create the failing pod
        core_api.create_namespaced_pod(namespace=NAMESPACE, body=failing_pod)

        # Wait for pod to start and liveness probe to fail
        print(f"\nWaiting for liveness probe to fail and trigger restart...")
        time.sleep(20)

        # Check restart count
        pod = core_api.read_namespaced_pod(name=failing_pod_name, namespace=NAMESPACE)
        container_status = pod.status.container_statuses[0]

        assert container_status.restart_count > 0, \
            "Pod did not restart after Liveness probe failure"
        print(f"\nPod restarted {container_status.restart_count} time(s) due to Liveness probe failure")

        # Cleanup
        core_api.delete_namespaced_pod(name=failing_pod_name, namespace=NAMESPACE)


# =============================================================================
# Task 5: Cleanup (handled by nginx_pod fixture teardown)
# =============================================================================

class TestCleanup:
    """Task 5: Verify cleanup capability."""

    def test_pod_can_be_deleted(self, k8s_api, setup_namespace):
        """Verify that pods can be deleted after tests."""
        core_api = k8s_api["core"]

        # Create a temporary pod
        temp_pod_name = "temp-cleanup-test"
        temp_pod = client.V1Pod(
            metadata=client.V1ObjectMeta(name=temp_pod_name, namespace=NAMESPACE),
            spec=client.V1PodSpec(
                containers=[
                    client.V1Container(
                        name="nginx",
                        image="nginx",
                    )
                ]
            ),
        )

        # Create pod
        try:
            core_api.create_namespaced_pod(namespace=NAMESPACE, body=temp_pod)
            time.sleep(5)
        except ApiException as e:
            if e.status != 409:
                raise

        # Delete pod
        core_api.delete_namespaced_pod(name=temp_pod_name, namespace=NAMESPACE)

        # Verify deletion
        time.sleep(5)
        try:
            core_api.read_namespaced_pod(name=temp_pod_name, namespace=NAMESPACE)
            pytest.fail(f"Pod {temp_pod_name} was not deleted")
        except ApiException as e:
            if e.status == 404:
                print(f"\nPod '{temp_pod_name}' successfully deleted")
            else:
                raise
