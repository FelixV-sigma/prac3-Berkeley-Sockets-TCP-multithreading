import socket
import threading
import time
import random
from datetime import datetime

# Константы
HOST = '0.0.0.0'  # Все интерфейсы (доступно из локальной сети)
PORT = 65432
BUFFER_SIZE = 1024
ENCODING = 'utf-8'
SIMULATION_DELAY = 5  # Имитация "тяжелых" вычислений (секунды)

# Глобальный счётчик клиентов
client_counter = 0
counter_lock = threading.Lock()  # Блокировка для потокобезопасного счётчика

# Список активных потоков
active_threads = []

def get_client_id():
    """Потокобезопасное получение порядкового номера клиента"""
    global client_counter
    with counter_lock:
        client_counter += 1
        return client_counter

def handle_client(conn, addr, client_id):
    """
    Обработчик подключения клиента в отдельном потоке.
    Каждый клиент обслуживается в своём потоке.
    """
    thread_name = threading.current_thread().name
    print(f"\n[СЕРВЕР][Поток {thread_name}] Начало обработки клиента #{client_id} ({addr[0]} : {addr[1]})")
    
    try:
        while True:
            # Получение данных от клиента
            data = conn.recv(BUFFER_SIZE)
            
            if not data:
                print(f"[СЕРВЕР][Поток {thread_name}] Клиент #{client_id} разорвал соединение.")
                break
            
            message = data.decode(ENCODING)
            print(f"[СЕРВЕР][Поток {thread_name}] Клиент #{client_id} отправил: '{message}'")
            
            # Проверка команды выхода
            if message.lower() == 'exit':
                print(f"[СЕРВЕР][Поток {thread_name}] Клиент #{client_id} запросил выход.")
                response = "Сервер завершает обслуживание. До свидания!"
                conn.sendall(response.encode(ENCODING))
                break
            
            # Имитация "тяжелых" вычислений
            print(f"[СЕРВЕР][Поток {thread_name}] Клиент #{client_id}: Начало обработки (задержка {SIMULATION_DELAY} сек)...")
            time.sleep(SIMULATION_DELAY)  # Имитация нагрузки
            
            # Обработка данных (перевод в верхний регистр)
            processed_message = message.upper()
            response = f"ЭХО[{client_id}]: {processed_message}"
            
            # Отправка ответа
            conn.sendall(response.encode(ENCODING))
            print(f"[СЕРВЕР][Поток {thread_name}] Клиент #{client_id}: Обработка завершена. Отправлено: '{response}'")
    
    except Exception as e:
        print(f"[СЕРВЕР][Поток {thread_name}] Ошибка при обработке клиента #{client_id}: {e}")
    
    finally:
        # Закрытие соединения
        conn.close()
        print(f"[СЕРВЕР][Поток {thread_name}] Завершение обработки клиента #{client_id}")
        
        # Удаление потока из списка активных
        with counter_lock:
            if threading.current_thread() in active_threads:
                active_threads.remove(threading.current_thread())

def main():
    """Основная функция сервера"""
    global client_counter
    
    # Создание сокета
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # Опция для быстрого перезапуска сервера
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        print("=" * 60)
        print("[СЕРВЕР] Многопоточный TCP-сервер")
        print("=" * 60)
        print(f"[СЕРВЕР] Инициализация сокета...")
        
        # Привязка к адресу и порту
        s.bind((HOST, PORT))
        print(f"[СЕРВЕР] Сокет привязан к {HOST}:{PORT}")
        
        # Начало прослушивания
        s.listen(10)  # Очередь подключений до 10 клиентов
        print(f"[СЕРВЕР] Сервер запущен. Ожидание подключений...")
        print(f"[СЕРВЕР] Для остановки нажмите Ctrl+C")
        print("=" * 60)
        
        try:
            while True:
                # Принятие подключения (блокирующая операция)
                conn, addr = s.accept()
                
                # Получение ID клиента
                client_id = get_client_id()
                
                # Создание нового потока для обработки клиента
                thread = threading.Thread(
                    target=handle_client,
                    args=(conn, addr, client_id),
                    name=f"Client-{client_id}",
                    daemon=False  # Поток не завершится автоматически при выходе из основной программы
                )
                
                # Запуск потока
                thread.start()
                active_threads.append(thread)
                
                print(f"[СЕРВЕР][Главный поток] Новый клиент #{client_id}. Поток {thread.name} запущен.")
                print(f"[СЕРВЕР][Главный поток] Активных потоков: {len(active_threads)}")
        
        except KeyboardInterrupt:
            print("\n[СЕРВЕР] Получена команда завершения (Ctrl+C)")
        
        finally:
            # Ожидание завершения всех потоков
            print(f"[СЕРВЕР] Ожидание завершения {len(active_threads)} активных потоков...")
            for thread in active_threads:
                thread.join(timeout=2)
            
            print("[СЕРВЕР] Все потоки завершены. Сервер остановлен.")

if __name__ == "__main__":
    main()