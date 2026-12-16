import importlib, os, sys
import pytest
from fastapi.testclient import TestClient

ROOT = os.path.join(os.path.dirname(__file__), "..", "services")


def load(service, tmp_path):
    os.environ["DATABASE_URL"] = f"sqlite:///{tmp_path}/{service}.db"
    sys.path.insert(0, os.path.join(ROOT, service))
    sys.modules.pop("main", None)
    module = importlib.import_module("main")
    sys.path.pop(0)
    return module


@pytest.mark.parametrize("service,field", [("users", "name"), ("orders", "item")])
def test_create_and_list(service, field, tmp_path):
    with TestClient(load(service, tmp_path).app) as c:
        assert c.get("/readyz").status_code == 200
        assert c.post(f"/{service}", json={field: "a"}).status_code == 201
        assert c.get(f"/{service}").json() == [{"id": 1, field: "a"}]
        assert c.post(f"/{service}", json={field: ""}).status_code == 422
        assert "http_requests_total" in c.get("/metrics").text


def test_gateway(tmp_path):
    with TestClient(load("gateway", tmp_path).app) as c:
        assert c.get("/healthz").status_code == 200
        assert c.get("/api/nothing").status_code == 404
