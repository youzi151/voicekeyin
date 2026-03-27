import os
import sys
import json
import platform
import asyncio
import signal
from pathlib import Path

class Main:
	"""
	通用程式入口
	負責處理啟動與關閉程序相關事務
	"""

	def __init__(self):
		
		# 設定檔
		if not "UZ_CFG_PATH" in os.environ:
			if os.path.isfile("config_custom.json"):
				os.environ["UZ_CFG_PATH"] = "config_custom.json"
			else:
				os.environ["UZ_CFG_PATH"] = "config_default.json"
			
		# 視窗標題
		self.WIN_TITLE = "initializing..."
		# 是否顯示命令列
		self.SHOW_CONSOLE = True
		# 結束訊號的事件
		self.shutdown_event = asyncio.Event()
		# 是否已關閉
		self.is_shutdown = False
		# 入口
		self.entry = None
		# 是否在關閉時等待輸入
		self.is_wait_anypressed_on_shutdown = True
		
		# 是否確認視窗類型
		if "--console" in sys.argv:
			os.environ["UZ_WND_TYPE_CONFIRM"] = "1"
		else:
			os.environ["UZ_WND_TYPE_CONFIRM"] = "0"
		
	
	async def enter(self):
		"""進入"""
		
		# 設置路徑
		self._setup_path()
		
		# 設定檔
		with open(os.environ["UZ_CFG_PATH"], 'r', encoding="utf-8") as cfg_file:
			config = json.load(cfg_file)
			sconfig = config.get("system", {})
			self.WIN_TITLE = sconfig.get("win_title", os.path.basename(os.getcwd()))
			self.SHOW_CONSOLE = sconfig.get("is_show_console", self.SHOW_CONSOLE)
		
		# 註冊 結束信號 至 接收結束訊號
		signal.signal(signal.SIGINT, self._handle_stop_sig) # ctrl c
		signal.signal(signal.SIGTERM, self._handle_stop_sig) # kill
		
		# 標題
		os.system(f"title {self.WIN_TITLE}")
		
		from uzilpy import invoker
		
		# 開始循環
		ivk = invoker.inst()
		ivk.start_loop()
		
		# 若從launcher啟動 則 顯示視窗 (launcher預設隱藏視窗)
		if "--from-launcher" in sys.argv:
			if self.SHOW_CONSOLE:
				self._show_console()
			else:
				self.is_wait_anypressed_on_shutdown = False
		
		# 開啟協程 : 進入點
		ivk.coroutine(self._run_entry())

		# 等待 關閉事件
		await self.shutdown_event.wait()
		
		# 清理並離開
		await self._clear_and_exit()
	
	def exit(self):
		"""離開"""
		signal.raise_signal(signal.SIGINT)
	
	async def _run_entry(self):
		"""執行入口"""
		
		from entry.entry import Entry
		self.entry = Entry()
		await self.entry.enter(self)
		
		if not "--from-launcher" in sys.argv and not os.environ.get("UZ_WND_TYPE_CONFIRM", "0") == "1":
			dialog('Error', 'please set os.environ["UZ_WND_TYPE_CONFIRM"]="1" in any script when not using arg "--from-launcher"')
			self.exit()
			
	async def _clear_and_exit(self):
		"""清理並離開"""
		await self.entry.exit(self)
		print("👉 清理完成，按任意鍵結束...")
		if self.is_wait_anypressed_on_shutdown:
			input()
		
		sys.exit(0)
	
	def _handle_stop_sig(self, signum, frame):
		"""接收終止訊號"""
		print("🔴 收到中止訊號，準備清理資源...")
		self.shutdown_event.set()

	def _setup_path(self):
		"""設置 路徑"""
		
		cur_path = str(os.getcwd())
		src_path = os.path.join(cur_path, "src")
		lib_path = os.path.join(cur_path, ".distlib")
		
		if os.path.exists(lib_path):
			sys.path.insert(0, lib_path)
		if os.path.exists(src_path):
			sys.path.insert(0, src_path)
		if os.path.exists(cur_path):
			sys.path.insert(0, cur_path)
		
		# 添加 bin
		bin_path = ""
		platform_sys = platform.system()
		match platform_sys:
			case "Windows":
				bin_path = os.path.join(os.getcwd(), "bin_win")
				if os.path.exists(bin_path):
					os.add_dll_directory(str(lib_path))
					os.add_dll_directory(bin_path)
			case "Linux":
				bin_path = os.path.join(os.getcwd(), "bin_linux")
				if os.path.exists(bin_path):
					current_ld = os.environ.get("LD_LIBRARY_PATH", "")
					os.environ["LD_LIBRARY_PATH"] = f"{bin_path}:{current_ld}"
		
		if os.path.exists(bin_path):
			os.environ["PATH"] = bin_path + os.pathsep + os.environ["PATH"]

		# import logging
		# logging.basicConfig(level=logging.ERROR)
		
		for each in sys.path:
			print(each)
	
	def _show_console(self):
		"""顯示視窗"""
		match platform.system():
			case "Windows":
				import ctypes
				# 取得目前 Python 控制台視窗的控制代碼 (Handle)
				hwnd = ctypes.windll.kernel32.GetConsoleWindow()
				if hwnd != 0:
					ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE (強迫從任何狀態恢復)
					ctypes.windll.user32.ShowWindow(hwnd, 5)  # SW_SHOW
					ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)       # ALT 按下
					ctypes.windll.user32.SetForegroundWindow(hwnd)        # 設置前台
					ctypes.windll.user32.keybd_event(0x12, 0, 0x0002, 0)  # ALT 放開
	
	
def dialog(title="dialog", message="msg"):
	match platform.system():
		case "Windows":
			# 調用 PowerShell (Windows 內建)
			cmd = f'powershell -Command "Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show(\'{message}\', \'{title}\')"'
			os.system(cmd)
		case "Darwin":  # macOS
			# 調用 AppleScript (macOS 內建)
			cmd = f'osascript -e \'display dialog "{message}" with title "{title}" buttons {{"OK"}} default button "OK"\''
			os.system(cmd)
		case "Linux":
			# Linux 通常需要 zenity 或 kdialog (多數發行版內建)
			cmd = f'zenity --error --title="{title}" --text="{message}"'
			os.system(cmd)
	

def run():
	try:
		main = Main()
		asyncio.run(main.enter())
	except KeyboardInterrupt:
		pass
	except SystemExit:
		pass
	except Exception as e:
		dialog("Error", e)

if __name__=="__main__":
	run()