from pathlib import Path
from typing import Any, cast

import numpy as np
import moderngl as mgl
import moderngl_window as mglw
from pyrr import Matrix44

from numpy.typing import NDArray


FloatArray = NDArray[np.float32]

def generate_quad_geometry() -> tuple[FloatArray, FloatArray]:
    # Координаты вершин для прямоугольника на весь экран (от -1 до 1)
    vertices = [
        -1.0,  1.0,  # Верхний левый
        -1.0, -1.0,  # Нижний левый
         1.0, -1.0,  # Нижний правый
        -1.0,  1.0,  # Верхний левый
         1.0, -1.0,  # Нижний правый
         1.0,  1.0,  # Верхний правый
    ]
    
    # Текстурные координаты для наложения картинки (от 0 до 1)
    uvs = [
        0.0, 1.0,
        0.0, 0.0,
        1.0, 0.0,
        0.0, 1.0,
        1.0, 0.0,
        1.0, 1.0,
    ]
    
    return np.array(vertices, dtype='f4'), np.array(uvs, dtype='f4')

def generate_dna_geometry() -> tuple[FloatArray, FloatArray, FloatArray]:
    # Списки для хранения координат, цветов и UV-координат (для обводки)
    vertices: list[float] = []
    colors: list[float] = []
    uvs: list[float] = []
    
    num_turns = 4
    points_per_turn = 60
    radius = 1.0
    rung_radius = 1.0
    height_step = 0.066
    
    thickness = 0.24       # Толщина нашей новой сплошной "ленты"
    half_t = thickness / 2.0
    
    color_backbone1 = [0.95, 0.45, 0.25]
    color_backbone2 = [0.65, 0.50, 0.75]
    color_rung = [0.95, 0.85, 0.30]
    
    # Вспомогательная функция, которая строит прямоугольник (2 треугольника) между двумя точками
    def add_quad(p1_top: list[float], p1_bot: list[float], p2_top: list[float], p2_bot: list[float], col: list[float]) -> None:
        # Треугольник 1
        vertices.extend(p1_top); colors.extend(col); uvs.extend([0.0, 1.0])
        vertices.extend(p1_bot); colors.extend(col); uvs.extend([0.0, -1.0])
        vertices.extend(p2_top); colors.extend(col); uvs.extend([1.0, 1.0])
        # Треугольник 2
        vertices.extend(p1_bot); colors.extend(col); uvs.extend([0.0, -1.0])
        vertices.extend(p2_bot); colors.extend(col); uvs.extend([1.0, -1.0])
        vertices.extend(p2_top); colors.extend(col); uvs.extend([1.0, 1.0])

    total_points = num_turns * points_per_turn
    
    # Проходим циклом по всем точкам
    for i in range(total_points - 1):
        t1 = i * (2 * np.pi / points_per_turn)
        t2 = (i + 1) * (2 * np.pi / points_per_turn)
        
        y1 = i * height_step - (total_points * height_step / 2)
        y2 = (i + 1) * height_step - (total_points * height_step / 2)
        
        # --- Строим перемычки (на каждом 6-м шаге) ---
        if i % 6 == 0:
            pt_start_t = [float(rung_radius * np.cos(t1)), float(y1 + half_t), float(rung_radius * np.sin(t1))]
            pt_start_b = [float(rung_radius * np.cos(t1)), float(y1 - half_t), float(rung_radius * np.sin(t1))]
            
            pt_end_t = [float(rung_radius * np.cos(t1 + np.pi)), float(y1 + half_t), float(rung_radius * np.sin(t1 + np.pi))]
            pt_end_b = [float(rung_radius * np.cos(t1 + np.pi)), float(y1 - half_t), float(rung_radius * np.sin(t1 + np.pi))]
            
            add_quad(pt_start_t, pt_start_b, pt_end_t, pt_end_b, color_rung)
            
        # --- Строим первую ветвь ---
        p1_t = [float(radius * np.cos(t1)), float(y1 + half_t), float(radius * np.sin(t1))]
        p1_b = [float(radius * np.cos(t1)), float(y1 - half_t), float(radius * np.sin(t1))]
        p2_t = [float(radius * np.cos(t2)), float(y2 + half_t), float(radius * np.sin(t2))]
        p2_b = [float(radius * np.cos(t2)), float(y2 - half_t), float(radius * np.sin(t2))]
        
        add_quad(p1_t, p1_b, p2_t, p2_b, color_backbone1)
        
        # --- Строим вторую ветвь (сдвиг на 180 градусов, то есть + np.pi) ---
        p1_t_2 = [float(radius * np.cos(t1 + np.pi)), float(y1 + half_t), float(radius * np.sin(t1 + np.pi))]
        p1_b_2 = [float(radius * np.cos(t1 + np.pi)), float(y1 - half_t), float(radius * np.sin(t1 + np.pi))]
        p2_t_2 = [float(radius * np.cos(t2 + np.pi)), float(y2 + half_t), float(radius * np.sin(t2 + np.pi))]
        p2_b_2 = [float(radius * np.cos(t2 + np.pi)), float(y2 - half_t), float(radius * np.sin(t2 + np.pi))]
        
        add_quad(p1_t_2, p1_b_2, p2_t_2, p2_b_2, color_backbone2)
        
    return np.array(vertices, dtype='f4'), np.array(colors, dtype='f4'), np.array(uvs, dtype='f4')

