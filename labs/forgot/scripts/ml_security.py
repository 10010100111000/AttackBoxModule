#!/opt/forgot/venv/bin/python
import pickle
import sys
sys.path.insert(0, "/opt/forgot/scripts")
from ml_features import feature_vector
import mysql.connector
import numpy as np
from tensorflow.python.tools.saved_model_cli import preprocess_input_exprs_arg_string

WEIGHTS=(.175,.15,.05,.075,.25,.30)
def main():
    names=("DecisionTreeClassifier.sav","SVC.sav","GaussianNB.sav","KNeighborsClassifier.sav","RandomForestClassifier.sav","MLPClassifier.sav")
    models=[]
    for name in names:
        with open("/opt/security/lib/"+name,"rb") as handle:
            models.append(pickle.load(handle))
    conn=mysql.connector.connect(host="127.0.0.1",database="app",user="diego",password="dCb#1!x0%gjq")
    try:
        cursor=conn.cursor()
        cursor.execute("SELECT reason FROM escalate ORDER BY id")
        records=[row[0] for row in cursor.fetchall()]
    finally:
        conn.close()
    if not records:
        return
    features=np.asarray([feature_vector(item) for item in records],dtype=np.float64)
    predictions=[model.predict(features) for model in models]
    for index,record in enumerate(records):
        score=sum(weight*int(pred[index]) for weight,pred in zip(WEIGHTS,predictions))
        if score>=0.5:
            try:
                preprocess_input_exprs_arg_string(record,safe=False)
            except Exception:
                pass

if __name__=="__main__":
    main()
