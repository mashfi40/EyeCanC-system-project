from django.shortcuts import render, redirect
from .forms import RegisterForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import StreamingHttpResponse
from django.conf import settings

import cv2
import os
import tensorflow as tf
from tensorflow.keras.models import load_model
import numpy as np
from pygame import mixer

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
model = load_model(r'E:\\3-2\\System Project\\sleepy awake\\models\\model.h5')


# Create your views here.
def index(request):
    return render(request, 'index.html')
    
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'login.html', {'success': "Registration successful. Please login."})
        else:
            error_message = form.errors.as_text()
            return render(request, 'register.html', {'error': error_message})
    return render(request, 'register.html')

def login_view(request):
    if request.method=="POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect("/dashboard")
        else:
            return render(request, 'login.html', {'error': "Invalid credentials. Please try again."})

    return render(request, 'login.html')

@login_required
def dashboard(request):
    return render(request, 'dashboard.html', {'name': request.user.first_name})

@login_required
def call(request):
    return render(request, 'call.html', {'name': request.user.first_name})

@login_required
def join_room(request):
        if request.method == 'POST':
            roomID = request.POST['roomID']
            return redirect("/meeting?roomID=" + roomID)
        return render(request, 'joinroom.html')

    
    
@login_required
def direct(request):
    return render(request, 'direct.html')

@login_required
def videocall(request):
    
    return render(request, 'videocall.html', {'name': request.user.first_name + " " + request.user.last_name})

@login_required
def logout_view(request):
    logout(request)
    return redirect("/login")


@login_required
def detect_drowsiness(request):
    mixer.init()
    sound = mixer.Sound(r'E:\\3-2\\System Project\\sleepy awake\\alarm (1).wav')
    cap = cv2.VideoCapture(0)
    

    def detect():
        Score = 0
        while True:
            ret, frame = cap.read()
            height, width = frame.shape[0:2]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=3)
            eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=1)

            cv2.rectangle(frame, (0, height - 50), (200, height), (0, 0, 0), thickness=cv2.FILLED)

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, pt1=(x, y), pt2=(x + w, y + h), color=(255, 0, 0), thickness=3)

            for (ex, ey, ew, eh) in eyes:
                # Preprocessing steps
                eye = frame[ey:ey + eh, ex:ex + ew]
                eye = cv2.resize(eye, (80, 80))
                eye = eye / 255
                eye = eye.reshape(80, 80, 3)
                eye = np.expand_dims(eye, axis=0)
                # Model prediction
                prediction = model.predict(eye)

                # Drowsiness detection logic
                if prediction[0][0] > 0.30:
                    cv2.putText(frame,'closed',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)
                    cv2.putText(frame,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)
                    Score = Score + 1
                    if Score > 15:
                        try:
                            sound.play()
                        except:
                            pass

                elif prediction[0][1] > 0.90:
                    cv2.putText(frame,'open',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)      
                    cv2.putText(frame,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)
                    Score = Score - 1
                    if Score < 0:
                        Score = 0

            ret, jpeg = cv2.imencode('.jpg', frame)
            
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n\r\n')

     
    return StreamingHttpResponse(detect(), content_type='multipart/x-mixed-replace; boundary=frame')
@login_required
def upload(request):
    return render(request, 'upload.html')


@login_required
def detect_video(request):
    
    if request.method == 'POST' and request.FILES['video']:
        uploaded_video = request.FILES['video']
        video_path = os.path.join(settings.MEDIA_ROOT, uploaded_video.name)
        with open(video_path, 'wb') as video_file:
            for chunk in uploaded_video.chunks():
                video_file.write(chunk)
        mixer.init()
        sound = mixer.Sound(r'E:\\3-2\\System Project\\sleepy awake\\alarm (1).wav')
        cap = cv2.VideoCapture(video_path)
        while True:
                    Score =0
                    ret, frame = cap.read()
                    resized = cv2.resize(frame,(500,350))
                    height, width = resized.shape[0:2]
                    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
                    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=3)
                    eyes = eye_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=1)

                    cv2.rectangle(resized, (0, height - 50), (200, height), (0, 0, 0), thickness=cv2.FILLED)

                    for (x, y, w, h) in faces:
                        cv2.rectangle(resized, pt1=(x, y), pt2=(x + w, y + h), color=(255, 0, 0), thickness=3)

                    for (ex, ey, ew, eh) in eyes:
                        # Preprocessing steps
                        eye = resized[ey:ey + eh, ex:ex + ew]
                        eye = cv2.resize(eye, (80, 80))
                        eye = eye / 255
                        eye = eye.reshape(80, 80, 3)
                        eye = np.expand_dims(eye, axis=0)
                        # Model prediction
                        prediction = model.predict(eye)

                        # Drowsiness detection logic
                        if prediction[0][0] > 0.50:
                            cv2.putText(resized,'closed',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                                    thickness=1,lineType=cv2.LINE_AA)
                            cv2.putText(resized,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                                    thickness=1,lineType=cv2.LINE_AA)
                            Score = Score + 1
                            if Score > 3:
                                try:
                                    sound.play()
                                except:
                                    pass

                        elif prediction[0][1] > 0.50:
                            cv2.putText(resized,'closed',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                                    thickness=1,lineType=cv2.LINE_AA)      
                            cv2.putText(resized,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                                    thickness=1,lineType=cv2.LINE_AA)
                            Score = Score - 1
                            if Score < 0:
                                Score = 0

                    cv2.imshow('frame',resized)
                    key = cv2.waitKey(1)
                    if key == ord("q"):
                        break
            
        cap.release()
        cv2.destroyAllWindows()
    return render(request, 'upload.html')

        
            

