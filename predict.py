import re
import time
import urllib.parse
import warnings
from typing import Any, Dict, List, Optional, Tuple, Union

import onnxruntime as ort

# Optimum / Transformers compatibility shim for optimum 1.23.3
import transformers
import transformers.modeling_utils
import transformers.utils
import transformers.utils.hub
from huggingface_hub.file_download import http_get

for _mod in (transformers, transformers.utils, transformers.utils.hub):
    if not hasattr(_mod, "is_tf_available"):
        _mod.is_tf_available = lambda: False
    if not hasattr(_mod, "is_flax_available"):
        _mod.is_flax_available = lambda: False
    if not hasattr(_mod, "TF2_WEIGHTS_NAME"):
        _mod.TF2_WEIGHTS_NAME = "tf_model.h5"
    if not hasattr(_mod, "download_url"):
        _mod.download_url = http_get
    if not hasattr(_mod, "is_remote_url"):
        _mod.is_remote_url = lambda url: urllib.parse.urlparse(str(url)).scheme in ("http", "https")

if not hasattr(transformers.modeling_utils, "get_parameter_dtype"):
    transformers.modeling_utils.get_parameter_dtype = lambda m: (
        next(m.parameters()).dtype if hasattr(m, "parameters") else getattr(m, "dtype", None)
    )

from optimum.onnxruntime import ORTModelForTokenClassification  # noqa: E402
from transformers import AutoTokenizer, logging, pipeline  # noqa: E402

from config import MODEL_PATH  # noqa: E402
from lookup import CountryLookupEngine  # noqa: E402
from processing.mapper import map_entities  # noqa: E402
from regex import CUSTOM_PATTERN_RULES  # noqa: E402

warnings.filterwarnings("ignore")
logging.set_verbosity_error()
logging.get_logger("transformers.pipelines.base").setLevel(logging.CRITICAL)


