#version 330

// Получаем данные из вершинного шейдера
in vec3 v_color;
in vec2 v_uv;

// Итоговый цвет пикселя
out vec4 fragColor;

// 1. Функция генерации случайных чисел на основе позиции пикселя
float rand(vec2 co) {
    return fract(sin(dot(co.xy, vec2(12.9898, 78.233))) * 43758.5453);
}

// 2. Функция создания текстурного шума (карандашная зернистость)
float pencil_noise(vec2 p) {
    vec2 ip = floor(p);
    vec2 fp = fract(p);
    
    // Плавное сглаживание штрихов (интерполяция)
    vec2 u = fp * fp * (3.0 - 2.0 * fp);
    
    // Смешиваем случайные точки вокруг пикселя
    float a = rand(ip);
    float b = rand(ip + vec2(1.0, 0.0));
    float c = rand(ip + vec2(0.0, 1.0));
    float d = rand(ip + vec2(1.0, 1.0));
    
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

void main() {
    // Временная стандартная логика, пока мы не смешали шум с цветом
    float dist = abs(v_uv.y);
    vec3 outline_color = vec3(0.0, 0.0, 0.0);
    float outline_thickness = 0.75;

    if (dist > outline_thickness) {
        fragColor = vec4(outline_color, 1.0);
    } else {
        fragColor = vec4(v_color, 1.0);
    }
}