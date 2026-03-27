from voicekeyin import VoiceKeyIn

class Entry_VoiceKeyIn:
	
	def __init__(self):
		self.voicekeyin = None
	
	async def enter(self, main):
		"""入口"""
		self.voicekeyin = VoiceKeyIn()
		self.voicekeyin.init()
	
	async def exit(self, main):
		"""離開"""
		if self.voicekeyin != None:
			self.voicekeyin.stop()