class FinbertPredictor:
    """
    High-performance ONNX Runtime inference engine for fine-tuned DeBERTa-v3 NER.
    Extracts entities: GOODS, VESSEL, AIRCRAFT, ORG, PERSON, ADDRESS, REFERENCE,
    and fuses them with deterministic regex and country lookup rules.
    """

    def __init__(
        self,
        model_path: str = MODEL_PATH,
        num_threads: int = 6,
        batch_size: int = 16,
        provider: Optional[str] = None,
    ):
        self.model_path = model_path
        self.num_threads = num_threads
        self.batch_size = batch_size

        if provider is None:
            available = ort.get_available_providers()
            provider = "OpenVINOExecutionProvider" if "OpenVINOExecutionProvider" in available else "CPUExecutionProvider"
        self.provider = provider

        # 1. Configure High-Performance ONNX Session Options
        self.session_options = ort.SessionOptions()
        self.session_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.session_options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        self.session_options.intra_op_num_threads = self.num_threads
        self.session_options.inter_op_num_threads = 1
        self.session_options.enable_cpu_mem_arena = True
        self.session_options.enable_mem_pattern = True

        # 2. Load ONNX Model via Optimum
        self.model = ORTModelForTokenClassification.from_pretrained(
            self.model_path,
            provider=self.provider,
            session_options=self.session_options,
        )

        # 3. Load Tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)

        # 4. Build Token-Classification Pipeline with native BIO aggregation
        self.pipe = pipeline(
            "token-classification",
            model=self.model,
            tokenizer=self.tokenizer,
            aggregation_strategy="simple",
        )

        # 5. Initialize Rules and Lookup Engines
        self.country_lookup = CountryLookupEngine()


    @staticmethod
    def preprocess_text(text: str) -> str:
        """
        Pre-normalizes delimiters for optimal tokenization:
        1. Pads touching key=value pairs with spaces (Passport=XYZ -> Passport = XYZ).
        2. Pads multiple consecutive slashes (//POL -> // POL).
        3. Collapses redundant whitespace.
        """
        if not text or not str(text).strip():
            return ""
        t = re.sub(r"\s*=\s*", " = ", str(text))
        t = re.sub(r"//+", r" // ", t)
        return re.sub(r"\s+", " ", t).strip()

    def _extract_ml_spans(self, text: str, min_confidence: float = 0.55) -> List[Dict[str, Any]]:
        """Extracts ML spans using DeBERTa-v3 with adjusted exact character boundaries."""
        if not text or not text.strip():
            return []

        raw_spans = self.pipe(text)
        ml_entities = []

        for r in raw_spans:
            raw_tag = r.get("entity_group", r.get("entity", "UNKNOWN"))
            label = re.sub(r"^[BI]-", "", raw_tag)
            if label == "O":
                continue

            score = round(float(r.get("score", 0.0)), 4)
            if score < min_confidence:
                continue

            start = r.get("start")
            end = r.get("end")
            if start is None or end is None:
                continue

            raw_slice = text[start:end]
            val = raw_slice.strip(" \t\n\r,;:—/|=.")
            if not val:
                continue

            # Adjust offsets to match stripped span exactly
            l_strip = len(raw_slice) - len(raw_slice.lstrip(" \t\n\r,;:—/|=."))
            adj_start = start + l_strip
            adj_end = adj_start + len(val)

            # Merge split subwords outward to full word boundaries
            while adj_start > 0 and (text[adj_start - 1].isalnum() or text[adj_start - 1] in "_-"):
                adj_start -= 1
            while adj_end < len(text) and (text[adj_end].isalnum() or text[adj_end] in "_-"):
                adj_end += 1
            while adj_start < adj_end and text[adj_start] == "-":
                adj_start += 1
            while adj_end > adj_start and text[adj_end - 1] == "-":
                adj_end -= 1

            val = text[adj_start:adj_end]
            if not any(ch.isalnum() for ch in val):
                continue

            ml_entities.append({
                "entity": label,
                "value": val,
                "confidence": score,
                "start": adj_start,
                "end": adj_end,
                "priority": 2,
            })

        return ml_entities

    def _extract_regex_spans(self, text: str) -> List[Dict[str, Any]]:
        """Extracts deterministic regex entities from CUSTOM_PATTERN_RULES."""
        regex_entities = []
        for rule in CUSTOM_PATTERN_RULES:
            ent_name = rule["entity"]
            pattern = rule["regex"]
            prio_str = rule.get("priority", "HIGH")
            prio_rank = 3 if prio_str == "HIGH" else (2 if prio_str == "MEDIUM" else 1)
            validator = rule.get("validator")
            context_keywords = rule.get("context_keywords")

            for match in re.finditer(pattern, text, re.IGNORECASE):
                val = match.group()
                s, e = match.start(), match.end()

                if validator and not validator(val):
                    continue

                if context_keywords:
                    window = text[max(0, s - 30) : min(len(text), e + 30)].lower()
                    if not any(kw.lower() in window for kw in context_keywords):
                        continue

                item = {
                    "entity": ent_name,
                    "value": val,
                    "confidence": 1.0,
                    "start": s,
                    "end": e,
                    "priority": prio_rank,
                }
                if rule.get("sub_type"):
                    item["sub_type"] = rule["sub_type"]
                regex_entities.append(item)

        return regex_entities

    def _extract_lookup_spans(self, text: str) -> List[Dict[str, Any]]:
        """Extracts geographic entities using the Rust Aho-Corasick CountryLookupEngine."""
        lookup_entities = []
        matches = self.country_lookup.find_countries(text)
        for m in matches:
            lookup_entities.append({
                "entity": m["entity"],
                "value": m["value"],
                "confidence": float(m.get("confidence", 1.0)),
                "start": m["start"],
                "end": m["end"],
                "priority": 2,
                "sub_type": m.get("sub_type", "COUNTRY"),
            })
        return lookup_entities

    def resolve_span_conflicts(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Resolves overlapping entity spans:
        1. Higher priority wins (Regex: 3, Lookup/ML: 2, Low Regex: 1).
        2. Ties broken by longer span length.
        3. Ties broken by higher confidence score.
        """
        candidates.sort(
            key=lambda x: (
                x.get("priority", 2),
                x["end"] - x["start"],
                x.get("confidence", 1.0),
            ),
            reverse=True,
        )

        accepted = []
        for cand in candidates:
            overlap = any(
                max(cand["start"], acc["start"]) < min(cand["end"], acc["end"])
                for acc in accepted
            )
            if not overlap:
                accepted.append(cand)

        accepted.sort(key=lambda x: x["start"])
        for item in accepted:
            item.pop("priority", None)
        return accepted

    def predict_pipeline(
        self,
        texts: Union[str, List[str]],
        min_confidence: float = 0.55,
    ) -> List[List[Dict[str, Any]]]:
        """Core batch prediction pipeline called by FastAPI and batch jobs."""
        results, _ = self.predict_pipeline_with_timing(texts, min_confidence=min_confidence)
        return results

    def predict_pipeline_with_timing(
        self,
        texts: Union[str, List[str]],
        min_confidence: float = 0.55,
    ) -> Tuple[List[List[Dict[str, Any]]], Dict[str, float]]:
        """Runs the hybrid pipeline and provides millisecond latency profiling."""
        if isinstance(texts, str):
            texts = [texts]

        t0 = time.perf_counter()
        batch_ml_spans = [self._extract_ml_spans(t, min_confidence=min_confidence) for t in texts]
        t1 = time.perf_counter()

        regex_time_total = 0.0
        postprocess_time_total = 0.0
        final_results = []

        for i, text in enumerate(texts):
            r0 = time.perf_counter()
            regex_spans = self._extract_regex_spans(text)
            lookup_spans = self._extract_lookup_spans(text)
            r1 = time.perf_counter()
            regex_time_total += r1 - r0

            p0 = time.perf_counter()
            all_spans = regex_spans + lookup_spans + batch_ml_spans[i]
            resolved = self.resolve_span_conflicts(all_spans)
            map_entities(resolved)
            p1 = time.perf_counter()
            postprocess_time_total += p1 - p0

            final_results.append(resolved)

        t2 = time.perf_counter()

        timing = {
            "normalization_ms": 0.0,
            "ml_inference_ms": round((t1 - t0) * 1000, 2),
            "regex_patterns_ms": round(regex_time_total * 1000, 2),
            "postprocess_ms": round(postprocess_time_total * 1000, 2),
            "total_pipeline_ms": round((t2 - t0) * 1000, 2),
        }

        return final_results, timing

    def predict(self, text: str, min_confidence: float = 0.55) -> List[Dict[str, Any]]:
        """Extracts entities for a single text input."""
        if not text or not str(text).strip():
            return []
        return self.predict_pipeline([text], min_confidence=min_confidence)[0]

    def predict_formatted(self, text: str, min_confidence: float = 0.55) -> str:
        """Extracts entities and formats as a clean comma-separated string."""
        entities = self.predict(text, min_confidence=min_confidence)
        if not entities:
            return ""
        return ", ".join([f"{e['entity']} - {e['value']}" for e in entities])


if __name__ == "__main__":
    predictor = FinbertPredictor()

    text = """Rahul Kumar Nair; Emerson No. 148 Piso 7, Mexico, D.F., 11570, Mexico Country: North Korea National ID: TEST-NID-66553541 CIN: TEST-CIN-79412 Passport: TEST-PPT-880006 Goods: Aluminum powder - Zirconium powder"""
    print("Text:", text)
    print("Entities:", predictor.predict_formatted(text))
