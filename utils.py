import numpy as np  
from shapely.geometry import mapping, Polygon as ShapelyPolygon, MultiPolygon 
from geojson import Feature, dump  
from skimage.measure import find_contours  
from scipy.ndimage import label  

def bresenham_line(x0, y0, x1, y1):
    """
    Генератор точек на линии между (x0, y0) и (x1, y1) с использованием алгоритма Bresenham.
    Это нужно для проверки препятствий по прямой линии (LOS).
    Возвращает список координат (x, y) на пути, исключая стартовую точку.
    """
    points = []
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while x0 != x1 or y0 != y1:
        points.append((x0, y0))
        e2 = err * 2
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
    return points[1:]  # Исключаем стартовую точку

def is_visible(alt, sx, sy, sh, tx, ty, r):
    """
    Проверяет, видна ли цель (tx, ty) со станции (sx, sy) с высотой sh.
    - alt: матрица высот.
    - Использует Bresenham для точек на пути.
    - Интерполирует ожидаемую высоту линии и сравнивает с реальной.
    Возвращает True, если нет препятствий.
    """
    dist = np.sqrt((sx - tx)**2 + (sy - ty)**2)
    if dist > r or dist == 0:  # Не проверяем саму станцию или за радиусом
        return False
    
    h_start = alt[sy, sx] + sh  # Полная высота станции
    h_end = alt[ty, tx]
    
    line_points = bresenham_line(sx, sy, tx, ty)
    total_steps = len(line_points) + 1  # Включая конец
    
    for step, (px, py) in enumerate(line_points, 1):
        if px < 0 or px >= alt.shape[1] or py < 0 or py >= alt.shape[0]:
            return False  # За границами
        
        frac = step / total_steps  # Доля пути
        expected_h = h_start + (h_end - h_start) * frac  # Линейная интерполяция
        actual_h = alt[py, px]
        if actual_h > expected_h + 0.5:  # Допуск 0.5 для мелких неровностей 
            return False
    
    return True

def get_visible_points(alt, sx, sy, sh, r):
    """
    Собирает все видимые точки в радиусе r от станции (sx, sy).
    Перебирает все клетки в bounding box радиуса, проверяет расстояние и LOS.
    Возвращает список (x, y) видимых точек.
    """
    visible = []
    rows, cols = alt.shape
    for ty in range(max(0, sy - r), min(rows, sy + r + 1)):
        for tx in range(max(0, sx - r), min(cols, sx + r + 1)):
            if np.sqrt((sx - tx)**2 + (sy - ty)**2) <= r:
                if is_visible(alt, sx, sy, sh, tx, ty, r):
                    visible.append((tx, ty))
    return visible

def build_polygon_geojson(visible_points, output_file):
    """
    Строит GeoJSON полигона(ов) строго по границе видимых регионов (без лишних точек внутри).
    Использует маску, connected components и find_contours для точного boundary tracing.
    """
    if len(visible_points) < 3:
        print("Недостаточно точек для полигона. Сохраняем пустой GeoJSON.")
        empty_geojson = Feature(geometry={"type": "Polygon", "coordinates": []})
        with open(output_file, 'w') as f:
            dump(empty_geojson, f)
        return
    
    # Создаём маску (вычисляем размер из visible_points для независимости)
    rows = max(ty for tx, ty in visible_points) + 1
    cols = max(tx for tx, ty in visible_points) + 1
    mask = np.zeros((rows, cols), dtype=int)
    for tx, ty in visible_points:
        mask[ty, tx] = 1
    
    labeled_mask, num_labels = label(mask, structure=np.ones((3, 3))) 
    
    polygons = []
    for lbl in range(1, num_labels + 1):
        component = (labeled_mask == lbl).astype(float)
        contours = find_contours(component, level=0.5)
        for contour in contours:
            poly_coords = [(x, y) for y, x in contour]
            if len(poly_coords) >= 3:
                try:
                    poly = ShapelyPolygon(poly_coords)
                    if poly.is_valid and poly.area > 0:  
                        polygons.append(poly)
                except:
                    continue  # Пропускаем сломанные контуры
    
    if len(polygons) > 1:
        hull = MultiPolygon(polygons)
    elif len(polygons) == 1:
        hull = polygons[0]
    else:
        hull = ShapelyPolygon()
    
    geojson = Feature(geometry=mapping(hull))
    
    with open(output_file, 'w') as f:
        dump(geojson, f)
    print(f"GeoJSON сохранён (регионов: {num_labels}, полигонов: {len(polygons)})")