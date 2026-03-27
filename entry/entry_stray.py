import os
import signal
import pystray
from PIL import Image

class Entry_Stray:
	def __init__(self):
		# 圖標
		self.system_tray = None
	
	async def enter(self, main):
		
		# 系統托盤 SystemTray
		self.system_tray = pystray.Icon(
			# 程式名稱
			main.WIN_TITLE,
			# 圖示 PIL.Image png, ico 等格式
			self._load_icon("icon.ico"),
			# 提示文字 (hover 時顯示)
			main.WIN_TITLE,
			# 右鍵選單
			menu=pystray.Menu(
				pystray.MenuItem("退出", self._exit)
			)
		)
		# 脫鉤執行(否則會阻塞)
		self.system_tray.run_detached()
		
		# 設 視窗類型已確認(解除防呆)
		os.environ["UZ_WND_TYPE_CONFIRM"] = "1"
	
	async def exit(self, main):
		
		if self.system_tray != None:
			self.system_tray.stop()
	
	def _exit(self):
		signal.raise_signal(signal.SIGINT)
	
	def _load_icon(self, filename):
		try:
			return Image.open(filename)
		except FileNotFoundError:
			return None