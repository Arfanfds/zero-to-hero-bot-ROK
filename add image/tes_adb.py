import time
import adbutils

adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
adb.connect("127.0.0.1:5555")
device = adb.device_list()[0]

device.screenshot().save("layar_rok.png")

