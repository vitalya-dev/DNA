#version 330

// Получаем данные от нашего нового геометрического шейдера
in vec3 f_color;
in vec2 f_uv; 

// Итоговый цвет пикселя на экране
out vec4 fragColor;

void main() {
    // Вычисляем расстояние от центра (используем модуль abs, чтобы убрать минус)
    // Теперь dist равен 0.0 в центре и 1.0 на обоих краях
    float dist = abs(f_uv.y);

    // Цвет обводки (черный)
    vec3 outline_color = vec3(0.0, 0.0, 0.0);

    // Толщина обводки. Все, что дальше 0.75 от центра, станет черным
    float outline_thickness = 0.75;

    // Определяем, где мы: на краю или в центре
    if (dist > outline_thickness) {
        fragColor = vec4(outline_color, 1.0);
    } else {
        fragColor = vec4(f_color, 1.0);
    }
}