"""Règles d'alertes (trilingues)."""
def get_alerts(s):
    a = []
    if s["snake"]: a.append(("danger", {"en": "Snake detected near camp", "fr": "Serpent détecté près du camp", "ar": "ثعبان قرب المخيم"}))
    if s["storm"]: a.append(("danger", {"en": "Storm imminent: return to camp", "fr": "Orage imminent : rentrez au camp", "ar": "عاصفة وشيكة: عُد إلى المخيم"}))
    if s["temp"] >= 45: a.append(("danger", {"en": "Heatstroke risk: postpone departure", "fr": "Risque de coup de chaleur : reportez le départ", "ar": "خطر ضربة شمس: أجّل الانطلاق"}))
    if s["water"] < 5: a.append(("warn", {"en": "Water below 5 L", "fr": "Eau inférieure à 5 L", "ar": "الماء أقل من 5 لترات"}))
    if s["battery"] < 30: a.append(("warn", {"en": "Low battery", "fr": "Batterie faible", "ar": "بطارية ضعيفة"}))
    return [{"level": l, "msg": m} for l, m in a]
