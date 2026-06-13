import yaml
import uvicorn
import yfinance as yf
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Ticker Info API")


def load_config(path: str = "config.yaml") -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


@app.get("/ticker/{symbol}")
def get_ticker_info(symbol: str):
    ticker = yf.Ticker(symbol.upper())

    # --- News ---
    try:
        raw_news = ticker.news or []
        news = [
            {
                "title": item.get("content", {}).get("title"),
                "summary": item.get("content", {}).get("summary"),
                "published": item.get("content", {}).get("pubDate"),
                "url": (
                    item.get("content", {})
                    .get("canonicalUrl", {})
                    .get("url")
                ),
                "source": (
                    item.get("content", {})
                    .get("provider", {})
                    .get("displayName")
                ),
            }
            for item in raw_news
        ]
    except Exception as e:
        news = {"error": str(e)}

    # --- Calendar ---
    try:
        cal = ticker.calendar
        if isinstance(cal, dict):
            calendar = cal
        elif cal is not None and hasattr(cal, "to_dict"):
            calendar = cal.to_dict()
        else:
            calendar = {}
    except Exception as e:
        calendar = {"error": str(e)}

    if not news and not calendar:
        raise HTTPException(
            status_code=404,
            detail=f"No data found for ticker '{symbol.upper()}'. Check the symbol and try again.",
        )

    return {
        "ticker": symbol.upper(),
        "news": news,
        "calendar": calendar,
    }


if __name__ == "__main__":
    config = load_config()
    host = config["server"]["host"]
    port = config["server"]["port"]
    uvicorn.run("main:app", host=host, port=port, reload=True)
