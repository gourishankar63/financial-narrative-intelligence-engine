import time
from queue import SimpleQueue
from threading import Event, Thread
from typing import List

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel

from predict import FinbertPredictor

predictor = FinbertPredictor()

app = FastAPI(title="FinBERT NER API", version="2.0")


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time_ms = (time.perf_counter() - start_time) * 1000
    response.headers["X-Process-Time-Ms"] = f"{process_time_ms:.2f}"
    return response


MAX_BATCH = predictor.batch_size
BATCH_TIMEOUT = 0.02
NUM_INFER_WORKERS = 2

request_queue = SimpleQueue()
batch_queue = SimpleQueue()


def continuous_batch_worker():
    pending = []
    while True:
        item = request_queue.get()
        pending.append(item)
        start = time.time()

        while len(pending) < MAX_BATCH:
            if time.time() - start > BATCH_TIMEOUT:
                break
            try:
                pending.append(request_queue.get_nowait())
            except Exception:
                break
        batch = pending
        pending = []
        texts = [item["cleaned_text"] for item in batch]
        try:
            results = predictor.predict_pipeline(texts)
            for i in range(len(batch)):
                batch[i]["result"] = results[i]
                batch[i]["event"].set()
        except Exception as e:
            print("Inference error:", e)
            for item in batch:
                item["result"] = []
                item["event"].set()


for _ in range(NUM_INFER_WORKERS):
    Thread(target=continuous_batch_worker, daemon=True).start()


class TextRequest(BaseModel):
    text: str


class BatchRequest(BaseModel):
    texts: List[str]


@app.get("/")
@app.get("/health")
def health():
    return {"status": "running"}


@app.post("/predict")
def predict(request: TextRequest, response: Response):
    try:
        start_time = time.perf_counter()
        results, timing = predictor.predict_pipeline_with_timing([request.text])
        total_time_ms = (time.perf_counter() - start_time) * 1000
        result = results[0]
        cleaned_text = predictor.preprocess_text(request.text)

        # Set standard W3C Server-Timing header for gateway / APM observability
        response.headers["Server-Timing"] = (
            f"total;dur={total_time_ms:.2f}, "
            f"norm;dur={timing['normalization_ms']}, "
            f"ml;dur={timing['ml_inference_ms']}, "
            f"regex;dur={timing['regex_patterns_ms']}, "
            f"post;dur={timing['postprocess_ms']}"
        )

        return {
            "text": request.text,
            "cleaned_text": cleaned_text,
            "entities": result or [],
            "latency": {
                "total_ms": round(total_time_ms, 2),
                "breakdown_ms": timing,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/predict-batch")
def predict_batch(request: BatchRequest):
    events = []
    items = []
    for text in request.texts:
        cleaned_text = predictor.preprocess_text(text)
        event = Event()
        item = {"text": text, "cleaned_text": cleaned_text, "event": event, "result": None}
        request_queue.put(item)
        events.append(event)
        items.append(item)
    for e in events:
        e.wait()
    results = [
        {"text": item["text"], "cleaned_text": item["cleaned_text"], "entities": item["result"] or []} for item in items
    ]

    return {"results": results}
