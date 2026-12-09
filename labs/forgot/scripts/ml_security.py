#!/opt/forgot/venv/bin/python
import pickle
import sys
import threading

import mysql.connector
import numpy as np
from tensorflow.python.tools.saved_model_cli import preprocess_input_exprs_arg_string

sys.path.insert(0, "/opt/forgot/scripts")
from ml_features import feature_vector

WEIGHTS = (0.175, 0.15, 0.05, 0.075, 0.25, 0.30)


def main():
    names = (
        "DecisionTreeClassifier.sav",
        "SVC.sav",
        "GaussianNB.sav",
        "KNeighborsClassifier.sav",
        "RandomForestClassifier.sav",
        "MLPClassifier.sav",
    )
    models = []
    for name in names:
        with open("/opt/security/lib/" + name, "rb") as handle:
            models.append(pickle.load(handle))

    connection = mysql.connector.connect(
        host="127.0.0.1",
        database="app",
        user="diego",
        password="dCb#1!x0%gjq",
    )
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT reason FROM escalate")
        data = [row[0] for row in cursor.fetchall()]
    finally:
        connection.close()

    if not data:
        return

    features = np.asarray(
        [feature_vector(record) for record in data],
        dtype=np.float64,
    )
    predictions = [model.predict(features) for model in models]

    def assess_data(index):
        score = sum(
            weight * int(prediction[index])
            for weight, prediction in zip(WEIGHTS, predictions)
        )
        if score >= 0.5:
            try:
                # Preserve the original vulnerable TensorFlow 2.6.3 call.
                preprocess_input_exprs_arg_string(data[index], safe=False)
            except Exception:
                pass

    threads = []
    for index in range(len(features)):
        thread = threading.Thread(target=assess_data, args=(index,))
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()


if __name__ == "__main__":
    main()
