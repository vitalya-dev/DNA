from pathlib import Path
from typing import Any, cast

import numpy as np
import moderngl_window as mglw
from pyrr import Matrix44

from numpy.typing import NDArray


FloatArray = NDArray[np.float32]


def generate_dna_geometry() -> tuple[FloatArray, FloatArray]:
    # Списки для хранения координат (x, y, z) и цветов (r, g, b)
    vertices: list[float] = []
    colors: list[float] = []
    
    num_turns = 4          # Количество витков спирали
    points_per_turn = 20   # Насколько "гладкой" будет спираль
    radius = 1.0           # Ширина спирали
    height_step = 0.2      # Шаг высоты между точками
    
    # Зададим цвета по референсу (RGB от 0.0 до 1.0)
    color_backbone1 = [0.95, 0.45, 0.25] # Оранжевая ветвь
    color_backbone2 = [0.65, 0.50, 0.75] # Фиолетовая ветвь
    color_rung = [0.95, 0.85, 0.30]      # Желтые перемычки
    color_leaf = [0.15, 0.50, 0.40]      # Темно-зеленые листья
    color_flower1 = [0.95, 0.45, 0.65]   # Розовые цветы
    color_flower2 = [0.45, 0.75, 0.95]   # Голубые цветы
    
    total_points = num_turns * points_per_turn
    
    # Проходим циклом по всем точкам и строим отрезки (линии)
    for i in range(total_points - 1):
        # Вычисляем текущий и следующий угол для построения линии
        t1 = i * (2 * np.pi / points_per_turn)
        t2 = (i + 1) * (2 * np.pi / points_per_turn)
        
        # Вычисляем высоту. Вычитаем половину, чтобы модель была по центру экрана
        y1 = i * height_step - (total_points * height_step / 2)
        y2 = (i + 1) * height_step - (total_points * height_step / 2)
        
        # --- Строим первую ветвь ---
        # Точка начала отрезка
        vertices.extend([float(radius * np.cos(t1)), y1, float(radius * np.sin(t1))])
        colors.extend(color_backbone1)
        # Точка конца отрезка
        vertices.extend([float(radius * np.cos(t2)), y2, float(radius * np.sin(t2))])
        colors.extend(color_backbone1)
        
        # --- Строим вторую ветвь (сдвиг на 180 градусов, то есть + np.pi) ---
        vertices.extend([float(radius * np.cos(t1 + np.pi)), y1, float(radius * np.sin(t1 + np.pi))])
        colors.extend(color_backbone2)
        vertices.extend([float(radius * np.cos(t2 + np.pi)), y2, float(radius * np.sin(t2 + np.pi))])
        colors.extend(color_backbone2)
        
        # --- Строим перемычки ---
        # Делаем "ступеньки" не на каждом шаге, а, например, на каждом втором
        if i % 2 == 0:
            # Точка на первой ветви
            vertices.extend([float(radius * np.cos(t1)), y1, float(radius * np.sin(t1))])
            colors.extend(color_rung)
            # Соединяем с точкой на второй ветви
            vertices.extend([float(radius * np.cos(t1 + np.pi)), y1, float(radius * np.sin(t1 + np.pi))])
            colors.extend(color_rung)

        # --- Строим листья и цветы ---
        # Пусть листья растут на каждом 3-м шаге
        if i % 3 == 0:
            leaf_length = 0.8
            
            # --- Лист от первой ветви ---
            vertices.extend([float(radius * np.cos(t1)), y1, float(radius * np.sin(t1))])
            colors.extend(color_leaf)
            
            angle_offset1 = float(np.random.uniform(-0.5, 0.5))
            y_offset1 = float(np.random.uniform(0.2, 0.8))
            
            leaf_x1 = float((radius + leaf_length) * np.cos(t1 + angle_offset1))
            leaf_y1 = y1 + y_offset1
            leaf_z1 = float((radius + leaf_length) * np.sin(t1 + angle_offset1))
            
            vertices.extend([leaf_x1, leaf_y1, leaf_z1])
            colors.extend(color_leaf)
            
            # --- Лист от второй ветви ---
            vertices.extend([float(radius * np.cos(t1 + np.pi)), y1, float(radius * np.sin(t1 + np.pi))])
            colors.extend(color_leaf)
            
            angle_offset2 = float(np.random.uniform(-0.5, 0.5))
            y_offset2 = float(np.random.uniform(0.2, 0.8))
            
            leaf_x2 = float((radius + leaf_length) * np.cos(t1 + np.pi + angle_offset2))
            leaf_y2 = y1 + y_offset2
            leaf_z2 = float((radius + leaf_length) * np.sin(t1 + np.pi + angle_offset2))
            
            vertices.extend([leaf_x2, leaf_y2, leaf_z2])
            colors.extend(color_leaf)
            
            # --- Цветы (на каждом 6-м шаге, то есть на половине листьев) ---
            if i % 6 == 0:
                num_petals = 5
                
                # Розовый цветок на конце первого листа
                for _ in range(num_petals):
                    px = float(np.random.uniform(-0.3, 0.3))
                    py = float(np.random.uniform(0.1, 0.4))
                    pz = float(np.random.uniform(-0.3, 0.3))
                    
                    vertices.extend([leaf_x1, leaf_y1, leaf_z1])
                    colors.extend(color_flower1)
                    vertices.extend([leaf_x1 + px, leaf_y1 + py, leaf_z1 + pz])
                    colors.extend(color_flower1)
                    
                # Голубой цветок на конце второго листа
                for _ in range(num_petals):
                    px = float(np.random.uniform(-0.3, 0.3))
                    py = float(np.random.uniform(0.1, 0.4))
                    pz = float(np.random.uniform(-0.3, 0.3))
                    
                    vertices.extend([leaf_x2, leaf_y2, leaf_z2])
                    colors.extend(color_flower2)
                    vertices.extend([leaf_x2 + px, leaf_y2 + py, leaf_z2 + pz])
                    colors.extend(color_flower2)
            
    # ModernGL требует тип данных 32-битный float ('f4')
    return np.array(vertices, dtype='f4'), np.array(colors, dtype='f4')
            
    # ModernGL требует тип данных 32-битный float ('f4')
    return np.array(vertices, dtype='f4'), np.array(colors, dtype='f4')

