"""Xinban Agent local bridge. Hardware writes are disabled until explicit verified frames are configured."""
from __future__ import annotations
import json, os, sys, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

def _base_dir():
    """源码运行时取项目根目录；PyInstaller 单文件运行时取解包目录 _MEIPASS。
    冻结后入口脚本位于 <_MEIPASS>/server.py，不能再按 parents[1] 推算。"""
    if getattr(sys, 'frozen', False):
        return Path(getattr(sys, '_MEIPASS', Path(sys.executable).resolve().parent))
    return Path(__file__).resolve().parents[1]

ROOT = _base_dir()
WEB = ROOT / 'web'
CONFIG = ROOT / 'config.json'
DEFAULT = {
  "serial": {"port": "", "baudrate": 115200, "timeout": 1.0},
  "protocol": {"handshake": "83", "ready_ack_suffix": "83", "control_header": "9100000000100000", "exit": "CC", "angle_bytes": 16, "min_angle": 10, "max_angle": 190, "neutral": [100]*16},
  "verified_motion_frames": {},
  "allow_hardware_write": False
}
try:
    config = json.loads(CONFIG.read_text('utf-8'))
except Exception:
    config = DEFAULT
serial_conn = None
serial_lock = threading.Lock()

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=str(WEB), **kw)
    def log_message(self, *a): pass
    def _json(self, code, obj):
        data=json.dumps(obj, ensure_ascii=False).encode(); self.send_response(code); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers(); self.wfile.write(data)
    def do_OPTIONS(self): self.send_response(204); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS'); self.end_headers()
    def do_GET(self):
        p=urlparse(self.path).path
        if p=='/api/status': return self._json(200, {"ok":True,"serial_connected":bool(serial_conn and getattr(serial_conn,'is_open',False)),"hardware_write_enabled":bool(config.get('allow_hardware_write')),"protocol":"AELOS 0x83/0x91","baudrate":config['serial']['baudrate']})
        if p=='/api/ports':
            try:
                from serial.tools import list_ports
                ports=[{"device":x.device,"description":x.description} for x in list_ports.comports()]
            except Exception: ports=[]
            return self._json(200,{"ports":ports,"note":"Windows 端需安装 pyserial 才能枚举串口"})
        return super().do_GET()
    def do_POST(self):
        global serial_conn
        p=urlparse(self.path).path; n=int(self.headers.get('Content-Length','0')); body=json.loads(self.rfile.read(n) or b'{}')
        if p=='/api/connect/serial':
            try:
                import serial
                port=body.get('port') or config['serial'].get('port')
                if not port: return self._json(400,{"ok":False,"error":"请选择 COM 串口"})
                with serial_lock:
                    if serial_conn and serial_conn.is_open: serial_conn.close()
                    serial_conn=serial.Serial(port, int(config['serial']['baudrate']), timeout=float(config['serial']['timeout']), write_timeout=1)
                    serial_conn.reset_input_buffer(); serial_conn.write(bytes.fromhex(config['protocol']['handshake'])); serial_conn.flush(); time.sleep(.25)
                    ack=serial_conn.read(64)
                ready=bool(ack and ack[-1:].hex().upper()==config['protocol']['ready_ack_suffix'].upper())
                return self._json(200,{"ok":ready,"port":port,"ack":ack.hex(' ').upper(),"message":"握手响应已收到" if ready else "串口已打开，但未识别到预期握手响应；未发送动作指令"})
            except Exception as e: return self._json(500,{"ok":False,"error":str(e)})
        if p=='/api/disconnect':
            with serial_lock:
                if serial_conn and serial_conn.is_open:
                    try: serial_conn.close()
                    except: pass
                serial_conn=None
            return self._json(200,{"ok":True})
        if p=='/api/motion':
            name=body.get('name',''); frames=config.get('verified_motion_frames',{}).get(name)
            if not config.get('allow_hardware_write'): return self._json(403,{"ok":False,"error":"硬件写入默认关闭。请先核实舵机映射和动作帧，再在 config.json 中启用。"})
            if not frames: return self._json(404,{"ok":False,"error":"该动作尚无经实机验证的动作帧，未向机器人发送数据。"})
            if not serial_conn or not serial_conn.is_open: return self._json(400,{"ok":False,"error":"串口未连接"})
            try:
                with serial_lock:
                    for frame in frames:
                        vals=[int(x) for x in frame['angles']]
                        if len(vals)!=16 or any(x<int(config['protocol']['min_angle']) or x>int(config['protocol']['max_angle']) for x in vals): raise ValueError('动作帧必须包含16个且每个角度在安全范围内')
                        payload=bytes.fromhex(config['protocol']['control_header'])+bytes(vals)
                        serial_conn.write(payload); serial_conn.flush(); time.sleep(max(.05,float(frame.get('delay',.25))))
                return self._json(200,{"ok":True,"sent_frames":len(frames)})
            except Exception as e: return self._json(500,{"ok":False,"error":str(e)})
        return self._json(404,{"error":"not found"})

if __name__=='__main__':
    host=os.environ.get('XINBAN_HOST','0.0.0.0'); port=int(os.environ.get('XINBAN_PORT','8765'))
    print(f'Xinban Agent: http://127.0.0.1:{port}')
    ThreadingHTTPServer((host,port),Handler).serve_forever()
