"""État simulé de la mission (capteurs, check-list)."""
STATE = {"temp": 44, "hum": 12, "wind": 25, "water": 6, "battery": 78, "robot": 64,
         "link": "OK", "snake": False, "storm": False}
DONE = {"radio": True, "phone": False, "beacon": True, "food": True, "kit": False, "cables": False}

def get_state():
    s = dict(STATE)
    s.update(done=sum(DONE.values()), total=len(DONE), todo=len(DONE) - sum(DONE.values()))
    return s

def set_state(d):
    for k in STATE:
        if k in d and type(d[k]) == type(STATE[k]):
            STATE[k] = d[k]
