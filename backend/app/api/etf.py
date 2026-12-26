import time

from fastapi import APIRouter

router = APIRouter(prefix="/etf", tags=["etf"])


@router.get("")
async def etf_radar():
    # Free public ETF flow data is not reliably available without paid providers.
    # We expose an honest placeholder with the limitation note and last-update field.
    return {
        "source": "unavailable",
        "status": "limited",
        "message": (
            "Безкоштовне джерело актуальних припливів/відтоків спотових Bitcoin ETF "
            "не гарантоване. Підключіть платний провайдер або ручне оновлення."
        ),
        "sessions": [],
        "series_days": [3, 7, 10],
        "last_update": None,
        "checked_at": int(time.time()),
    }
