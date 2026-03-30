from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.providers.alerts import get_alert_provider
from app.schemas import (
    AlertTestRequest,
    ForecastCreate,
    ForecastOutcomeReconcile,
    JournalEntryCreate,
    LabProgramUpdate,
    OrderIntentCreate,
    PositionCreate,
)
from app.services.ingestion import IngestService, build_ingest_preview
from app.services.store import store
from app.settings import settings

app = FastAPI(title=settings.api_title, version=settings.api_version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def error_response(code: str, message: str, status_code: int) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(_request, exc: HTTPException):
    detail = exc.detail if isinstance(exc.detail, str) else "Request failed"
    return error_response("HTTP_ERROR", detail, exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request, exc: RequestValidationError):
    message = exc.errors()[0]["msg"] if exc.errors() else "Invalid input"
    return error_response("INVALID_INPUT", message, 422)


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "timezone": settings.timezone, "storage_backend": store.storage_backend}


@app.get("/api/v1/briefing/morning")
def morning_briefing() -> dict[str, object]:
    return store.morning_briefing()


@app.get("/api/v1/briefing/evening")
def evening_briefing() -> dict[str, object]:
    return store.evening_briefing()


@app.get("/api/v1/market/summary")
def market_summary() -> dict[str, object]:
    return store.market_summary()


@app.get("/api/v1/sectors/summary")
def sectors_summary() -> dict[str, object]:
    return store.sectors_summary()


@app.get("/api/v1/sectors/{sector_key}")
def sector_detail(sector_key: str) -> dict[str, object]:
    payload = store.sector_detail(sector_key)
    if payload is None:
        raise HTTPException(status_code=404, detail=f"Unknown sector: {sector_key}")
    return payload


@app.get("/api/v1/opportunities/entry-board")
def entry_board() -> dict[str, object]:
    return store.entry_board()


@app.get("/api/v1/stocks/core")
def stocks_core() -> dict[str, object]:
    return {"as_of": store.as_of, "items": store.stock_cards()}


@app.get("/api/v1/stocks/{ticker}")
def stock_detail(ticker: str) -> dict[str, object]:
    payload = store.get_stock(ticker)
    if payload is None:
        raise HTTPException(status_code=404, detail=f"Unknown ticker: {ticker}")
    return payload


@app.get("/api/v1/signals/latest")
def signals_latest() -> dict[str, object]:
    return store.signals_latest()


@app.get("/api/v1/signals/history")
def signals_history(
    ticker: Optional[str] = None,
    action: Optional[str] = None,
    from_: Optional[str] = Query(default=None, alias="from"),
    to: Optional[str] = None,
) -> dict[str, object]:
    payload = store.signals_history(ticker=ticker, action=action)
    if from_:
        payload["from"] = from_
    if to:
        payload["to"] = to
    return payload


@app.get("/api/v1/portfolio/summary")
def portfolio_summary() -> dict[str, object]:
    return store.portfolio_summary()


@app.get("/api/v1/portfolio/positions")
def portfolio_positions() -> dict[str, object]:
    summary = store.portfolio_summary()
    return {"as_of": summary["as_of"], "items": summary["positions"]}


@app.post("/api/v1/portfolio/positions")
def create_position(entry: PositionCreate) -> dict[str, object]:
    return store.create_position(entry.model_dump())


@app.post("/api/v1/portfolio/journal")
def create_journal_entry(entry: JournalEntryCreate) -> dict[str, object]:
    return store.create_journal_entry(entry.model_dump())


@app.get("/api/v1/history/forecasts")
def forecasts() -> dict[str, object]:
    return store.get_forecasts()


@app.get("/api/v1/history/forecasts/{forecast_id}")
def forecast_detail(forecast_id: str) -> dict[str, object]:
    payload = store.get_forecast(forecast_id)
    if payload is None:
        raise HTTPException(status_code=404, detail=f"Unknown forecast: {forecast_id}")
    return payload


@app.post("/api/v1/history/forecasts")
def create_forecast(entry: ForecastCreate) -> dict[str, object]:
    return store.create_forecast(entry.model_dump())


@app.post("/api/v1/history/forecast-outcomes/reconcile")
def reconcile_forecast_outcome(entry: ForecastOutcomeReconcile) -> dict[str, object]:
    return store.reconcile_forecast(entry.model_dump())


@app.get("/api/v1/lab/summary")
def lab_summary() -> dict[str, object]:
    summary = store.lab_summary()
    return {"as_of": summary["as_of"], **summary["summary"]}


@app.get("/api/v1/lab/experiments")
def lab_experiments() -> dict[str, object]:
    return store.lab_experiments()


@app.get("/api/v1/lab/rules")
def lab_rules() -> dict[str, object]:
    return store.lab_rules()


@app.post("/api/v1/lab/program")
def update_lab_program(payload: LabProgramUpdate) -> dict[str, object]:
    return store.update_program(payload.markdown)


@app.post("/api/v1/alerts/test")
def test_alert(payload: AlertTestRequest) -> dict[str, object]:
    provider = get_alert_provider(payload.channel)
    if payload.alert_type == "morning_brief":
        prepared = provider.send_morning_brief(payload.payload)
    elif payload.alert_type == "evening_wrap":
        prepared = provider.send_evening_wrap(payload.payload)
    elif payload.alert_type == "signal_alert":
        prepared = provider.send_signal_alert(payload.payload)
    else:
        prepared = provider.send_lab_summary(payload.payload)
    store.append_alert_log(payload.channel, payload.alert_type, "prepared", payload.payload)
    return {"as_of": store.as_of, "prepared": prepared}


@app.get("/api/v1/alerts/logs")
def alert_logs() -> dict[str, object]:
    return store.alert_logs()


@app.get("/api/v1/orders/intents")
def order_intents() -> dict[str, object]:
    return store.get_order_intents()


@app.post("/api/v1/orders/intents")
def create_order_intent(payload: OrderIntentCreate) -> dict[str, object]:
    return store.create_order_intent(payload.model_dump())


@app.get("/api/v1/internal/ingest-preview/{source}")
def ingest_preview(source: str) -> dict[str, object]:
    return {"as_of": store.as_of, "request": build_ingest_preview(source)}


@app.post("/api/v1/internal/ingest/{source}")
def run_ingest(source: str, dry_run: bool = True) -> dict[str, object]:
    result = IngestService().run(source, dry_run=dry_run)
    return {"as_of": store.as_of, "result": result}
