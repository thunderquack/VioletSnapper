import cv2
import time
import os
import numpy as np
from datetime import datetime

def is_mostly_black(image, threshold=20, black_pixel_percentage=90):
    """Проверяет, что изображение в основном черное.
    threshold - порог для пикселей, которые считаются черными.
    black_pixel_percentage - процент черных пикселей, при котором изображение считается черным.
    """
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  # Преобразуем в оттенки серого
    black_pixels = np.sum(gray_image < threshold)  # Считаем пиксели с яркостью ниже порога
    total_pixels = gray_image.size  # Общее количество пикселей
    black_percentage = (black_pixels / total_pixels) * 100  # Процент черных пикселей
    return black_percentage >= black_pixel_percentage

def capture_frame(camera, camera_id, base_save_dir):
    """Захватывает кадр с камеры и сохраняет его в папку с текущей датой."""
    ret, frame = camera.read()
    if ret:
        if is_mostly_black(frame):
            print(f"Кадр с камеры {camera_id} в основном черный. Пропуск сохранения.")
        else:
            # Определяем текущую дату и создаем папку с датой, если она не существует
            date_str = datetime.now().strftime("%Y-%m-%d")
            camera_save_dir = os.path.join(base_save_dir, f"camera_{camera_id}", date_str)
            if not os.path.exists(camera_save_dir):
                os.makedirs(camera_save_dir)

            # Сохранение кадра с временной меткой
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(camera_save_dir, f"{timestamp}.jpg")
            cv2.imwrite(filename, frame)
            print(f"Сохранено: {filename}")
    else:
        print(f"Не удалось захватить кадр с камеры {camera_id}")

def list_available_cameras(max_cameras=10):
    available_cameras = []
    for index in range(max_cameras):
        cap = cv2.VideoCapture(index)
        if cap.isOpened():
            available_cameras.append(index)
            cap.release()
    return available_cameras        

def countdown_timer_with_progress(seconds):
    bar_width = 20
    for remaining in range(seconds, -1, -1):
        filled = round(bar_width * remaining / seconds) if seconds else 0
        bar = "█" * filled + "░" * (bar_width - filled)
        print(f"\rДо следующего кадра: {remaining:2d}s [{bar}]", end="", flush=True)
        if remaining:
            time.sleep(1)
    print()

if __name__ == "__main__":
    # Базовая директория для сохранения фотографий
    base_save_directory = "captured_images"
    
    # Создаем базовую директорию, если она не существует
    if not os.path.exists(base_save_directory):
        os.makedirs(base_save_directory)

    # Получаем список доступных камер
    camera_indices = list_available_cameras()
    if not camera_indices:
        print("Камеры не обнаружены.")
        exit()

    print(f"Доступные камеры: {camera_indices}")

    # Инициализация видеопотоков для всех доступных камер
    cameras = [cv2.VideoCapture(index) for index in camera_indices]

    print("Запуск захвата изображений с нескольких веб-камер...")
    try:
        while True:
            # Захват кадров с каждой камеры
            for i, camera in enumerate(cameras):
                capture_frame(camera, camera_indices[i], base_save_directory)
            countdown_timer_with_progress(20)  # Обратный отсчет с прогресс-баром
    except KeyboardInterrupt:
        print("Захват остановлен.")
    finally:
        # Освобождаем все видеопотоки
        for camera in cameras:
            camera.release()
        cv2.destroyAllWindows()
