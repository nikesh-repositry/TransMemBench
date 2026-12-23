"""CPU embedding models. Switch the model with  --retriever <key>  or  --retriever custom:<huggingface-model-id>.

key           -> (huggingface id, dims, query prefix, document prefix)
Models that REQUIRE prefixes (e5) cannot be used inside Mem0/LangMem (their embedder hooks cannot tell queries from documents),
but they work in embedder_probe.py, which handles prefixes correctly."""
import numpy as np

EMBED_MODELS = {
    "minilm_en": ("sentence-transformers/all-MiniLM-L6-v2", 384, "", ""),
    "minilm_multi": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", 384, "", ""),
    "bge_m3": ("BAAI/bge-m3", 1024, "", ""),
    "e5_small": ("intfloat/multilingual-e5-small", 384, "query: ", "passage: "),
    "e5_base": ("intfloat/multilingual-e5-base", 768, "query: ", "passage: "),
}
_loaded, _vec_cache, _dims = {}, {}, {}


def resolve(key):
    """-> dict(name, dims, qp, dp). 'custom:<hf-id>' = any prefix-free sentence-transformers model."""
    if key in EMBED_MODELS:
        n, d, qp, dp = EMBED_MODELS[key]
        return dict(name=n, dims=d, qp=qp, dp=dp)
    if key.startswith("custom:") and len(key) > 7:
        return dict(name=key[7:], dims=None, qp="", dp="")
    raise SystemExit(f"Unknown embedder '{key}'. Use one of {list(EMBED_MODELS)} or custom:<huggingface-model-id>")


def require_prefix_free(key):
    r = resolve(key)
    if r["qp"] or r["dp"]:
        raise SystemExit(f"'{key}' needs query/passage prefixes, which Mem0 and LangMem cannot apply. "
                         f"Use minilm_en, minilm_multi, bge_m3 or custom:<prefix-free model>. (e5 works in embedder_probe.py.)")
    return r


def _model(name):
    from sentence_transformers import SentenceTransformer
    if name not in _loaded:
        _loaded[name] = SentenceTransformer(name, device="cpu")
    return _loaded[name]


def embed_dim(key):
    r = resolve(key)
    if r["dims"]:
        return r["dims"]
    if r["name"] not in _dims:
        _dims[r["name"]] = _model(r["name"]).get_sentence_embedding_dimension()
    return _dims[r["name"]]


class Embedder:
    def __init__(self, key):
        self.key, self.spec = key, resolve(key)
        self.model = _model(self.spec["name"])

    @property
    def dim(self):
        return self.model.get_sentence_embedding_dimension()

    def encode(self, texts, kind="doc"):
        pre = self.spec["qp"] if kind == "query" else self.spec["dp"]
        texts = [pre + t for t in texts]
        need = [t for t in dict.fromkeys(texts) if (self.key, t) not in _vec_cache]
        if need:
            vecs = self.model.encode(need, batch_size=32, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
            for t, v in zip(need, vecs):
                _vec_cache[(self.key, t)] = v
        return np.stack([_vec_cache[(self.key, t)] for t in texts])
