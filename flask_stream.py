import os
from flask import Flask, render_template, Response
import cv2 
import time
import random
from datetime import datetime

app = Flask(__name__)

# camera = cv2.VideoCapture(0)
camera = cv2.VideoCapture("car.mp4")

class Camera(object):
    video_source = 0

    def __init__(self):
        super(Camera, self).__init__()
        self.last_time = datetime.now()
        self.framesplayed = 0

    # @staticmethod
    def frames(self):
        
        # if not camera.isOpened():
        #     raise RuntimeError('Could not start camera.')
        while True:
            # read current frame
            _, img = camera.read()

            self.framesplayed += 1
            # time.sleep(0.01)
            # print("FPS: ", self.framesplayed/(datetime.now()-self.last_time).total_seconds(), end="\r")
            

            # encode as a jpeg image and return it
            by = cv2.imencode('.jpg', img)[1].tobytes()
            return by

class StaticCamera(object):
    def __init__(self):
        self.listofframes = [open(os.path.join('static', f), 'rb').read() for f in os.listdir("static/")]

    def frames(self):

        return self.listofframes[random.randint(0, 2)]

@app.route('/')
def index():
    """Video streaming home page."""
    return render_template('index.html')


def gen(camera):
    """Video streaming generator function."""
    
    while True:
        frame = camera.frames()
        yield (b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/video_feed')
def video_feed():
    """Video streaming route. Put this in the src attribute of an img tag."""
    return Response(gen(Camera()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    app.run(host='127.0.0.1', debug=True)