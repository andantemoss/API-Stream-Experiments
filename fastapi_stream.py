import cv2
import uvicorn
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse
import sys
from datetime import datetime

app = FastAPI()
# camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
# camera = cv2.VideoCapture(0)
camera = cv2.VideoCapture("car.mp4")

templates = Jinja2Templates(directory="templates")

last_time = datetime.now()


async def gen_frames():
    framesplayed = 0
    while True:
        success, frame = camera.read()
        
        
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

@app.get('/')
async def index(request: Request):
    print("REQ MADE")
    return templates.TemplateResponse("index.html", {"request": request})

@app.get('/video_feed')
async def video_feed():
    return StreamingResponse(gen_frames(), media_type='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    uvicorn.run(app, host='127.0.0.1', port=8000, debug=True)