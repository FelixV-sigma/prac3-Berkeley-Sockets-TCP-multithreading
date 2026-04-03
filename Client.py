import socket
import sys

# Константы (глобальные)
DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 65432
BUFFER_SIZE = 1024
ENCODING = 'utf-8'

def main():
    """Основная функция клиента"""
    
    # Локальные переменные для хоста и порта
    host = DEFAULT_HOST
    port = DEFAULT_PORT
    
    # Возможность передачи адреса через аргументы командной строки
    if len(sys.argv) > 1:
        host = sys.argv[1]
    if len(sys.argv) > 2:
        port = int(sys.argv[2])
    
    print("=" * 60)
    print("[КЛИЕНТ] TCP-клиент для многопоточного сервера")
    print("=" * 60)
    print(f"[КЛИЕНТ] Подключение к {host}:{port}...")
    
    # Создание сокета
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(10)  # Таймаут на подключение
        
        try:
            # Подключение к серверу
            s.connect((host, port))
            print("[КЛИЕНТ] Подключение успешно установлено.")
            print("[КЛИЕНТ] Введите сообщения для отправки (или 'exit' для выхода)")
            print("=" * 60)
        except ConnectionRefusedError:
            print("[КЛИЕНТ] Ошибка: Сервер не доступен (отказ в подключении).")
            print("[КЛИЕНТ] Убедитесь, что сервер запущен.")
            return
        except socket.timeout:
            print("[КЛИЕНТ] Ошибка: Превышено время ожидания подключения.")
            return
        except Exception as e:
            print(f"[КЛИЕНТ] Ошибка подключения: {e}")
            return

        while True:
            try:
                # Ввод сообщения пользователем
                message = input("\n>>> ")
                
                # Отправка данных серверу
                s.sendall(message.encode(ENCODING))
                
                # Если команда выхода, ждём подтверждение
                if message.lower() == 'exit':
                    print("[КЛИЕНТ] Команда выхода отправлена. Ожидание ответа...")
                
                # Получение ответа от сервера
                s.settimeout(30)  # Увеличенный таймаут из-за задержки на сервере
                data = s.recv(BUFFER_SIZE)
                
                if not data:
                    print("[КЛИЕНТ] Сервер разорвал соединение.")
                    break
                
                response = data.decode(ENCODING)
                print(f"[КЛИЕНТ] Ответ: '{response}'")
                
                # Завершение при команде exit
                if message.lower() == 'exit':
                    print("[КЛИЕНТ] Сеанс завершен.")
                    break
            
            except socket.timeout:
                print("[КЛИЕНТ] Превышено время ожидания ответа от сервера.")
                print("[КЛИЕНТ] Возможно, сервер обрабатывает 'тяжелый' запрос.")
            except KeyboardInterrupt:
                print("\n[КЛИЕНТ] Прервано пользователем (Ctrl+C)")
                break
            except Exception as e:
                print(f"[КЛИЕНТ] Ошибка: {e}")
                break

        print("[КЛИЕНТ] Сокет клиента закрыт.")

if __name__ == "__main__":
    main()