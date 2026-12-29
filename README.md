# Hand Gesture Control

Control the cursor, switch apps, scroll and move between Windows desktops with a webcam. Point to move the cursor and raise more fingers to swipe. The app switches automatically and runs locally without JARVIS, a microphone or an API key.

**Start in preview.** Watch the recognized action at the top of the mirrored video. Press **P** with the preview focused to enable live control. Press **P** again to pause. Preview keeps the camera on with desktop input and screenshots disabled.

## Windows quick start

Use 64-bit Python 3.11 and a webcam. Download and extract the repository ZIP or clone it with Git. Open PowerShell in the folder containing `main.py` and run the following commands.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

For later launches, run just the last command. On first use the app downloads the [MediaPipe Hand Landmarker](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task), checks its SHA-256 digest and caches it in `~/.hand-gesture-control/`. Tracking then works offline.

## Gesture guide

Keep one hand in view, palm facing the camera. Start with only your index finger extended. In live mode try clicking a blank area of the desktop first.

| Gesture | Action |
| --- | --- |
| Point with your index finger briefly | Move the primary display cursor |
| Pinch thumb and index, then release | Left-click |
| Hold the pinch while moving | Drag, then release to drop |
| Point, then touch thumb to middle finger | Right-click once per pinch |
| Two fingers left / right | Back / Forward |
| Two fingers up / down | Scroll up / down |
| Three fingers left / right | Previous / next window |
| Three fingers up or down | Save a screenshot |
| Four fingers left / right | Previous / next virtual desktop |
| Four fingers up / down | Task View / show or restore desktop |
| Index and little finger left / right, other fingers curled | Previous / next tab |
| Index and little finger up / down | Windows + Up / Down to maximize, restore or minimize |

Extend adjacent fingers starting with the index for ordinary swipes. Hold for about a fifth of a second and move your whole hand clearly in one direction. Relax between strokes. Point again to return to cursor control. A held pinch takes priority over swipes. Losing tracking releases a drag.

## Modes

Use these flags after `main.py` in the launch command.

| Option | Behaviour |
| --- | --- |
| No flags | Automatic switching in preview |
| `--live` | Enable desktop input immediately |
| `--mode swipes` | Two-, three- and four-finger swipes only |
| `--mode mouse` | Classic hand mouse with two-finger tab switching and open-palm window switching and sizing |
| `--mode core` | Rotate a dot sphere with one pinch. Change the distance between two pinches to zoom. This mode never sends desktop input. |
| `--camera 1` | Select camera 1 explicitly |
| `--check` | Load the model on a blank frame without using the webcam |

Press **Esc** or **Q** to exit with the preview focused. On Windows, Esc also stops live controls while another window is focused. Closing the preview releases the camera.

## Privacy and troubleshooting

- Frames are processed in memory. Screenshot gestures save all attached Windows displays as a PNG under `~/Pictures/Hand Gesture Screenshots/`. The app does not upload frames or screenshots. Other software might sync this folder.
- Anyone in camera view can trigger live controls. Pause before typing passwords or reviewing sensitive actions.
- Close other camera apps, check permissions, or try another camera. Automatic selection tries indices 0, 1 and 2.
- Increase `SCREEN_SMOOTHING` in `config.py` for shaky movement. For missed pinches, increase `PINCH_RATIO` slightly and keep it below `RELEASE_RATIO`. Restart after editing.
- Virtual desktop switching requires at least two desktops. Windows is the primary platform. Other platforms use PyAutoGUI for basic mouse actions and some shortcuts. Window-manager support varies.

## Testing and credits

Run `python -m unittest discover` to test simulated hand movements, shortcut sequences, tracking loss, drag release and mode switching. Run `python main.py --check` after installing dependencies. Neither test needs a camera.

Built on this project's original cursor and pinch controls with gestures adapted from [JARVIS](https://github.com/Mahadev2004/Jarvis-Ai-Model). The Core tracker is adapted from Sagar Tamang’s Ultron hand tracker under the [MIT license](SAGAR-ULTRON-LICENSE.txt).
