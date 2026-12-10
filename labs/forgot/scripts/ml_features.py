import numpy as np
np.random.seed(42)
from urllib.parse import unquote
from gensim.models.doc2vec import Doc2Vec
from nltk.tokenize import word_tokenize
import nltk

nltk.data.path.insert(0, "/opt/forgot/nltk_data")
MODEL = Doc2Vec.load("/opt/security/lib/d2v.model")

TAGS = (
    "link", "object", "form", "embed", "ilayer", "layer",
    "style", "applet", "meta", "img", "iframe", "marquee",
)
METHODS = (
    "exec", "fromcharcode", "eval", "alert", "getelementsbytagname",
    "write", "unescape", "escape", "prompt", "onload", "onclick",
    "onerror", "onpage", "confirm",
)


def infer_embedding(tokens):
    # Gensim Doc2Vec inference is stochastic. Reset and restore the model RNG
    # so the six-model gate receives a stable vector for the same input.
    random_state = MODEL.random.get_state()
    try:
        MODEL.random.seed(42)
        return MODEL.infer_vector(tokens, epochs=120)
    finally:
        MODEL.random.set_state(random_state)


def feature_vector(value):
    tokens = word_tokenize(value.lower())
    embedding = infer_embedding(tokens)
    decoded = unquote(value)
    lowered = decoded.lower()

    feature1 = sum(lowered.count(token) for token in TAGS)
    feature2 = sum(lowered.count(token) for token in METHODS)
    feature3 = lowered.count(".js")
    feature4 = lowered.count("javascript")
    feature5 = len(lowered)
    feature6 = (
        lowered.count("script")
        + lowered.count("<script")
        + lowered.count("%3cscript")
        + lowered.count("%3c%73%63%72%69%70%74")
    )
    feature7 = (
        lowered.count("&") + lowered.count("<") + lowered.count(">")
        + lowered.count('"') + lowered.count("'") + lowered.count("/")
        + lowered.count("%") + lowered.count("*") + lowered.count(";")
        + lowered.count("+") + lowered.count("=") + lowered.count("%3C")
    )
    feature8 = lowered.count("http")

    return np.append(
        embedding,
        np.asarray(
            [feature1, feature2, feature3, feature4, feature5,
             feature6, feature7, feature8],
            dtype=np.float64,
        ),
    )
