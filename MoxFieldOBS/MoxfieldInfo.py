import re
import os
import io
import cv2
import base64
import pytesseract
import numpy as np
from obsws_python import ReqClient
from PIL import Image
from dotenv import load_dotenv

from typing import Tuple, Union, Any

# Load enviornment variables
load_dotenv()
SCENE_NAME = os.getenv("MoxScene")

VIDEO_NAME = os.getenv("MoxVideo")
TEXT_NAME = os.getenv("MoxText")

VIDEO_WIDTH = int(os.getenv("MoxVideoWidth"))
VIDEO_HEIGHT = int(os.getenv("MoxVideoHeight"))

if "MoxTopInfoPixel" in os.environ:
	INFO_START = int(os.getenv("MoxTopInfoPixel"))
	INFO_END = INFO_START + int(os.getenv("MoxInfoPixelHeight"))
else:
	INFO_START = (13*VIDEO_HEIGHT)//16
	INFO_END = (14*VIDEO_HEIGHT)//16

if "MoxRightHandPixel" in os.environ:
	HAND_RIGHT = int(os.getenv("MoxRightHandPixel"))
else:
	HAND_RIGHT = VIDEO_WIDTH//3

if "MoxLeftDeckPixel" in os.environ:
	DECK_LEFT = int(os.getenv("MoxLeftDeckPixel"))
else:
	DECK_LEFT = (2*VIDEO_WIDTH)//3

last_hand_size = 7
last_library_size = 100
last_grave_size = 0
last_exile_size = 0

if not os.path.exists('temp'):
	os.mkdir('temp')


def generate_text(
		cards_in_hand: Union[str, int],
		cards_in_library: Union[str, int],
		cards_in_graveyard: Union[str, int],
		cards_in_exile: Union[str, int]
) -> str:
	return(
		f"Hand :{cards_in_hand:>4}  Library:\t{cards_in_library:>4}\n"
		f"Grave:{cards_in_graveyard:>4}  Exile  :\t{cards_in_exile:>4}"
    )

def extract_image_text(
		hand_frame: np.ndarray,
		deck_frame: np.ndarray,
		verbose: int
) -> Tuple[str, str, str, str]:
	global last_hand_size
	global last_library_size
	global last_grave_size
	global last_exile_size
	
    # Create patterns
	hand_pattern = r"Hand\s*\((\d+)\)"
	library_pattern = r"Library\s*\((\d+)\)"
	grave_pattern = r"Graveyard\s*\((\d+)\)"
	exile_pattern = r"Exile\s*\((\d+)\)"

	# Extract text
	hand_text = pytesseract.image_to_string(hand_frame)
	deck_text = pytesseract.image_to_string(deck_frame)
	if verbose > 2:
		print("Extracted Text from Frame:")
		print(hand_text, deck_text)

	# Hand size
	match = re.search(hand_pattern, hand_text)
	if match:
		hand_size = match.group(1)
		last_hand_size = hand_size
	else:
		if verbose > 0:
			print("\033[33mNo match of hand pattern.\nUsing last known value.\033[0m")
		hand_size = last_hand_size

	# Library size
	match = re.search(library_pattern, deck_text)
	if match:
		library_size = match.group(1)
		last_library_size = library_size
	else:
		if verbose > 0:
			print("\033[33mNo match for library pattern.\nUsing last known value.\033[0m")
		library_size = last_library_size

	# Grave size
	match = re.search(grave_pattern, deck_text)
	if match:
		grave_size = match.group(1)
		last_grave_size = grave_size
	else:
		if verbose > 0:
			print("\033[33mNo match for grave pattern.\nUsing last known value.\033[0m")
		grave_size = last_grave_size

	# Exile size
	match = re.search(exile_pattern, deck_text)
	if match:
		exile_size = match.group(1)
		last_exile_size = exile_size
	else:
		if verbose > 0:
			print("\033[33mNo match for exile pattern.\nUsing last known value.\033[0m")
		exile_size = last_exile_size

    # Finalize
	return hand_size, library_size, grave_size, exile_size

def process_screenshot(response: Any) -> np.ndarray:
	base64_data = response.image_data.split(',')[1]
	image_bytes = base64.b64decode(base64_data)
	pil_image = Image.open(io.BytesIO(image_bytes))
	rgba_image = pil_image.convert("RGBA")
	cv2_image = np.array(rgba_image)
	gray_image = cv2.cvtColor(cv2_image, cv2.COLOR_RGB2GRAY)
	return gray_image

async def update(client:ReqClient, verbose:int):
	global SCENE_NAME
	global TEXT_NAME
	global VIDEO_NAME
	global VIDEO_WIDTH
	global VIDEO_HEIGHT

	scene = client.get_current_program_scene()

	# Check if correct scene
	if scene.current_program_scene_name == SCENE_NAME:
		if verbose > 1:
			print("Correct Scene")

		# Collect frame data
		response = client.get_source_screenshot(VIDEO_NAME, "jpeg", VIDEO_WIDTH, VIDEO_HEIGHT, -1)

		# Process image
		gray_image = process_screenshot(response)
		
		information_image = gray_image[INFO_START : INFO_END, :]
		hand_image = information_image[:, : HAND_RIGHT]
		deck_image = information_image[:, DECK_LEFT : ]

		## Save last to observe configuration
		cv2.imwrite(os.path.join("temp", "grayscale.png"), gray_image)
		cv2.imwrite(os.path.join("temp", "hand.png"), hand_image)
		cv2.imwrite(os.path.join("temp", "info.png"), deck_image)

		# Extract data
		extracted_data = extract_image_text(hand_image, deck_image, verbose)
		if verbose > 2:
			print("Found the following information from the scene:")
			print(extracted_data)
		
		# Update text
		target_string = generate_text(*extracted_data)
		if verbose > 1:
			print("Produced the following text:")
			print(target_string)
		
		response = client.get_input_settings(TEXT_NAME)
		text_settings = response.input_settings
		text_settings['text'] = target_string
		client.set_input_settings(TEXT_NAME, text_settings, overlay=False)

	else:
		if verbose > 0:
			print("\033[33mWrong Scene: Not updating text.\033[0m")
