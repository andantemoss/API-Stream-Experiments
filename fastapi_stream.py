import cv2
import uvicorn
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse
import sys
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
# camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
# camera = cv2.VideoCapture(0)
camera = cv2.VideoCapture("car.mp4")

templates = Jinja2Templates(directory="templates")

last_time = datetime.now()

origins = [
    "http://localhost",
    "http://127.0.0.1",
    "http://127.0.0.1:8000",
    "http://localhost:54812"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def gen_frames():
    framesplayed = 0
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter('output.avi', fourcc, 30.0, (1280, 780))

    while camera.isOpened():
        success, frame = camera.read()
        
        out.write(frame)
        framesplayed += 1
        camera.set(cv2.CAP_PROP_FPS, 29.95)
        # print("FPS: ", framesplayed/(datetime.now()-last_time).total_seconds(), end="\r")
        # print(camera.get(cv2.CAP_PROP_FPS), end="\r")

        if not success:
            break
        else:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    camera.release()
    out.release()

@app.get('/')
async def index(request: Request):
    print("REQ MADE")
    return templates.TemplateResponse("index.html", {"request": request})

@app.get('/video_feed')
async def video_feed():
    return StreamingResponse(gen_frames(), media_type='multipart/x-mixed-replace; boundary=frame')

@app.get('/talktoflutter')
async def talktoflutter(request: Request):
    return {"Hello": "FastAPI framework, high performance, easy to learn, fast to code, ready for production"}

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000, debug=True)