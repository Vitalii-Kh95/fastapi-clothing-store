# import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import json

from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse

from src.app.auth_router import auth_router

# from src.app.checkout_router import checkout_router
from src.app.products_router import products_router
from src.app.schemas import HealthResponse, JsonApiErrorObject
from src.utils.jsonapi import ErrorDocument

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
    servers=[
        {"url": "http://localhost:8000", "description": "Local development server"}
    ],
    openapi_tags=[
        {"name": "auth", "description": "Authentication and user management."},
        {"name": "products", "description": "Product catalogue and filters."},
        # {"name": "health", "description": "Service liveness check."},
    ],
)
# app.include_router(dummy_router)
app.include_router(router=auth_router)
# app.include_router(router=checkout_router)
app.include_router(router=products_router)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://0.0.0.0:8000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


# @app.get("/health", tags=["health"], status_code=200)
# async def health() -> HealthResponse:
#     """Return service liveness status."""
#     return HealthResponse(status="pass")


# @app.exception_handler(RequestValidationError)
# async def validation_exception_handler(
#     request: Request, exc: RequestValidationError
# ) -> JSONResponse:
#     return JSONResponse(
#         status_code=422,
#         media_type="application/vnd.api+json",
#         content=JsonApiErrors(
#             errors=[
#                 JsonApiErrorObject(
#                     status="422", title="Unprocessable Entity", detail=str(exc.errors())
#                 )
#             ]
#         ).model_dump(),
#     )


# FastAPI doesn't support per-endpoint OpenAPI patches natively, so we post-process the
# generated schema here to fix content types and inject schemas that aren't auto-discovered.
# def custom_openapi():
#     if app.openapi_schema:
#         return app.openapi_schema
#     schema = get_openapi(
#         title=app.title,
#         version=app.version,
#         description=app.description,
#         contact=app.contact,
#         servers=app.servers,
#         tags=app.openapi_tags,
#         routes=app.routes,
#     )
#     components = schema.setdefault("components", {})
#     schemas = components.setdefault("schemas", {})

#     # FastAPI auto-generates these for its default 422 shape; replace with JsonApiErrors
#     schemas.pop("HTTPValidationError", None)
#     schemas.pop("ValidationError", None)
#     # JsonApiErrors isn't used as a return type so FastAPI won't include it automatically;
#     # model_json_schema() puts JsonApiErrorObject in $defs with local refs — lift both into components so pydanja can resolve them
#     error_schema = JsonApiErrors.model_json_schema()
#     schemas["JsonApiErrorObject"] = error_schema.pop("$defs")["JsonApiErrorObject"]
#     error_schema["properties"]["errors"]["items"] = {
#         "$ref": "#/components/schemas/JsonApiErrorObject"
#     }
#     schemas["JsonApiErrors"] = error_schema

#     jsonapi_errors_ref = {"$ref": "#/components/schemas/JsonApiErrors"}
#     jsonapi_content = {"application/vnd.api+json": {"schema": jsonapi_errors_ref}}
#     # JSON:API requires these error responses on every operation; inject them globally to avoid per-endpoint repetition
#     global_error_responses = {
#         "400": {"description": "Bad Request", "content": jsonapi_content},
#         "403": {"description": "Forbidden", "content": jsonapi_content},
#         "406": {"description": "Not Acceptable", "content": jsonapi_content},
#     }
#     # 409/415 only apply to operations that accept a request body (POST/PATCH/PUT)
#     request_body_error_responses = {
#         "409": {"description": "Conflict", "content": jsonapi_content},
#         "415": {"description": "Unsupported Media Type", "content": jsonapi_content},
#     }
#     for _, path in schema.get("paths", {}).items():
#         for method, operation in path.items():
#             if not isinstance(operation, dict):
#                 continue
#             responses = operation.setdefault("responses", {})
#             # FastAPI uses application/json for request bodies and responses; rename to application/vnd.api+json
#             request_body = operation.get("requestBody", {})
#             content = request_body.get("content", {})
#             if "application/json" in content:
#                 content["application/vnd.api+json"] = content.pop("application/json")
#             # Replace FastAPI's default 422 schema with JsonApiErrors
#             if "422" in responses:
#                 responses["422"] = {
#                     "description": "Validation Error",
#                     "content": jsonapi_content,
#                 }
#             for code, response in global_error_responses.items():
#                 responses.setdefault(code, response)
#             if method.upper() in ("POST", "PATCH", "PUT"):
#                 for code, response in request_body_error_responses.items():
#                     responses.setdefault(code, response)
#             # Rename application/json success responses to application/vnd.api+json
#             for response in responses.values():
#                 resp_content = response.get("content", {})
#                 if "application/json" in resp_content:
#                     resp_content["application/vnd.api+json"] = resp_content.pop(
#                         "application/json"
#                     )
#     # Flatten and rename pydanja's verbose generated type names (e.g. DANJAResource_UserProfilePublic_ → UserProfilePublic)
#     schema = danja_openapi(schema)

