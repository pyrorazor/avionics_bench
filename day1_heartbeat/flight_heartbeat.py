import time                                                    #time module for pausing execution 
import csv                                                      #format and write telemetry data to CSV file
import os                                                       #used for temperature reading
from datetime import datetime                                   #used for timestamping telemetry data

LED_TRIGGER = "/sys/class/leds/beaglebone:green:usr3/trigger"
LED_BRIGHTNESS = "/sys/class/leds/beaglebone:green:usr3/brightness"
TEMP_PATH = "/sys/class/thermal/thermal_zone0/temp"
LOG_FILE = "heartbeat_telemetry.csv"

def set_led_manual():
    try:
        with open(LED_TRIGGER, "w") as f:
            f.write("none")
    except PermissionError:
        print("Permission denied on LED trigger. Run with: sudo python3 flight_heartbeat.py")
        raise

def write_led(state):
    with open(LED_BRIGHTNESS, "w") as f:
        f.write("1" if state else "0")

def read_cpu_temp():
    if os.path.exists(TEMP_PATH):
        with open(TEMP_PATH, "r") as f:
            return round(int(f.read().strip()) / 1000.0, 2)
    return None

def main():
    set_led_manual()
    start_time = time.monotonic()
    cycle = 0

    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, "a", newline="") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["timestamp_utc", "uptime_s", "cycle", "cpu_temp_c"])

        print("Starting avionics heartbeat on USR3... Press Ctrl+C to stop.")
        try:
            while True:
                cycle += 1
                uptime = round(time.monotonic() - start_time, 2)
                temp_c = read_cpu_temp()
                ts = datetime.utcnow().isoformat() + "Z"

                # Blink USR3 ON for 0.5s
                write_led(True)
                time.sleep(0.5)

                # Blink USR3 OFF for 0.5s
                write_led(False)
                time.sleep(0.5)

                writer.writerow([ts, uptime, cycle, temp_c])
                csvfile.flush()
                print(f"[{ts}] Cycle: {cycle:04d} | Uptime: {uptime:6.2f}s | CPU Temp: {temp_c} C")

        except KeyboardInterrupt:
            write_led(False)
            print("\nHeartbeat stopped cleanly. Telemetry saved to heartbeat_telemetry.csv.")

if __name__ == "__main__":
    main()
