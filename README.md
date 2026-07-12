# Moxfield OBS

With friends around the world, it is not possible for us to play Magic the Gathering (MTG) in person.
We have moved to playing online, using [Moxfield](https://moxfield.com/), an MTG deck builder, and [OBS](https://obsproject.com/), a live streaming and video recording platform, to stream our games.
This repository is used to share some of the tools created to improve the quality of our streams.

## Installation

This project can be run through an executable or from the scripts in this repository.
Regardless of the method, the following will need to be setup.

### Tesseract Install

This is the backbone for grabbing text information from OBS frame data.

To install on a Windows machine, download the executable from the [Tesseract page](https://github.com/UB-Mannheim/tesseract/wiki).
During the installation, make note of the directory the program is installed to. For a full system install, the default directory should be `C:\Program Files\Tesseract-OCR`.

Next, the application will need to be registered in your Window's environment.
Use the Windows Search to open `Edit the system environment variables` (`env` should be a shortcut to search for).
Click `Environment Variables`, select the path variable and press `Edit`, finally click `New` to create a new path variable and paste the path to the tesseract directory.
Press OK to close each window.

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
These these sources unique names, which will be referenced in the following sections.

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
Copy this file and save it as `.env`. This way you can edit `.env` to the values you desire while maintaining `template.env` as a clean start should variable makes become messed up.

This file contains the information used by the program to operate.
Most of the variables will need to be set based on your setup.
A few variables will be set to a default value that should work across various devices, but should be adjust to optimize performance.
These values are:

* Host: The host that the OBS webserver is running on. If running on your own machine, this value should remain `localhost`.
* Port: The port that the OBS webserver is running on. By default, the port is `4455`.
* Password: The password to connect to the OBS webserver.
* MoxScene: The name of the scene from [OBS Setup](#obs-setup).
* MoxVideo: The name of the `Window Capture` source from [OBS Setup](#obs-setup).
* MoxText: The name of the `Text` source from [OBS Setup](#obs-setup).
* MoxVideoWidth: The width of the window from the `Window Capture` source. When running Moxfield in full screen, this should be the size of your monitor, not the size it appears in OBS.
* MoxVideoHeight: The height of the window from the `Window Capture` source. When running Moxfield in full screen, this should be the size of your monitor, not the size it appears in OBS.
* MoxRightHandPixel (optional): The number of pixels from the left of the screen to look for the hand size. This value should be refined using the process outline in the [Finetuning](#finetuning) section.
* MoxLeftDeckPixel (optional): The number of pixels from the right of the screen till the Library size is visible. This value should be refined using the process outline in the [Finetuning](#finetuning) section.
* MoxTopInfoPixel (optional): The number of pixels from the top of the screen till the information about the hand, library, graveyard, and exile is visible. This value should be refined using the process outline in the [Finetuning](#finetuning) section.
* MoxInfoPixelHeight (optional): The height of the information row in pixels. This value should be refined using the process outline in the [Finetuning](#finetuning) section.
* SleepInterval: How many seconds to wait before the next update cycle.
* Verbose: The level of feedback to give in during the process, with >0 displaying warnings, >1 displaying moderate feedback, and >2 displaying total feedback.

## Running

With your Moxfield playtest open and OBS running, run the main function.
At this point the text in OBS should begin updating the text based on the Moxfield display!

## Finetuning

Each frame from the `Window Capture` is cropped to localize the hand size on the left of the screen and the library, graveyard, and exile sizes on the right.
The location of these values vary slightly in Moxfield depending on the resolution of your screen.
The program as a default area to search for the text, meaning that cards in play and on the field will sometimes be picked up by the program.
This makes the text extraction noise and may result in incorrect information that prevent the `Text` from updating.
This can be avoided by tuning the MoxRightHandPixel, MoxLeftDeckPixel, MoxTopInfoPixel, and MoxInfoPixelHeight values in the `.env` files.

Here is the recommended steps for determining the values:

1. Run the executable at least once. This will create a `temp` directory in the current directory which contains three images: `grayscale.png`, `hand.png`, `info.png`.
2. Using the `grayscale.png` image, find the following pixel locations:
   1. `top`: The y value above the hand, library, graveyard, or exile text (should be the same value for each text).
   2. `bottom`: The y value below the hand, library, graveyard, or exile text (should be the same value for each text).
   3. `hand`: The x value to the right of the hand text. Add a few extra pixels to account for the length of the hand text increase as the hand size increase.
   4. `library`: The x value to the left of the library text.
3. Open the `.env` files and remove the # infront of the MoxRightHandPixel, MoxLeftDeckPixel, MoxTopInfoPixel, and MoxInfoPixelHeight values.
4. Replace the value each of these variables with the following:
   1. `MoxRightHandPixel`: The value determined for `hand`.
   2. `MoxLeftDeckPixel`: The value determined for `library`.
   3. `MoxTopInfoPixel`: The value determined for `top`.
   4. `MoxInfoPixelHeight`: The difference between the `bottom` and `top` values.

After adjust the values, run the executable again and observe the new `hand.png` and `info.png` images. The goal is for these images to appear similar to the following images:

hand.png | info.png
:---: | :---:
![Hand Example](img/hand.png) | ![Library Example](img/info.png)
