#version 330

in vec3 v_color;
in vec2 v_uv;
in vec3 v_obj_pos;

out vec4 fragColor;

uniform sampler2D pencil_texture;

void main() {
    float dist = abs(v_uv.y);
    vec3 outline_color = vec3(0.0, 0.0, 0.0);
    float outline_thickness = 0.75;

    if (dist > outline_thickness) {
        fragColor = vec4(outline_color, 1.0);
    } else {
        // 1. Координаты штриховки привязаны к модели
        vec2 model_uv = v_obj_pos.xy * 4.0;
        
        // 2. Читаем текстуру (берем один канал, например R, так как она черно-белая)
        // Значение будет около 0.0 на линиях штриховки и 1.0 на белом фоне
        float stroke_intensity = texture(pencil_texture, model_uv).r;
        
        // 3. Создаем цвет самого карандаша для штрихов.
        // Чтобы он смотрелся органично, сделаем его темнее и насыщеннее, 
        // умножив базовый цвет ДНК на 0.4.
        vec3 pencil_color = v_color * 0.4;
        
        // Если хочешь, чтобы ВСЕ штрихи были, например, строго синими или бордовыми, 
        // можно захардкодить любой цвет вместо умножения:
        // vec3 pencil_color = vec3(0.4, 0.1, 0.2); 

        // 4. Магия смешивания:
        // Если stroke_intensity = 1.0 (белый фон текстуры) -> выберется v_color.
        // Если stroke_intensity = 0.0 (черный штрих) -> выберется цвет цветного карандаша pencil_color.
        vec3 final_color = mix(pencil_color, v_color, stroke_intensity);
        
        fragColor = vec4(final_color, 1.0);
    }
}