class DNAViewer(mglw.WindowConfig):
    # Указываем версию OpenGL (3.3 - стандартная и надежная версия)
    gl_version = (3, 3)
    title = "3D Модель ДНК"
    window_size = (640, 360)
    
    # Включаем сглаживание (MSAA 4x) для красивых и ровных краев
    samples = 8

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        
        # Определяем пути к файлам
        base_path = Path(__file__).resolve().parent
        vert_path = base_path / 'shader.vert'
        frag_path = base_path / 'shader.frag'
        texture_path = base_path / 'pencil.jpg'
        post_vert_path = base_path / 'post.vert'
        post_frag_path = base_path / 'post.frag'
        
        # --- 1. Настройка для основной 3D сцены (ДНК) ---
        self.program = self.load_program(
            vertex_shader=str(vert_path),
            fragment_shader=str(frag_path)
        )
        
        self.texture = self.load_texture_2d(str(texture_path))
        self.texture.repeat_x = True
        self.texture.repeat_y = True
        self.texture.build_mipmaps()
        self.texture.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
        
        vertices, colors, uvs = generate_dna_geometry()
        
        self.vbo_vertices = self.ctx.buffer(vertices.tobytes())
        self.vbo_colors = self.ctx.buffer(colors.tobytes())
        self.vbo_uvs = self.ctx.buffer(uvs.tobytes())
        
        self.vao = self.ctx.vertex_array(
            self.program,
            [
                (self.vbo_vertices, '3f', 'in_position'),
                (self.vbo_colors, '3f', 'in_color'),
                (self.vbo_uvs, '2f', 'in_uv')
            ]
        )

        # --- 2. Настройка для пост-обработки (Пикселизация) ---
        self.post_program = self.load_program(
            vertex_shader=str(post_vert_path),
            fragment_shader=str(post_frag_path)
        )
        
        # Устанавливаем параметры пикселизации
        self.post_program['pixel_size'] = 4.0  # Чем больше, тем крупнее "пиксели"
        self.post_program['resolution'] = self.window_size
        
        # Создаем текстуру и буфер глубины для виртуального экрана
        self.color_texture = self.ctx.texture(self.window_size, 4)
        self.depth_buffer = self.ctx.depth_renderbuffer(self.window_size)
        
        # Создаем сам Framebuffer (FBO)
        self.fbo = self.ctx.framebuffer(
            color_attachments=[self.color_texture],
            depth_attachment=self.depth_buffer
        )
        
        # Создаем геометрию экрана (квад)
        from moderngl_window import geometry
        self.quad = geometry.quad_fs()

    def on_render(self, time: float, frame_time: float) -> None:
        # --- ЭТАП 1: Рендерим сцену в наш скрытый Framebuffer (FBO) ---
        self.fbo.use()
        # Очищаем виртуальный экран мягким светлым цветом
        self.ctx.clear(0.9, 0.9, 0.85)
        # Включаем тест глубины для правильного отображения 3D
        self.ctx.enable(self.ctx.DEPTH_TEST)
        
        # Матрица проекции (Perspective)
        aspect_ratio = self.window_size[0] / self.window_size[1]
        proj = Matrix44.perspective_projection(60.0, aspect_ratio, 0.1, 100.0)
        
        # Матрица положения и вращения (ModelView)
        rotation = Matrix44.from_y_rotation(time)
        translation = Matrix44.from_translation([0.0, 0.0, -5.0])
        modelview = translation * rotation
        
        # Передаем матрицы в наши переменные в вершинном шейдере
        cast(Any, self.program['m_proj']).write(proj.astype('f4').tobytes())
        cast(Any, self.program['m_modelview']).write(modelview.astype('f4').tobytes())
        
        # Активируем текстуру карандашной штриховки в нулевом слоте перед отрисовкой
        self.texture.use(location=0)
        
        # Команда отрисовки самой ДНК
        self.vao.render()
        
        # --- ЭТАП 2: Рендерим FBO на реальный экран с эффектом пикселизации ---
        self.ctx.screen.use()
        # Очищаем реальный экран тем же цветом, чтобы скрыть белые рамки по краям
        self.ctx.clear(0.9, 0.9, 0.85) 
        self.ctx.disable(self.ctx.DEPTH_TEST) # Для плоского квада 3D-глубина не нужна
        
        # Активируем текстуру с нашей отрендеренной сценой в нулевом слоте
        self.color_texture.use(location=0)
        
        # Указываем пост-шейдеру, что текстура экрана лежит в нулевом слоте
        self.post_program['screen_texture'] = 0 
        
        # Рисуем полноэкранный квад, используя шейдеры пост-обработки
        self.quad.render(self.post_program)

if __name__ == '__main__':
    mglw.run_window_config(DNAViewer)
