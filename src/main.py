import os
import sys
import asyncio
import msvcrt
import signal

from uzil import invoker
import entry

import pystray
from PIL import Image

class Main:

	def __init__(self):
		# 視窗標題
		self.WIN_TITLE = "VoiceKeyIn"
		# 結束訊號的事件
		self.shutdown_event = asyncio.Event()
		# 是否已關閉
		self.is_shutdown = False
		# 圖標
		self.system_tray = None
	
	async def start(self):
		"""主入口"""
		
		# 註冊 結束信號 至 接收結束訊號
		signal.signal(signal.SIGINT, self._handle_stop_sig) # ctrl c
		signal.signal(signal.SIGTERM, self._handle_stop_sig) # kill
		
		# 標題
		os.system(f"title {self.WIN_TITLE}")
		
		# 開始循環
		invoker.inst().start_loop()
		
		# 系統托盤 SystemTray
		self.system_tray = pystray.Icon(
			# 程式名稱
			self.WIN_TITLE,
			# 圖示 PIL.Image png, ico 等格式
			self._load_icon("icon.ico"),
			# 提示文字 (hover 時顯示)
			self.WIN_TITLE,
			# 右鍵選單
			menu=pystray.Menu(
				pystray.MenuItem("退出", self.exit)
			)
		)
		# 脫鉤執行(否則會阻塞)
		self.system_tray.run_detached()
		
		# 開啟協程 : 進入點
		invoker.inst().coroutine(entry.enter(self))

		# 等待 關閉事件
		await self.shutdown_event.wait()
		
		# 清理並離開
		await self._clear_and_exit()
	
	def exit(self):
		"""離開"""
		signal.raise_signal(signal.SIGINT)
	
	async def _clear_and_exit(self):
		"""清理並離開"""
		await entry.exit()
		self.system_tray.stop()
		print("👉 清理完成，按任意鍵結束...")
		msvcrt.getch()
		sys.exit(0)

	def _handle_stop_sig(self, signum, frame):
		"""接收終止訊號"""
		print("🔴 收到中止訊號，準備清理資源...")
		self.is_shutdown = True
		self.shutdown_event.set()

	def _load_icon(self, filename):
		try:
			# 先嘗試直接讀取當前目錄的檔案
			return Image.open(filename)
		except FileNotFoundError:
			# 如果找不到，再從 PyInstaller 的臨時目錄讀取
			if getattr(sys, 'frozen', False):
				base_path = sys._MEIPASS
			else:
				base_path = os.path.dirname(__file__)
			return Image.open(os.path.join(base_path, filename))


if __name__ == "__main__":
	try:
		main = Main()
		asyncio.run(main.start())
	except KeyboardInterrupt:
		pass
	except SystemExit:
		pass