# import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse

from src.app.auth_router import auth_router

# from src.app.checkout_router import checkout_router
from src.app.products_router import products_router
from src.app.schemas import HealthResponse, ProblemDetail

# from src.dummy.routes import dummy_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Cloth Store API",
    description="E-commerce store backend.",
    contact={
        "name": "Vitalii",
        "url": "https://kholmukhamedov-vitalii.com",
        "email": "mew030995@gmail.com",
    },
    servers=[{"url": "http://localhost:8000"}],
    openapi_tags=[
        {"name": "auth", "description": "Authentication and user management."},
        {"name": "products", "description": "Product catalogue and filters."},
        {"name": "health", "description": "Service liveness check."},
    ],
)
# app.include_router(dummy_router)
app.include_router(router=auth_router)
# app.include_router(router=checkout_router)
app.include_router(router=products_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    "/health",
    tags=["health"],
    status_code=200,
    responses={200: {"content": {"application/health+json": {}}}},
)
async def health() -> HealthResponse:
    """Return service liveness status."""
    return HealthResponse(status="pass")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=ProblemDetail(
            title="Unprocessable Entity",
            status=422,
            detail=str(exc.errors()),
        ).model_dump(),
    )


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        contact=app.contact,
        servers=app.servers,
        tags=app.openapi_tags,
        routes=app.routes,
    )
    components = schema.setdefault("components", {})
    schemas = components.setdefault("schemas", {})

    schemas.pop("HTTPValidationError", None)
    schemas.pop("ValidationError", None)
    schemas["ProblemDetail"] = ProblemDetail.model_json_schema()

    problem_detail_ref = {"$ref": "#/components/schemas/ProblemDetail"}
    for path_key, path in schema.get("paths", {}).items():
        for operation in path.values():
            if not isinstance(operation, dict):
                continue
            if "422" in operation.get("responses", {}):
                operation["responses"]["422"] = {
                    "description": "Validation Error",
                    "content": {
                        "application/problem+json": {"schema": problem_detail_ref}
                    },
                }
            if path_key == "/health":
                for response in operation.get("responses", {}).values():
                    content = response.get("content", {})
                    if (
                        "application/json" in content
                        and "application/health+json" in content
                    ):
                        content["application/health+json"] = content.pop(
                            "application/json"
                        )
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi  # type: ignore[method-assign]


# @app.post("/create-checkout-session")
# def create_checkout_session():
#     session = stripe.checkout.Session.create(
#         mode="subscription",
#         payment_method_types=["card"],
#         line_items=[
#             {
#                 "price": "price_12345",  # Stripe Price ID
#                 "quantity": 1,
#             }
#         ],
#         success_url="http://localhost:8000/success",
#         cancel_url="http://localhost:8000/cancel",
#     )
#     return {"checkout_url": session.url}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
