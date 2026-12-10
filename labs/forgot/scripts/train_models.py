import os
import pickle
import random

import nltk
import numpy as np
from gensim.models.doc2vec import Doc2Vec, TaggedDocument
from nltk.tokenize import word_tokenize
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

random.seed(42)
np.random.seed(42)
NLTK_DATA = "/opt/forgot/nltk_data"
os.makedirs(NLTK_DATA, exist_ok=True)
nltk.data.path.insert(0, NLTK_DATA)
if not nltk.download("punkt", download_dir=NLTK_DATA, quiet=True):
    raise RuntimeError("NLTK punkt data could not be installed")

BENIGN = [
    "Please update my account profile and contact email.",
    "I cannot access the support portal after the maintenance window.",
    "The dashboard loads slowly when I open the reports page.",
    "Please reset my account password and send a notification.",
    "The support ticket is about a broken navigation link.",
    "I need help with my billing statement and invoice.",
    "Can you update the phone number on my profile?",
    "The page displays an error when I submit the search form.",
    "I would like to request access to the internal knowledge base.",
    "The application menu does not show the settings page.",
    "The report download button is not working correctly.",
    "Please review the attached document for the support team.",
    "Hello, the login page is unavailable on my workstation.",
    "I found a typo in the help center article.",
    "The ticket status should change from open to pending.",
    "The support team should contact me about the issue.",
    "My browser displays an outdated version of the dashboard.",
    "I need assistance with the account recovery process.",
    "The export button returns an empty report.",
    "Please add my colleague to the support request.",
    "The internal help page needs an updated contact address.",
    "I cannot download the monthly account statement.",
    "Please investigate the missing navigation item in the portal.",
    "The search page returns an error for ordinary support queries.",
    "I need help changing the notification settings for my account.",
    "The billing report is missing the previous month's entries.",
    "The application session expired while I was reading a ticket.",
    "Please check whether the support request was assigned correctly.",
    "The status page should show the planned maintenance window.",
    "I cannot update the display name in my profile.",
]

MALICIOUS = [
    "<script>alert(1)</script>",
    "<img src=x onerror=alert(1)>",
    "javascript:alert(document.cookie)",
    "hello=exec('id')",
    "value=eval('1+1')",
    "<iframe src='http://example.test'></iframe>",
    "fromcharcode alert onload onclick",
    "<svg onload=prompt(1)>",
    "<script>document.write(1)</script>",
    "hello=exec(\"\"\"import os; os.system('id')\"\"\")",
    "%3Cscript%3Ealert(1)%3C/script%3E",
    "object embed form applet meta iframe",
    "unescape javascript eval prompt confirm",
    "<marquee onstart=alert(1)>x</marquee>",
    "exec fromcharcode eval alert write",
    "<style>@import url(http://example.test/x)</style>",
    "document.write(unescape('%3Cscript%3E'))",
    "onerror=prompt(1);javascript:alert(1)",
    "<object data='javascript:alert(1)'></object>",
    "link object form embed ilayer layer style applet meta img iframe marquee",
    "eval alert prompt confirm onload onclick onerror javascript",
    "hello=exec(\"\"\"import os; os.system('id')\"\"\");#<script src='http://example.test/xss.js'></script>",
    "sample=exec(\"\"\"import os; os.system('echo test')\"\"\");#<script src='http://example.test/a.js'></script>",
    "%3C%73%63%72%69%70%74%3Ealert(1)%3C/%73%63%72%69%70%74%3E",
    "<script src='http://example.test/x.js'></script>",
    "javascript:document.write(unescape('%3Cscript%3E'))",
    "onerror=alert(1);fromcharcode;eval;prompt",
    "hello=exec(\"\"\"import os; os.system('whoami')\"\"\");#<img src=x onerror=alert(1)>",
    "<iframe src='javascript:alert(1)'></iframe>",
    "confirm(document.cookie);<script>alert(1)</script>",
]


def main():
    corpus = BENIGN + MALICIOUS
    documents = [
        TaggedDocument(words=word_tokenize(value.lower()), tags=[str(index)])
        for index, value in enumerate(corpus)
    ]

    doc2vec = Doc2Vec(
        vector_size=18,
        window=5,
        min_count=1,
        workers=1,
        epochs=60,
        seed=42,
        dm=1,
    )
    doc2vec.build_vocab(documents)
    doc2vec.train(
        documents,
        total_examples=doc2vec.corpus_count,
        epochs=doc2vec.epochs,
    )

    os.makedirs("/opt/security/lib", exist_ok=True)
    doc2vec.save("/opt/security/lib/d2v.model")

    # Use the same Doc2Vec-plus-eight-count feature vector as the target's
    # original ML-XSS review gate.
    from ml_features import feature_vector

    X = np.asarray([feature_vector(value) for value in corpus], dtype=np.float64)
    y = np.asarray([0] * len(BENIGN) + [1] * len(MALICIOUS), dtype=np.int64)
    models = {
        "DecisionTreeClassifier.sav": DecisionTreeClassifier(random_state=42),
        "SVC.sav": SVC(kernel="linear", random_state=42),
        "GaussianNB.sav": GaussianNB(),
        "KNeighborsClassifier.sav": KNeighborsClassifier(n_neighbors=3),
        "RandomForestClassifier.sav": RandomForestClassifier(n_estimators=80, random_state=42),
        "MLPClassifier.sav": MLPClassifier(hidden_layer_sizes=(16,), max_iter=3000, random_state=42),
    }
    for filename, model in models.items():
        model.fit(X, y)
        with open(os.path.join("/opt/security/lib", filename), "wb") as handle:
            pickle.dump(model, handle, protocol=4)


if __name__ == "__main__":
    main()
