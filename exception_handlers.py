from fastapi import Request,FastAPI,status
from fastapi.responses import JSONResponse
import exceptions


def register_exception_handler(app:FastAPI) -> None:
    
    @app.exception_handler(exceptions.NotFoundError)
    async def handle_not_found(request:Request,exc:exceptions.NotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "not_found", "detail": exc.message},
        )

    @app.exception_handler(exceptions.ConflictError)
    async def handle_not_found(request:Request,exc:exceptions.ConflictError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "data_already_exisitng", "detail": exc.message},
        )

    @app.exception_handler(exceptions.PersistenceError)
    async def handle_not_found(request:Request,exc:exceptions.PersistenceError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "failed_in_storing_the_category", "detail": exc.message},
        )

    @app.exception_handler(exceptions.MissingDataError)
    async def handle_missing_field(request:Request,exc:exceptions.MissingDataError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "missing_field", "detail": exc.message},
        )

    @app.exception_handler(exceptions.ValidationError)
    async def handle_validation_error(request:Request,exc:exceptions.ValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"error": "validation_error", "detail": exc.message},
        )