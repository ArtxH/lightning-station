from microdot import Microdot, Response
from microdot_websocket import with_websocket
from storage import load_events
from websocket_manager import clients
from ota import perform_update

app = Microdot()
Response.default_content_type = 'application/json'

@app.route('/api/lightning')
def lightning(request):
    return load_events()

@app.route('/api/update')
def update(request):
    perform_update()
    return {
        "success": True
    }

@app.route('/ws')
@with_websocket
async def websocket(request, ws):
    clients.append(ws)
    while True:
        await ws.receive()

@app.route('/')
def index(request):
    with open('/www/index.html') as f:
        return Response(
            body=f.read(),
            headers={
                'Content-Type': 'text/html'
            }
        )

@app.route('/style.css')
def css(request):
    with open('/www/style.css') as f:
        return Response(
            body=f.read(),
            headers={
                'Content-Type': 'text/css'
            }
        )

@app.route('/app.js')
def js(request):
    with open('/www/app.js') as f:
        return Response(
            body=f.read(),
            headers={
                'Content-Type': 'application/javascript'
            }
        )

def start():
    app.run(
        host='0.0.0.0',
        port=80,
        debug=True
    )