"""Entraîne un classifieur d'intentions léger (TF-IDF + régression logistique)."""
import os, joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import cross_val_score
df = pd.read_csv("data/questions.csv")
model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                      LogisticRegression(max_iter=1000, C=10))
print("Accuracy 5-fold: %.1f%%" % (100 * cross_val_score(model, df.question, df.intent, cv=5).mean()))
model.fit(df.question, df.intent)
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/namib_model.joblib", compress=3)
print("Modèle:", round(os.path.getsize("models/namib_model.joblib") / 1024, 1), "Ko")
