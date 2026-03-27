import subprocess
import shutil
import os
from pathlib import Path

def build_portable_lib():
	# 定義路徑
	base_dir = Path(__file__).parent
	dist_dir = base_dir / ".distlib"
	lib_dir = base_dir / "lib"
	
	# 1. 徹底清理舊目錄
	if dist_dir.exists():
		print(f"Cleaning up {dist_dir}...")
		shutil.rmtree(dist_dir)
	dist_dir.mkdir(parents=True)

	# 2. 安裝遠端依賴 (從 pyproject.toml 讀取)
	print("--- 正在安裝連網依賴項至 dist ---")
	# 使用 --no-deps 如果你想精確控制，或是直接安裝全部
	subprocess.check_call([
		"uv", "pip", "install", 
		"--target", str(dist_dir),
		"--link-mode=copy",
		base_dir  # 安裝目前專案及其依賴
	])

	# 3. 安裝本地開發中的套件 (lib)
	# 關鍵：不使用 --editable，因為 editable 會產生含有絕對路徑的 .pth 檔案
	if lib_dir.exists():
		print("--- 正在將本地lib實體化安裝至 dist ---")
		for pkg in lib_dir.iterdir():
			if pkg.is_dir() and (pkg / "pyproject.toml").exists():
				print(f"Copying local package: {pkg.name}")
				subprocess.check_call([
					"uv", "pip", "install", 
					"--target", str(dist_dir), 
					"--no-deps", # 本地庫的依賴在第一步通常已經抓過了
					"--link-mode=copy",
					str(pkg)
				])
				
	# 4. 清理絕對路徑殘留
	# 遍歷所有 .dist-info 資料夾
	for dist_info in dist_dir.glob("*.dist-info"):
		# 刪除 direct_url.json
		direct_url_file = dist_info / "direct_url.json"
		if direct_url_file.exists():
			print(f"Removing: {direct_url_file}")
			direct_url_file.unlink()
			
		# 額外檢查：RECORD 檔案
		# RECORD 裡面通常記錄相對路徑，但在某些極端工具下可能出問題
		# 通常不需要刪除 RECORD，否則 pip list 會顯示該套件不完整，但執行不受影響
	
	# 5. 清理 Python 快取檔案 (避免路徑殘留於編譯檔)
	print("--- 清理 __pycache__ ---")
	for pycache in dist_dir.rglob("__pycache__"):
		shutil.rmtree(pycache)

	print(f"\n[完成] 可移植性庫已準備就緒：{dist_dir}")

if __name__ == "__main__":
	build_portable_lib()