class DNAViewer(mglw.WindowConfig):
    # Указываем версию OpenGL (3.3 - стандартная и надежная версия)
    gl_version = (3, 3)
    title = "3D Модель ДНК"
    window_size = (800, 600)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        
        # Определяем путь к папке, где находится текущий скрипт
        base_path = Path(__file__).resolve().parent
        vert_path = base_path / 'shader.vert'
        frag_path = base_path / 'shader.frag'
        
        # 1. Загружаем нашу шейдерную программу из файлов по полным путям
        self.program = self.load_program(
            vertex_shader=str(vert_path),
            fragment_shader=str(frag_path)
        )
        
        # 2. Получаем координаты и цвета из нашей математической функции
        vertices, colors = generate_dna_geometry()
        
        # 3. Создаем VBO (загружаем данные в память видеокарты)
        # Метод tobytes() переводит массивы numpy в понятный видеокарте формат байтов
        self.vbo_vertices = self.ctx.buffer(vertices.tobytes())
        self.vbo_colors = self.ctx.buffer(colors.tobytes())
        
        # 4. Создаем VAO (связываем буферы с переменными в шейдерах)
        self.vao = self.ctx.vertex_array(
            self.program,
            [
                # '3f' означает, что на одну точку берется 3 числа типа float (x, y, z)
                (self.vbo_vertices, '3f', 'in_position'),
                # То же самое для цвета (r, g, b)
                (self.vbo_colors, '3f', 'in_color')
            ]
        )

    def on_render(self, time: float, frame_time: float) -> None:
        # Очищаем экран
        self.ctx.clear(0.1, 0.1, 0.1)
        
        # Включаем тест глубины, чтобы линии, которые ближе к нам, перекрывали те, что дальше
        self.ctx.enable(self.ctx.DEPTH_TEST)
        
        # 1. Матрица проекции (Perspective)
        aspect_ratio = self.window_size[0] / self.window_size[1]
        # Используем встроенную функцию pyrr для создания матрицы перспективы
        # Параметры: угол обзора (60), соотношение сторон, ближняя плоскость (0.1), дальняя (100.0)
        proj = Matrix44.perspective_projection(60.0, aspect_ratio, 0.1, 100.0)
        
        # 2. Матрица положения и вращения (ModelView)
        # Вращаем модель вокруг оси Y в зависимости от времени
        rotation = Matrix44.from_y_rotation(time)
        # Отдаляем модель от камеры на 5 единиц по оси Z
        translation = Matrix44.from_translation([0.0, 0.0, -5.0])
        
        # Умножаем матрицы. Порядок важен: сначала применяем вращение, затем перемещение
        modelview = translation * rotation
        
        # Передаем матрицы в наши переменные в вершинном шейдере.
        # Метод astype('f4') нужен, чтобы точно передать 32-битные числа, которые ждет видеокарта
        cast(Any, self.program['m_proj']).write(proj.astype('f4').tobytes())
        cast(Any, self.program['m_modelview']).write(modelview.astype('f4').tobytes())
        
        # 3. Команда отрисовки! mode=1 означает отрисовку в виде линий (GL_LINES)
        self.vao.render(mode=1)

if __name__ == '__main__':
    mglw.run_window_config(DNAViewer)
