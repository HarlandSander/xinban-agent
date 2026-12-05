import sys, qrcode
if len(sys.argv)<2: raise SystemExit('Usage: python make_qr.py https://your-hosted-download/XinbanAgent.exe')
qrcode.make(sys.argv[1]).save('XinbanAgent-download-QR.png')
print('Created XinbanAgent-download-QR.png')
