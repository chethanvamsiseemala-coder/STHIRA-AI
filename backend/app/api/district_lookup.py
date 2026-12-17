from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from typing import Literal

import httpx
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(tags=["Government Records"])

SOURCES = {
    "krishna": "https://krishna.ap.gov.in/new_villages/",
    "west": "https://westgodavari.ap.gov.in/prohibited-properties-u-s-22a-registration/",
}


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = []
        self.cell = None
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
            self.links = []
        elif tag in ("td", "th"):
            self.cell = []
        elif tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row:
            self.rows.append((self.row, self.links))


@router.get("/district-data")
async def district_data(
    source: Literal["krishna", "west"] = "krishna",
    q: str = Query("", max_length=80),
):
    url = SOURCES[source]

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(url)
            response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(
            503, "Government directory unavailable."
        ) from None

    parser = TableParser()
    parser.feed(response.text)

    records = []

    for cells, links in parser.rows:
        if source == "krishna":
            if cells and cells[0].isdigit():
                cells = cells[1:]

            if len(cells) == 2 and all(cells):
                if "mandal" not in cells[0].lower():
                    records.append({
                        "mandal": cells[0],
                        "village": cells[1],
                    })

        elif source == "west":
            for href in links:
                link = urljoin(url, href)
                parsed = urlsplit(link)

                if parsed.scheme == "https" and parsed.hostname in {
                    "drive.google.com",
                    "cdn.s3waas.gov.in",
                    "westgodavari.ap.gov.in",
                }:
                    records.append({
                        "entry": " | ".join(cells),
                        "official_document": link,
                    })

    if len(records) < 5:
        raise HTTPException(
            503, "Government directory format unavailable."
        )

    matches = [
        record for record in records
        if q.strip().casefold() in " ".join(
            record.values()
        ).casefold()
    ]

    return {
        "source": source,
        "official_url": url,
        "live_retrieval_performed": True,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(records),
        "matching_records": len(matches),
        "results": matches[:100],
        "notice": (
            "Public directory information only. "
            "Individual property ownership and legal "
            "clearance have not been verified."
        ),
    }


if __name__ == "__main__":
    import uvicorn
    from fastapi import FastAPI

    app = FastAPI(title="STHIRA Government Data Retrieval")
    app.include_router(router, prefix="/api/v1")

    uvicorn.run(app, host="127.0.0.1", port=8011)
