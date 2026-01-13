import re
import json
import os

import winsound

import keyboard
import pyperclip
import pyautogui

import pyaudio
import numpy

from uzil import invoker

# override model存放目錄
MODEL_DIR = os.path.join(os.getcwd(), "models")
os.environ["HF_HOME"] = MODEL_DIR
os.environ["XDG_CACHE_HOME"] = MODEL_DIR
from faster_whisper import WhisperModel

# 錄音參數
RATE = 16000
CHANNELS = 1
CHUNK = 1024
FORMAT = pyaudio.paInt16

class VoiceKeyIn:
	
	def __init__(self):
		# 是否偵聽中
		self.is_listening_key = False
		# whisper實例
		self._whisper = None
		# 按鍵偵聽
		self._keyboard_hook = None
		
		# 按鍵
		self._press_key = "ctrl"
		
		# 文字內容轉換器
		self._converters = []
		# regex:命令
		self._cmd_patterns = ""
		
		# 是否錄音中
		self._is_recording = False
	
	def get_cfg(self):
		"""取得設定檔"""
		file = open("config.json", "r", encoding="utf-8")
		data = json.load(file)
		file.close()
		return data["voicekeyin"]
	
	def init(self):
		"""初始化"""
		
		# 取得設定檔
		cfg = self.get_cfg()
		
		# 處理 核心設定
		
		# 模型
		model = "small"
		if "model" in cfg:
			model = cfg["model"]
		# 語言
		lang = ""
		if "language" in cfg:
			lang = cfg["language"]
		# 運算裝置
		device = "cpu"
		if "device" in cfg:
			device = cfg["device"]
		
		# 更新 其他設定
		self.update_cfg()
		
		# 建立 whisper實例
		self._whisper = WhisperModel(model, device=device)
		
		# 註冊 持續執行
		invoker.inst().interval(self.process)
		
		# 啟用偵聽
		self.is_listening_key = True
	
	
	def update_cfg(self):
		"""更新設定檔"""
		
		cfg = self.get_cfg()
		
		# 按壓按鍵
		if "press_key" in cfg:
			self._press_key = cfg["press_key"]
		# 文字內容轉換器
		if "converters" in cfg:
			self._converters = cfg["converters"]
		# regex:命令
		if "cmd_patterns" in cfg:
			self._cmd_patterns = cfg["cmd_patterns"]
		
		return cfg
	
	def stop(self):
		"""停止"""
		self.is_listening_key = False
		if self._keyboard_hook != None:
			keyboard.unhook(self._keyboard_hook)
		
	def process(self, task):
		"""持續推進"""
		
		# 若 按壓中 且 非錄音中
		if self.is_pressed() and not self._is_recording:
			# 開始非同步 錄音
			invoker.inst().coroutine(self.recording())
	
	async def recording(self):
		"""錄音"""
		
		self._is_recording = True
		
		cfg = self.update_cfg()
		
		# 開啟錄音串流
		p = pyaudio.PyAudio()
		stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK)
		
		# 提示開始錄音
		winsound.Beep(1000, 200)
		
		# 幀列
		frames = []
		
		# 當持續按壓中
		while self.is_pressed() :
			# 讀取串流資料
			data = await invoker.inst().to_thread(stream.read, CHUNK)
			# 加入幀列
			frames.append(numpy.frombuffer(data, dtype=numpy.int16))
		
		# 停止並關閉串流
		stream.stop_stream()
		stream.close()
		p.terminate()
		
		# 若 幀列 存在
		if len(frames) > 0:
			# 轉為 音源資料
			audio_data = numpy.hstack(frames).astype(numpy.float32) / 32768.0
			
			# 語言
			lang = cfg.get("language", "zh")
			
			# 開始非同步 轉錄
			segments, info = await invoker.inst().to_thread(self._whisper.transcribe, audio_data, language=lang)
			text = ""
			for seg in segments:
				# print(f"[{seg.start:.2f}s -> {seg.end:.2f}s] {seg.text}")
				text += seg.text
			print(text)
			# 接收文字
			self._receive_text(text)
		
		# 提示 結束錄音
		winsound.Beep(600, 200)
		
		# 停止 錄音
		self._is_recording = False
			
	
	def is_pressed(self):
		"""是否按壓中"""
		if not self.is_listening_key:
			return False
		res = keyboard.is_pressed(self._press_key)
		return res
	
	def _receive_text(self, res):
		"""接收文字"""
		
		if res == "":
			return
		
		# 每個轉換器 轉換內容
		for each in self._converters:
			res = re.sub(each[0], each[1], res)
		
		# 預設命令: 鍵入
		cmd = "keyin"
		# 若有符合其他命令 則 覆寫
		for each in self._cmd_patterns:
			if re.fullmatch(each[0], res):
				cmd = each[1]
				break
		
		# 依照命令
		match cmd:
			# 鍵入
			case "keyin":
				last = pyperclip.paste()
				pyperclip.copy(res)
				pyautogui.hotkey('ctrl', 'v')
				pyperclip.copy(last)
			# 刪除
			case "del":
				pyautogui.hotkey('backspace')
		