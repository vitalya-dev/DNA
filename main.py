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
    points_per_turn = 60   # Увеличили в 3 раза для идеальной гладкости
    radius = 1.0           # Радиус основных ветвей
    rung_radius = 0.86     # Укороченный радиус для перемычек, чтобы они прятались внутри ветвей
    height_step = 0.066    # Уменьшили шаг пропорционально количеству точек (было 0.2)
    
    # Зададим цвета по референсу (RGB от 0.0 до 1.0)
    color_backbone1 = [0.95, 0.45, 0.25] # Оранжевая ветвь
    color_backbone2 = [0.65, 0.50, 0.75] # Фиолетовая ветвь
    color_rung = [0.95, 0.85, 0.30]      # Желтые перемычки
    
    total_points = num_turns * points_per_turn
    
    # Проходим циклом по всем точкам и строим отрезки (линии)
    for i in range(total_points - 1):
        # Вычисляем текущий и следующий угол для построения линии
        t1 = i * (2 * np.pi / points_per_turn)
        t2 = (i + 1) * (2 * np.pi / points_per_turn)
        
        # Вычисляем высоту. Вычитаем половину, чтобы модель была по центру экрана
        y1 = i * height_step - (total_points * height_step / 2)
        y2 = (i + 1) * height_step - (total_points * height_step / 2)
        
        # --- Строим перемычки ---
        # Раньше было на каждом 2-м шаге из 20. Теперь точек в 3 раза больше, значит делаем на каждом 6-м шаге
        if i % 6 == 0:
            # Точка на первой ветви (используем укороченный rung_radius)
            vertices.extend([float(rung_radius * np.cos(t1)), y1, float(rung_radius * np.sin(t1))])
            colors.extend(color_rung)
            # Соединяем с точкой на второй ветви
            vertices.extend([float(rung_radius * np.cos(t1 + np.pi)), y1, float(rung_radius * np.sin(t1 + np.pi))])
            colors.extend(color_rung)
            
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
        
    # ModernGL требует тип данных 32-битный float ('f4')
    return np.array(vertices, dtype='f4'), np.array(colors, dtype='f4')

class DNAViewer(mglw.WindowConfig):
    # Указываем версию OpenGL (3.3 - стандартная и надежная версия)
    gl_version = (3, 3)
    title = "3D Модель ДНК"
    window_size = (800, 600)
    
    # Включаем сглаживание (MSAA 4x) для красивых и ровных краев
    samples = 4

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        
        # Определяем путь к папке, где находится текущий скрипт
        base_path = Path(__file__).resolve().parent
        vert_path = base_path / 'shader.vert'
        geom_path = base_path / 'shader.geom'  # Путь к нашему новому шейдеру
        frag_path = base_path / 'shader.frag'
        
        # 1. Загружаем шейдерную программу со всеми тремя файлами
        self.program = self.load_program(
            vertex_shader=str(vert_path),
            geometry_shader=str(geom_path),  # Передаем геометрический шейдер!
            fragment_shader=str(frag_path)
        )
        
        # 2. Получаем координаты и цвета из нашей математической функции
        vertices, colors = generate_dna_geometry()
        
        # 3. Создаем VBO (загружаем данные в память видеокарты)
        self.vbo_vertices = self.ctx.buffer(vertices.tobytes())
        self.vbo_colors = self.ctx.buffer(colors.tobytes())
        
        # 4. Создаем VAO (связываем буферы с переменными в шейдерах)
        self.vao = self.ctx.vertex_array(
            self.program,
            [
                (self.vbo_vertices, '3f', 'in_position'),
                (self.vbo_colors, '3f', 'in_color')
            ]
        )

    def on_render(self, time: float, frame_time: float) -> None:
        # Очищаем экран мягким светлым цветом
        self.ctx.clear(0.9, 0.9, 0.85)
        
        # Включаем тест глубины
        self.ctx.enable(self.ctx.DEPTH_TEST)
        
        # 1. Матрица проекции (Perspective)
        aspect_ratio = self.window_size[0] / self.window_size[1]
        proj = Matrix44.perspective_projection(60.0, aspect_ratio, 0.1, 100.0)
        
        # 2. Матрица положения и вращения (ModelView)
        rotation = Matrix44.from_y_rotation(time)
        translation = Matrix44.from_translation([0.0, 0.0, -5.0])
        modelview = translation * rotation
        
        # Передаем матрицы в наши переменные в вершинном шейдере
        cast(Any, self.program['m_proj']).write(proj.astype('f4').tobytes())
        cast(Any, self.program['m_modelview']).write(modelview.astype('f4').tobytes())
        
        # 3. Команда отрисовки
        # Мы по-прежнему рисуем линии (mode=1), но теперь видеокарта
        # пропустит их через shader.geom и превратит в толстые полоски!
        self.vao.render(mode=1)

if __name__ == '__main__':
    mglw.run_window_config(DNAViewer)
