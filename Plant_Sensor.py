import time
import os
import csv
import spidev
from datetime import datetime

spi=spidev.SpiDev()
spi.open(0,0)
spi.max_speed_hz=1350000

def read_adc(channel):
  if channel<0 or channel>7:
    return -1
  adc=spi.xfer2([1,(8+channel)<<4,0])
  data=((adc[1]&3)<<8)+adc[2]
  return data

CSV_FILE="plant_data.csv"

def init_csv():
  if not os.path.exists(CSV_FILE):
    with open(CSV_FILE,mode='w',newline='') as f:
      writer=csv.writer(f)
      writer.writerow(['Timwstamp','Moisture_Raw'])
    print(f"Created new data file: {CSV_FILE}")

def save_to_csv(moisture_val):
  with open(CSV_FILE,mode='a',newline='') as f:
    writer=csv.writer(f)
    now_str=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    writer.writerow([now_str,moisture_val])

print("Plant monitor")
init_csv()

try:
  while True:
    vals=[read_adc(0) for _ in range(5)]
    smoothed_val=round(sum(vals)/len(vals),2)

    save_to_csv(smoothed_val)

    current_time=datetime.now().strftime('%H:%M:%S')
    print(f"[{current_time}] Recorded successfully-Moisture Value: {smoothed_val}")

    print("Waiting 30 minutes for next reading...\n")
    time.sleep(1800)

except KeyboardInterrupt:
  print("\n Program stopped manually. Data has been safely saved.")
except Exception as e:
  print(f"An error occurred: {e}")
