## Installation
```
python -m venv venv && source venv/bin/activate   # Windows : venv\Scripts\activate
py -m venv venv  
py -m pip install --upgrade pip  
python -m pip install pandas        
pip install -r requirements.txt
python -m pip install flask pandas joblib scikit-learn python-dotenv    
python train.py      # génère models/namib_model.joblib
python app.py        # http://127.0.0.1:5000
```

## IA avec OpenRouter (Gemini)
Créer un fichier .env à partir de .env.example.
regenere cle gimini api 
## Structure
`app.py` API Flask · `train.py` entraînement · `services/` assistant, mission, alertes · `static/` PWA (JS, CSS, SW) · `data/` questions.csv, faq.json
## Limites
Données de capteurs simulées ; consignes médicales générales à faire valider ; hassaniya à ajouter via `kw` de `faq.json`.

## Questions libres
Ordre de décision : conversation locale → intention de mission → LLM si configuré → refus honnête. La clé reste côté serveur et ne doit jamais être ajoutée au navigateur.
