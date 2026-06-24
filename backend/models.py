from pydantic import BaseModel


class ConnectionConfig(BaseModel):
    name: str
    base_url: str
    api_key: str
    models: list[str]
    selected_model: str


class AppConfig(BaseModel):
    connections: list[ConnectionConfig]
    active_connection: str | None = None


class TestConnectionRequest(BaseModel):
    base_url: str
    api_key: str


class TestConnectionResponse(BaseModel):
    success: bool
    models: list[str] | None = None
    error: str | None = None
    status: int


class ProxyStatusResponse(BaseModel):
    running: bool


class ProxyActionResponse(BaseModel):
    status: str


class ErrorResponse(BaseModel):
    detail: str
