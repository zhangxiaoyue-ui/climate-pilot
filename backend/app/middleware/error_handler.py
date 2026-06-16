"""Global exception handlers for FastAPI."""

from fastapi import Request
from fastapi.responses import JSONResponse

from app.schemas.response import ErrorResponse


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="internal_error",
            message="服务内部错误，请稍后重试",
            degraded=True,
        ).model_dump(),
    )


async def timeout_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content=ErrorResponse(
            error="timeout",
            message="请求超时，已切换至快速模式。部分建议可能为降级结果。",
            degraded=True,
        ).model_dump(),
    )
