#version 330

// Получаем данные из вершинного шейдера
in vec3 v_color;
in vec2 v_uv;

// Итоговый цвет пикселя
out vec4 fragColor;

// Наша загруженная текстура из Python (слот 0)
uniform sampler2D pencil_texture;

void main() {
    float dist = abs(v_uv.y);
    vec3 outline_color = vec3(0.0, 0.0, 0.0);
    float outline_thickness = 0.75;

    // Если мы на краю — рисуем четкую черную обводку
    if (dist > outline_thickness) {
        fragColor = vec4(outline_color, 1.0);
    } else {
        // 1. Привязываем текстуру к экрану через gl_FragCoord.
        // Делим на 512.0, чтобы штрихи не были слишком мелкими.
        vec2 screen_uv = gl_FragCoord.xy / 512.0;
        
        // 2. Читаем цвет из твоей текстуры штриховки (она черно-белая)
        vec3 stroke = texture(pencil_texture, screen_uv).rgb;
        
        // 3. Твоя текстура имеет белый фон и черные линии.
        // Чтобы наложить только линии, мы просто умножаем цвет ДНК на текстуру!
        // Чем темнее линия штриха, тем сильнее она затемнит цвет под ней.
        vec3 final_color = v_color * stroke;
        
        fragColor = vec4(final_color, 1.0);
    }
}