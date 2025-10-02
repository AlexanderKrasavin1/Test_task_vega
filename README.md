# Тестовое задание: Зона видимости станции

## Описание
Приложение строит полигон зоны видимости для станции объективного контроля на матрице высот. Учитывает линию видимости (LOS) с препятствиями.

## Установка
1. Клонируйте репозиторий: git clone https://github.com/AlexanderKrasavin1/Test_task_vega
2. Установите зависимости: pip install -r requirements.txt
3. Положите файл alt.csv в корень папки.

## Запуск
python app.py -x <X> -y <Y> -H <H> -r <R>

Пример: python app.py -x 35 -y 20 -H 3 -r 10

## Результаты
- visibility_polygon.geojson: Полигон в GeoJSON.
- visibility_map.png: Визуализация.

## Зависимости
См. requirements.txt.

## Автор
Александр Красавин для компании Вега.