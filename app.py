import yaml  
import numpy as np  
import argparse 
from utils import get_visible_points, build_polygon_geojson 
from visualizing import plot_visibility

with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

parser = argparse.ArgumentParser(description='Построение зоны видимости для станции объективного контроля.')
parser.add_argument('-x', type=int, required=True, help='Координата X станции (столбец, 0-based)')
parser.add_argument('-y', type=int, required=True, help='Координата Y станции (строка, 0-based)')
parser.add_argument('-H', type=float, required=True, help='Высота станции над землёй (в тех же единицах, что и матрица)')
parser.add_argument('-r', type=int, required=True, help='Радиус обзора (в клетках матрицы)')
args = parser.parse_args()

alt = np.loadtxt(config['matrix_path'], delimiter=',')

# Проверка размера матрицы 
expected_size = tuple(config['matrix_size'])
if alt.shape != expected_size:
    raise ValueError(f"Матрица имеет размер {alt.shape}, ожидалось {expected_size}")

# Получение видимых точек
visible_points = get_visible_points(alt, args.x, args.y, args.H, args.r)

# Построение и сохранение GeoJSON полигона
geojson_file = 'visibility_polygon.geojson'
build_polygon_geojson(visible_points, geojson_file)
print(f"GeoJSON полигона сохранён в {geojson_file}")

# Визуализация
plot_visibility(alt, args.x, args.y, visible_points)
print("Визуализация сохранена в visibility_map.png")