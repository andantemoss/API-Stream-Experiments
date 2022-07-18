from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.templating import Jinja2Templates
import uvicorn
import cv2
import websockets
from typing import List

app = FastAPI()


templates = Jinja2Templates(directory="templates")

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def send_personal_bytes(self, givenbytes: bytes, websocket: WebSocket):
        await websocket.send_bytes(givenbytes)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.get('/')
def index(request: Request):
    return templates.TemplateResponse("websocket.html", {"request": request})

@app.websocket("/ws")
async def video_feed(websocket: WebSocket):
    # await websocket.accept()
    await manager.connect(websocket)
    
    try:
        # camera = cv2.VideoCapture(0)
        camera = cv2.VideoCapture("car.mp4")
        
        while True:
            success, frame = camera.read()
            # camera.set(cv2.CAP_PROP_POS_FRAMES, 14)

            # fps = camera.get(cv2.CAP_PROP_FPS)
            # print(f"FPS: {fps}", end="\r")
            if not success:
                break
            else:
                ret, buffer = cv2.imencode('.jpg', frame)
                # await websocket.send_bytes(buffer.tobytes())  
                await manager.send_personal_bytes(buffer.tobytes(), websocket)

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print("Client disconnected with this error")   
    except websockets.exceptions.ConnectionClosedError: 
        manager.disconnect(websocket)

        print("Client disconnected with another error")   

    
 
if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000, debug=True)
