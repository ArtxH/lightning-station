import ujson
from config import MAX_EVENTS
FILE = "/data/events.json"
def load_events():
    try:
        with open(FILE, "r") as f:
            return ujson.loads(f.read())
    except:
        return []
# Save event
def save_event(event):
    events = load_events()
    events.append(event)
    if len(events) > MAX_EVENTS:
        events = events[-MAX_EVENTS:]
    with open(FILE, "w") as f:
        f.write(ujson.dumps(events))