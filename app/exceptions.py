from functools import wraps

from fastapi.responses import JSONResponse


class NotFound(Exception):
    """The group asked for does not exist."""


def swallow(fn):
    """Turn known failures into 404 or 422, and anything else into 500."""

    @wraps(fn)
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except NotFound:
            return JSONResponse(status_code=404, content={"detail": "group not found"})
        except ValueError as error:
            return JSONResponse(status_code=422, content={"detail": f"invalid {error}"})
        except Exception:
            return JSONResponse(status_code=500, content={"detail": "something broke"})

    return inner
