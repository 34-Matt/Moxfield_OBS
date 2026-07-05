# Moxfield OBS

With friends around the world, it is not possible for us to play Magic the Gathering (MTG) in person.
We have moved to playing online, using [Moxfield](https://moxfield.com/), an MTG deck builder, and [OBS](https://obsproject.com/), a live streaming and video recording platform, to stream our games.
This repository is used to share some of the tools created to improve the quality of our streams.

## Installation

This project can be run through an executable or from the scripts in this repository.
Regardless of the method, the following will need to be setup.

### Tesseract Install

This is the backbone for grabbing text information from OBS frame data.

To install on a Windows machine, download the following executable from the [Tesseract page](https://github.com/UB-Mannheim/tesseract/wiki).
Once installed you will need to find the path to the tesseract directory on your machine. The default should be `C:\Program Files\Tesseract-OCR`.
This needs to be added to your Window's environment path.
Use the Windows Search to open `Edit the system environment variables` (`env` should be a shortcut to search for).
Click `Environment Variables`, select the path variable and press `Edit`, finally click `New` to create a new path variable and paste the path to the tesseract directory.
This will ensure that tesseract can be executed by the script.

![Environment Variable Editing](/img/PathEditting.png)

### OBS Install

You can download OBS from the [obs download page](https://obsproject.com/download).

### Moxfield Register

You can make a Moxfield account from the [register page](https://moxfield.com/account/register).
If you already have an account, [sign-in](https://moxfield.com/account/signin?redirect=/) and playtest a check.

### This Repository

Either unzip the executable or clone with repository.

If running the project from source, you will need to create a python environment with the necessary packages.
The list of packages have been provided in the `requirements.txt` file.

## Setup

To run the code, both OBS and a configuration file will need to be edited.

### OBS Setup

The simplest OBS environment for this code to operate needs two things.
First, it needs a dedicated scene to display the information
Second, the dedicated must contain a `Window Capture` and `Text` source.
More sources can be added to the scene, but the program needs these two sources to operate.
These these sources unique names, which will be referenced in the following section.

![OBS Scene Setup](/img/OBS_Setup.png)

The `Window Capture` source will capture the browser window running Moxfield.
Crop the display to only show the battlefield, this way you do not leak your hand to the other players.
The program will overwrite the text in the `Text` source, but will not adjust the properties of the text.
Select the font, size, color, etc. that your prefer.

Additionally, the OBS websocket needs to be running.
This can be setup with `Tools > Websocket Server Setup`.
Make sure that the websocket server is enabled and a password has been set for the websocket server.

![OBS Websocket Settings](/img/OBS_Websocket.png)

### Environment Config

Whether downloading the executable or the source, you will be provided with a `template.env` file.
Copy this file and save it as `.env`.
This file contains the information used by the program to operate.
Most of the variables will need to be set based on your setup.
Many of the variables will be set to a default value that should work across various devices, but should be adjust to optimize performance.
These values are:

* Host: The host that the OBS webserver is running on. If running on your own machine, this value should remain `localhost`.
* Port: The port that the OBS webserver is running on. By default, the port is `4455`.
* Password: The password to connect to the OBS webserver.
* MoxScene: The name of the scene from [OBS Setup](#obs-setup).
* MoxVideo: The name of the `Window Capture` source from [OBS Setup](#obs-setup).
* MoxText: The name of the `Text` source from [OBS Setup](#obs-setup).
* MoxVideoWidth: The width of the window from the `Window Capture` source.
* MoxVideoHeight: The height of the window from the `Window Capture` source.
* MoxRightHandPixel (optional): The number of pixels from the left of the screen to look for the hand size.
* MoxLeftDeckPixel (optional): The number of pixels from the right of the screen till the Library size is visible.
* MoxTopInfoPixel (optional): The number of pixels from the top of the screen till the information about the hand, library, graveyard, and exile is visible.
* MoxInfoPixelHeight (optional): The height of the information row in pixels.
* SleepInterval: How many seconds to wait before the next update cycle.
* Verbose: The level of feedback to give in during the process, with >0 displaying warnings, >1 displaying moderate feedback, and >2 displaying total feedback.

## Running

With your Moxfield playtest open and OBS running, run the main function.
At this point the text in OBS should begin updating and a temp file will be created to show the full source image, the hand snippet, and the remaining information snippet.
These can be used to further refine the `.env` files to improve performance.