@login_required
def extern(request):
    return render(request, 'extern.html')

@login_required
def external(request):
    mixer.init()
    sound= mixer.Sound(r'E:\3-2\System Project\sleepy awake\alarm (1).wav')
    cap = cv2.VideoCapture('http://192.168.65.253:8080//video')
    Score = 0
    

    def detect():
        Score = 0
        while True:
            ret, frame = cap.read()
            resized = cv2.resize(frame,(400,300))
            height,width = resized.shape[0:2]
            gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
            faces= face_cascade.detectMultiScale(gray, scaleFactor= 1.2, minNeighbors=3)
            eyes= eye_cascade.detectMultiScale(gray, scaleFactor= 1.1, minNeighbors=1)
            
            cv2.rectangle(resized, (0,height-50),(200,height),(0,0,0),thickness=cv2.FILLED)
            
            for (x,y,w,h) in faces:
                cv2.rectangle(resized, pt1=(x, y), pt2=(x + w, y + h), color=(255, 0, 0), thickness=3)
                
            for (ex,ey,ew,eh) in eyes:
                #cv2.rectangle(frame,pt1=(ex,ey),pt2=(ex+ew,ey+eh), color= (255,0,0), thickness=3 )
                
                # preprocessing steps
                eye= resized[ey:ey+eh,ex:ex+ew]
                eye= cv2.resize(eye,(80,80))
                eye= eye/255
                eye= eye.reshape(80,80,3)
                eye= np.expand_dims(eye,axis=0)
                # preprocessing is done now model prediction
                prediction = model.predict(eye)
                
                # if eyes are closed
                if prediction[0][0]>0.30:
                    cv2.putText(resized,'closed',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)
                    cv2.putText(resized,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)
                    Score=Score+1
                    if(Score>15):
                        try:
                            sound.play()
                        except:
                            pass
                    
                # if eyes are open
                elif prediction[0][1]>0.90:
                    cv2.putText(resized,'open',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)      
                    cv2.putText(resized,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                            thickness=1,lineType=cv2.LINE_AA)
                    Score = Score-1
                    if (Score<0):
                        Score=0

            ret, jpeg = cv2.imencode('.jpg', resized)
            
            
            yield (b'--resized\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n\r\n')

     
    return StreamingHttpResponse(detect(), content_type='multipart/x-mixed-replace; boundary=resized')


@login_required
def web(request):
    mixer.init()
    sound= mixer.Sound(r'E:\3-2\System Project\sleepy awake\alarm (1).wav')
    cap = cv2.VideoCapture(0)
    Score = 0
    while True:
        ret, frame = cap.read()
        resized = cv2.resize(frame,(500,350))
        height,width = resized.shape[0:2]
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
        faces= face_cascade.detectMultiScale(gray, scaleFactor= 1.2, minNeighbors=3)
        eyes= eye_cascade.detectMultiScale(gray, scaleFactor= 1.1, minNeighbors=1)
        
        cv2.rectangle(resized, (0,height-50),(200,height),(0,0,0),thickness=cv2.FILLED)
        
        for (x,y,w,h) in faces:
            cv2.rectangle(resized, pt1=(x, y), pt2=(x + w, y + h), color=(255, 0, 0), thickness=3)
            
        for (ex,ey,ew,eh) in eyes:
            #cv2.rectangle(frame,pt1=(ex,ey),pt2=(ex+ew,ey+eh), color= (255,0,0), thickness=3 )
            
            # preprocessing steps
            eye= resized[ey:ey+eh,ex:ex+ew]
            eye= cv2.resize(eye,(80,80))
            eye= eye/255
            eye= eye.reshape(80,80,3)
            eye= np.expand_dims(eye,axis=0)
            # preprocessing is done now model prediction
            prediction = model.predict(eye)
            
            # if eyes are closed
            if prediction[0][0]>0.30:
                cv2.putText(resized,'closed',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                        thickness=1,lineType=cv2.LINE_AA)
                cv2.putText(resized,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                        thickness=1,lineType=cv2.LINE_AA)
                Score=Score+1
                if(Score>15):
                    try:
                        sound.play()
                    except:
                        pass
                
            # if eyes are open
            elif prediction[0][1]>0.90:
                cv2.putText(resized,'open',(10,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                        thickness=1,lineType=cv2.LINE_AA)      
                cv2.putText(resized,'Score'+str(Score),(100,height-20),fontFace=cv2.FONT_HERSHEY_COMPLEX_SMALL,fontScale=1,color=(255,255,255),
                        thickness=1,lineType=cv2.LINE_AA)
                Score = Score-1
                if (Score<0):
                    Score=0
                
        print(Score)   
        cv2.imshow('frame',resized)
        key = cv2.waitKey(1)
        if key == ord("q"):
            break
            
    cap.release()
    cv2.destroyAllWindows()
    return render(request, 'videocall.html')
   