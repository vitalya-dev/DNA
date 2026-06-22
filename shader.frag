#version 330

// Получаем данные из вершинного шейдера
in vec3 v_color;
in vec2 v_uv;

// Итоговый цвет пикселя
out vec4 fragColor;

void main() {
    // f_uv.y (или просто v_uv.y) идет от -1.0 до 1.0 поперек каждой ленты.
    // Берем модуль: теперь 0.0 — это центр ленты, а 1.0 — верхний и нижний края.
    float dist = abs(v_uv.y);

    vec3 outline_color = vec3(0.0, 0.0, 0.0);
    
    // Толщина обводки: все, что дальше 0.75 от центра, станет черным контуром
    float outline_thickness = 0.75;

    if (dist > outline_thickness) {
        fragColor = vec4(outline_color, 1.0);
    } else {
        fragColor = vec4(v_color, 1.0);
    }
}