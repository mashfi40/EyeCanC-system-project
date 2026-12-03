# EyeCanC 👁️

**Your Fatigue, Our Concern**

EyeCanC is a drowsiness detection web app. It watches a person's eyes through a camera or a video, classifies them as **open** or **closed** with a deep learning model, and sounds an alarm when the eyes stay closed.

![EyeCanC detecting open and closed eyes](docs/demo.gif)

[Watch the full demo video](eyecanc/WhatsApp%20Video%202023-11-28%20at%2004.24.03.mp4)

## Features

- Register and log in with email and password
- **Webcam detection** in the browser
- **External camera detection** from an IP camera, such as a phone
- **Video upload detection** for recorded files
- **Video meetings** (create or join a room) with detection available from the call page, for online classes

## How it works

1. Capture frames from a camera or video.
2. Find the face and eyes with OpenCV Haar cascades.
3. Resize each eye region to 80×80 and classify it with the model.
4. Raise the score when eyes are closed and lower it when they are open.
5. Play an alarm when the score goes above 15 (live webcam and external camera).

| System overview | Detection flow |
|---|---|
| ![System overview](Cam%20Based%20Scenario.png) | ![Detection flow](Cam%20Based%20Scenario%20%282%29.png) |

| User workflow | Use cases |
|---|---|
| ![User workflow](work.png) | ![Use case diagram](use%20case.png) |

## Tech stack

| Area | Tools |
|---|---|
| Web | Django 4.2.7, SQLite, HTML, CSS |
| Model | TensorFlow / Keras, InceptionV3 |
| Vision and audio | OpenCV, NumPy, pygame |
| Video calls | ZEGOCLOUD UIKit |

## Dataset

The model uses eye images from the [MRL Eye Dataset](https://mrl.cs.vsb.cz/eyedataset.html): infrared images from 37 people.

![Sample training images](docs/eye_samples.png)

| Split | Open | Closed | Total |
|---|---|---|---|
| Train (includes validation) | 39,342 | 39,514 | 78,856 |
| Test | 3,610 | 2,432 | 6,042 |

20% of the training folder is held out for validation. Some people appear in both the train and test folders, so the test set is not subject-independent.

File names encode the labels (see [annotation.txt](Eye_data/annotation.txt)):

```
s0001_00123_0_0_0_0_0_01.png
subject _ image _ gender _ glasses _ eye state _ reflections _ lighting _ sensor
```

## Model

- InceptionV3 pretrained on ImageNet, with its layers frozen
- Added layers: Flatten → Dense(64, ReLU) → Dropout(0.5) → Dense(2, softmax)
- Input 80×80×3; output classes `Closed` (0) and `Open` (1)
- Adam optimizer, categorical cross-entropy, batch size 8, 5 epochs
- Augmentation: rotation, shear, zoom and shifts

Best checkpoint (lowest validation loss, epoch 1):

| Validation accuracy | Validation loss |
|---|---|
| 92.81% | 0.1789 |

Test set results are not recorded in the notebook.

## Project structure

```
EyeCanC-system-project/
├── eyecanc/                  # Django project
│   ├── manage.py
│   ├── eyecanc/              # settings and root URLs
│   ├── eyecanc_app/          # views, forms, URLs, templates, static files
│   └── *.mp4                 # demo and sample videos
├── Eye_data/
│   ├── data_ready.ipynb      # sorts raw images into Open / Closed
│   ├── model.ipynb           # model training
│   ├── project.ipynb         # standalone webcam detection
│   ├── prepared_data/        # train/ and test/ images
│   ├── annotation.txt        # file name format
│   ├── pupil.txt             # pupil point annotations
│   └── stats_2018_01.ods     # dataset statistics
├── models/model.h5           # trained model
├── main.ipynb                # standalone webcam detection
├── alarm (1).wav             # alarm sound
└── docs/                     # README images
```

## Getting started

### Requirements

Python 3.11, a webcam and speakers. Run the app on the same computer as the camera.

### Installation

```bash
git clone https://github.com/mashfi40/EyeCanC-system-project.git
cd EyeCanC-system-project
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install django==4.2.7 tensorflow==2.15.* opencv-python numpy pygame
```

### Set your local paths

The code contains absolute Windows paths. Before running, edit `eyecanc/eyecanc_app/views.py`:

- the model path (`load_model(...)`) → your copy of `models/model.h5`
- every `mixer.Sound(...)` path → your copy of `alarm (1).wav`
- the camera URL in `external()` → your IP camera's address

### Run

```bash
cd eyecanc
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/, sign up, and choose a detection mode. In the OpenCV pop-up window, press `q` to quit.

## Known limitations

- Video upload mode resets the score on every frame, so its alarm does not trigger. It also labels both predictions as "closed" and does not handle the end of the video.
- Upload and meeting-page detection open a window on the computer running the server.
- Paths and the IP camera address are hardcoded.
- The model is trained on infrared eye crops, so results on ordinary colour webcams may differ.
- This is an academic prototype with development settings. Do not deploy it as is or rely on it for safety.

## Future work

- Move paths and keys into environment variables
- Fix video upload scoring
- Report test accuracy with a subject-independent split
- Run detection in the browser or stream it for remote users

## Acknowledgements

- [MRL Eye Dataset](https://mrl.cs.vsb.cz/eyedataset.html), Media Research Lab, VSB – Technical University of Ostrava
- OpenCV Haar cascades, InceptionV3 and ZEGOCLOUD UIKit
