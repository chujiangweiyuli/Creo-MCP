@echo off
set "CREO_DIR=D:\PTC\Creo 9.0.0.0"
set "PRO_COMM_MSG_EXE=D:\PTC\Creo 9.0.0.0\Common Files\x86e_win64\obj\pro_comm_msg.exe"
set "PATH=D:\PTC\Creo 9.0.0.0\Common Files\x86e_win64\lib;D:\PTC\Creo 9.0.0.0\Common Files\x86e_win64\obj;D:\PTC\Creo 9.0.0.0\Parametric\bin;%PATH%"
"C:\Users\wqz\Documents\Codex\2026-11-21\new-chat-2\work\creo9-mcp\native\creo9_bridge_daemon.exe" --serve 29091 --gui
