from fastapi.testclient import TestClient
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional, Union, TypeVar, Generic

T = TypeVar("T")


@dataclass
class EndpointSpec(Generic[T]):
    """Declarative definition of one endpoint — used to build a callable."""

    method: str  # "POST", "GET", etc.
    path_template: str  # "/api/v1/users/" or "/api/v1/users/{id}"
    default_path_kwargs: Dict[str, Any] = field(
        default_factory=dict
    )  # for dynamic {id}
    default_headers: Dict[str, str] = field(default_factory=dict)
    default_query: Dict[str, Any] = field(default_factory=dict)
    default_body_factory: Optional[Callable[[], Dict[str, Any]]] = (
        None  # e.g. random data
    )
    default_body: Optional[Dict[str, Any]] = None
    body_type: str = "json"  # "json", "form", "multipart"
    extract_from_success: Optional[Callable[[Dict], Any]] = (
        None  # e.g. lambda r: r["id"]
    )
    common_preprocessor: Optional[Callable[["EndpointCallBuilder"], None]] = None


class EndpointCallBuilder:
    def __init__(self, client: TestClient, spec: EndpointSpec):
        self.client = client
        self.spec = spec

    def __call__(
        self,
        path_kwargs: Optional[Dict] = None,
        headers_override: Optional[Dict] = None,
        query_override: Optional[Dict] = None,
        payload_override: Optional[Dict] = None,
        **extra,
    ) -> Dict[str, Any]:
        """
        The produced callable — what you use in tests.
        Returns {'status': int, 'json': dict|None, 'ok': bool, 'extracted': Any|None}
        """
        # Merge defaults + overrides
        path_kw = {**self.spec.default_path_kwargs, **(path_kwargs or {})}
        path = self.spec.path_template.format(**path_kw)

        headers = {**self.spec.default_headers, **(headers_override or {})}
        params = {**self.spec.default_query, **(query_override or {})}

        body = self.spec.default_body
        if self.spec.default_body_factory:
            body = self.spec.default_body_factory()
        if payload_override:
            body = {**(body or {}), **payload_override}

        # Preprocessor hook (auth, trace, signature, etc.)
        if self.spec.common_preprocessor:
            # Could mutate headers, body, etc. — pass self for flexibility
            self.spec.common_preprocessor(self)

        # Execute
        kwargs = {"headers": headers, "params": params}
        if body:
            if self.spec.body_type == "json":
                kwargs["json"] = body
            elif self.spec.body_type == "form":
                kwargs["data"] = body
            # add multipart, etc. as needed

        resp = getattr(self.client, self.spec.method.lower())(path, **kwargs)

        result = {
            "status": resp.status_code,
            "json": resp.json() if resp.text.strip() else None,
            "ok": resp.is_success,
            "text": resp.text,
        }

        if result["ok"] and self.spec.extract_from_success:
            result["extracted"] = self.spec.extract_from_success(result["json"])

        return result