#     app.openapi_schema = schema
#     return schema


# Override FastAPI's built-in openapi() so our patched version is served at /openapi.json
# app.openapi = custom_openapi  # type: ignore[method-assign]


def custom_openapi():
    # return cached schema on subsequent calls — generation only happens once
    if app.openapi_schema:
        return app.openapi_schema

    # let FastAPI generate its default schema first, then we patch it
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        contact=app.contact,
        servers=app.servers,
        tags=app.openapi_tags,
        routes=app.routes,
    )

    # inject ErrorDocument into components so error responses can $ref it
    components = schema.setdefault("components", {})
    comp_schemas = components.setdefault("schemas", {})
    error_schema = ErrorDocument.model_json_schema()
    # $defs are local by default — lift them into components so refs resolve globally
    # apply ref rewriting to every definition too, not just the top-level schema (nested models reference each other via #/$defs/)
    raw = json.dumps(error_schema).replace("#/$defs/", "#/components/schemas/")
    error_schema = json.loads(raw)
    for name, definition in error_schema.pop("$defs", {}).items():
        comp_schemas[name] = definition
    comp_schemas["ErrorDocument"] = error_schema
    # JSON:API spec requires ErrorSource properties to be plain strings (not nullable unions)
    # and at least one of pointer/parameter must be present — Pydantic generates anyOf[string,null] which the linter rejects
    if "ErrorSource" in comp_schemas:
        comp_schemas["ErrorSource"]["properties"] = {
            "pointer": {"type": "string"},
            "parameter": {"type": "string"},
            "header": {"type": "string"},
        }
        comp_schemas["ErrorSource"]["anyOf"] = [
            {"required": ["pointer"]},
            {"required": ["parameter"]},
        ]
    # ErrorObject.source is anyOf[ref, null] because of str | None — strip the union, keep the plain $ref
    if "ErrorObject" in comp_schemas:
        source_prop = comp_schemas["ErrorObject"].get("properties", {}).get("source")
        if source_prop:
            comp_schemas["ErrorObject"]["properties"]["source"] = {"$ref": "#/components/schemas/ErrorSource"}
    # FastAPI auto-generates these for its default 422 shape — they violate JSON:API top-level rules
    comp_schemas.pop("HTTPValidationError", None)
    comp_schemas.pop("ValidationError", None)

    error_content = {
        "application/vnd.api+json": {
            "schema": {"$ref": "#/components/schemas/ErrorDocument"}
        }
    }

    # JSON:API requires these on every operation
    global_errors = {
        "400": {"description": "Bad Request", "content": error_content},
        "403": {"description": "Forbidden", "content": error_content},
        "406": {"description": "Not Acceptable", "content": error_content},
    }
    # 409/415 only apply to operations that accept a request body
    mutation_errors = {
        "409": {"description": "Conflict", "content": error_content},
        "415": {"description": "Unsupported Media Type", "content": error_content},
    }

    # walk every path → every HTTP method → rename application/json to application/vnd.api+json
    for path in schema.get("paths", {}).values():
        for method, operation in path.items():
            if not isinstance(operation, dict):
                continue

            # request body content type
            content = operation.get("requestBody", {}).get("content", {})
            if "application/json" in content:
                content["application/vnd.api+json"] = content.pop("application/json")

            responses = operation.setdefault("responses", {})

            # replace FastAPI's default 422 shape with ErrorDocument
            if "422" in responses:
                responses["422"] = {"description": "Validation Error", "content": error_content}

            # response content types (one per status code)
            for response in responses.values():
                resp_content = response.get("content", {})
                if "application/json" in resp_content:
                    resp_content["application/vnd.api+json"] = resp_content.pop(
                        "application/json"
                    )

            # setdefault so we never overwrite responses a route already documents explicitly
            for code, response in global_errors.items():
                responses.setdefault(code, response)
            if method.upper() in ("POST", "PATCH", "PUT"):
                for code, response in mutation_errors.items():
                    responses.setdefault(code, response)

    app.openapi_schema = schema
    return schema


# replace FastAPI's default openapi() so /openapi.json and /docs serve our patched version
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
