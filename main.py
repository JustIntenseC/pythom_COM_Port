import serial
import threading
import time

# Глобальная переменная для последовательного порта
ser = None
port_lock = threading.Lock()


def init_serial(port='COM4', baudrate=921600):
    global ser
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        print(f"Порт {port} открыт")
        return True
    except Exception as e:
        print(f"Ошибка открытия порта: {e}")
        return False


def read_from_port():
    global ser
    while True:
        if ser and ser.is_open:
            try:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8', errors='replace').rstrip()
                    print(f"\n[Входящие]: {line}")
                    print("Введите сообщение: ", end='', flush=True)
            except Exception as e:
                print(f"\nОшибка чтения: {e}")
        time.sleep(0.01)


def send_image(filepath):
    global ser
    if not ser or not ser.is_open:
        print("Порт не открыт!")
        return False

    try:
        with open(filepath, 'rb') as f:
            data = f.read()

        print(f"Размер файла: {len(data)} байт")
        print(f"Ожидается: {640 * 480} байт")

        if len(data) != (640 * 480):
            print(f"Предупреждение: размер файла не совпадает с ожидаемым!")

        with port_lock:
            print("Отправка...")
            ser.write(data)
            ser.flush()
            print("Отправка завершена!")
            return True
    except Exception as e:
        print(f"Ошибка отправки: {e}")
        return False


def send_message(msg):
    global ser
    if not ser or not ser.is_open:
        print("Порт не открыт!")
        return False

    try:
        with port_lock:
            ser.write((msg + "\n").encode("utf-8"))
        return True
    except Exception as e:
        print(f"Ошибка отправки сообщения: {e}")
        return False


if __name__ == "__main__":
    if not init_serial('COM4', 921600):
        exit(1)

    thread = threading.Thread(target=read_from_port, daemon=True)
    thread.start()

    try:
        while True:
            msg = input()
            if msg == "load frame":
                send_message(msg)
                time.sleep(0.5)
                send_image('C:/Users/User/Downloads/epd_bitmap__1.bin')
            elif msg == "exit":
                print("Завершение работы...")
                break
            else:
                send_message(msg)
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем")
    finally:
        if ser and ser.is_open:
            ser.close()
            print("Порт закрыт")