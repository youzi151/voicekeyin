import json

from uzil import invoker
from voicekeyin import VoiceKeyIn

voicekeyin = None

async def enter(main):
	"""入口"""
	global voicekeyin
	voicekeyin = VoiceKeyIn()
	voicekeyin.init()

async def exit():
	"""離開"""
	voicekeyin.stop()



