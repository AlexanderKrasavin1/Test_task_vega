# visualize.py: Функция для визуализации матрицы и полигона.

import matplotlib.pyplot as plt  # Для графиков
from matplotlib.patches import Polygon  # Для рисования полигона
import numpy as np  # Для маски и упрощения
from skimage.measure import find_contours  # Для точного контура по границе
from scipy.ndimage import label  # Для connected components

def simplify_coords(coords, tolerance=0.5):
    """
    Упрощает координаты контура: удаляет близкие/коллинеарные точки для гладкости.
    """
    if len(coords) < 3:
        return coords
    simplified = [coords[0]]
    for i in range(1, len(coords) - 1):
        prev = simplified[-1]
        curr = coords[i]
        next_p = coords[i + 1]
        # Проверяем коллинеарность (cross product ~0)
        if abs((curr[1] - prev[1]) * (next_p[0] - curr[0]) - (curr[0] - prev[0]) * (next_p[1] - curr[1])) > tolerance:
            simplified.append(curr)
    simplified.append(coords[-1])  # Последняя точка
    return simplified

def plot_visibility(alt, sx, sy, visible_points):
    """
    Визуализирует матрицу как heatmap, добавляет полигон(ы) видимости строго по границе видимых регионов.
    Использует маску и find_contours для точного контура без лишних точек внутри.
    """
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(alt, cmap='terrain', interpolation='nearest', origin='upper')
    
    if visible_points:
        # Жёлтые точки для видимых клеток
        ax.scatter([p[0] for p in visible_points], [p[1] for p in visible_points], color='yellow', s=5, label='Видимые клетки')
        
        # Создаём маску видимых (размер матрицы)
        mask = np.zeros(alt.shape, dtype=int)
        for tx, ty in visible_points:
            mask[ty, tx] = 1  # y=rows, x=cols
        
        # Находим connected components (связные области видимых)
        labeled_mask, num_labels = label(mask, structure=np.ones((3, 3)))
        
        # Для каждой компоненты: находим контур по границе
        for lbl in range(1, num_labels + 1):
            component = (labeled_mask == lbl).astype(float)  # Маска для этой компоненты
            contours = find_contours(component, level=0.5)  # Контуры на границе 0-1
            for contour in contours:
                poly_coords = [(x, y) for y, x in contour]
                if len(poly_coords) >= 3:
                    poly_coords = simplify_coords(poly_coords) 
                    patch = Polygon(poly_coords, fill=True, alpha=0.2, facecolor='red', edgecolor='red', linewidth=2)
                    ax.add_patch(patch)
        
        print(f"Найдено {num_labels} связных регионов видимости")
    
    # Точка станции
    ax.plot(sx, sy, 'ro', markersize=10, label='Станция')
    
    ax.set_title('Зона видимости станции')
    ax.set_xlabel('X (столбцы)')
    ax.set_ylabel('Y (строки)')
    ax.legend()
    plt.savefig('visibility_map.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Визуализация сохранена в visibility_map.png")