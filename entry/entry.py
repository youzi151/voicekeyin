from . import polyfill
from .entry_stray import Entry_Stray
from .entry_voicekeyin import Entry_VoiceKeyIn

class Entry:
	
	def __init__(self):
		self.entrys = [
			Entry_Stray(),
			Entry_VoiceKeyIn()
		]
	
	async def enter(self, main):
		for entry in self.entrys:
			await entry.enter(main)
	
	async def exit(self, main):
		for entry in self.entrys:
			await entry.exit(main)
