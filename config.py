import os
from pathlib import Path

# MODEL_NAME = "finbert_ner_new_v9_onnx"
# LOCAL_PATH = f"/mnt/d/TEMP/new/models/{MODEL_NAME}" if os.name == "posix" else rf"D:\TEMP\new\models\{MODEL_NAME}"
MODEL_NAME = "deberta_v3_small_ner_v2_onnx"
LOCAL_PATH = f"/mnt/d/TEMP/deberta/models/{MODEL_NAME}" if os.name == "posix" else rf"D:\TEMP\deberta\models\{MODEL_NAME}"

DEPLOYED_PATH = "/app/model"

MODEL_PATH = os.getenv(
    "MODEL_PATH",
    DEPLOYED_PATH if Path(DEPLOYED_PATH).exists() else LOCAL_PATH,
)
