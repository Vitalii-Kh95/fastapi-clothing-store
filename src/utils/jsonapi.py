from typing import Generic, TypeVar

from fastapi import Request
from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ErrorSource(BaseModel):
    """Points to the part of the request that caused the error."""

    pointer: str | None = None
    parameter: str | None = None
    header: str | None = None


class ErrorObject(BaseModel):
    """Single error entry. source is required for 409 conflicts to explain what clashed."""

    status: str
    title: str
    detail: str | None = None
    source: ErrorSource | None = None


class ErrorDocument(BaseModel):
    """Error response. Never mixed with data."""

    errors: list[ErrorObject]


class MetaDocument(BaseModel, Generic[T]):
    """Success response with no primary data — counts, stats, config."""

    meta: T


class LinksObject(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    self_: str | None = Field(None, serialization_alias="self")
    first: str | None = None
    last: str | None = None
    prev: str | None = None
    next: str | None = None


class ResourceObject(BaseModel, Generic[T]):
    """JSON:API resource object. id is always a string, type is the resource name."""

    id: str
    type: str
    attributes: T


class ResourceInput(BaseModel, Generic[T]):
    """Request resource object — id optional (client may omit on creation/actions)."""

    type: str
    id: str | None = None
    attributes: T


class InputDocument(BaseModel, Generic[T]):
    """Request body — wraps payload in ResourceInput automatically."""

    data: ResourceInput[T]


class ResourceDocument(BaseModel, Generic[T]):
    """Single resource response."""

    data: ResourceObject[T]
    links: LinksObject | None = None


class CollectionDocument(BaseModel, Generic[T]):
    """Collection response."""

    data: list[ResourceObject[T]]
    links: LinksObject | None = None

    @staticmethod
    def build_pagination_links(
        request: Request, page: int, total_pages: int
    ) -> LinksObject:
        def url_for_page(p: int) -> str:
            return str(request.url.include_query_params(**{"page[number]": p}))

        return LinksObject(
            self_=str(request.url),
            first=url_for_page(1),
            last=url_for_page(total_pages),
            prev=url_for_page(page - 1) if page > 1 else None,
            next=url_for_page(page + 1) if page < total_pages else None,
        )


class JSONAPIDocument(BaseModel, Generic[T]):
    """Single-resource or collection success response."""

    data: ResourceObject[T] | list[ResourceObject[T]]
    links: LinksObject | None = None
