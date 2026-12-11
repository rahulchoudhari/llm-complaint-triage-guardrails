"""Score the tuned classical router (B1 winner, C = 10) on the personal eval-40 and log it to MLflow.

Same split and settings as the notebook. No LLM calls.
Usage: python score_tuned_eval40.py
"""
import mlflow
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

SEED = 42

df = pd.read_csv("halden_data_pack/halden_sample.csv")
train, test = train_test_split(df, test_size=0.2, stratify=df.desk, random_state=SEED)
ev = pd.read_csv("eval40.csv")

model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2),
                      LogisticRegression(C=10.0, max_iter=1000))
model.fit(train.narrative, train.desk)
pred = model.predict(ev.narrative)

metrics = {"accuracy": accuracy_score(ev.desk, pred),
           "macro_f1": f1_score(ev.desk, pred, average="macro"),
           "misroutes_per_1000": (ev.desk != pred).mean() * 1000}

mlflow.set_experiment("halden-router")
with mlflow.start_run(run_name="B1-C10-eval40"):
    mlflow.log_params({"model": "classical C=10", "ngram_range": (1, 2), "min_df": 2,
                       "scored_on": "eval-40", "seed": SEED})
    mlflow.log_metrics(metrics)

print({k: round(v, 3) for k, v in metrics.items()})
