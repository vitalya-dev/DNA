import moderngl_window as mglw

class DNAViewer(mglw.WindowConfig):
    # Указываем версию OpenGL (3.3 - стандартная и надежная версия)
    gl_version = (3, 3)
    title = "3D Модель ДНК"
    window_size = (800, 600)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Здесь позже мы будем создавать наши 3D объекты и шейдеры

    def on_render(self, time, frame_time):
        # Очищаем экран темно-серым цветом (цвета в формате RGB от 0.0 до 1.0)
        self.ctx.clear(0.1, 0.1, 0.1)
        # Здесь позже будет команда отрисовки ДНК

if __name__ == '__main__':
    mglw.run_window_config(DNAViewer)