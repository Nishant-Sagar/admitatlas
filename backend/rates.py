from threading import Lock
from time import monotonic
from urllib.request import urlopen
from xml.etree import ElementTree

from fastapi import APIRouter, HTTPException

router = APIRouter()
lock = Lock()
snapshot = None
refresh_at = 0


@router.get("/api/rates")
def rates():
    global snapshot, refresh_at
    with lock:
        if monotonic() >= refresh_at:
            try:
                with urlopen("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml", timeout=6) as response:
                    root = ElementTree.fromstring(response.read(65536))
                day = next(node for node in root.iter() if 'time' in node.attrib)
                quotes = {n.attrib['currency']: float(n.attrib['rate']) for n in day}
                quotes['EUR'] = 1
                inr = {code: quotes['INR'] / quotes[code] for code in ('USD','GBP','CAD','AUD','EUR','NZD')}
                # Midpoint of the UAE central bank USD buying and selling rates.
                inr["AED"] = inr["USD"] / 3.6725
                snapshot = dict(date=day.attrib['time'], rates=inr, fallback=False)
                refresh_at = monotonic() + 3600
            except (OSError, ElementTree.ParseError, ValueError, KeyError, StopIteration, ZeroDivisionError):
                refresh_at = monotonic() + 60
                if snapshot:
                    snapshot['fallback'] = True
        if not snapshot:
            raise HTTPException(503, "Exchange rates unavailable")
        return snapshot
