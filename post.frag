#version 330

in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D screen_texture;
uniform float pixel_size; // Размер "ретро-пикселя" (например, 4.0 или 8.0)
uniform vec2 resolution;  // Текущее разрешение окна

void main() {
    // 1. Вычисляем размер одного блока пикселизации относительно экрана
    float dx = pixel_size / resolution.x;
    float dy = pixel_size / resolution.y;
    
    // 2. Округляем текущие UV-координаты. 
    // floor() отбрасывает дробную часть, создавая ступенчатый (пиксельный) эффект
    vec2 pixelated_uv = vec2(dx * floor(v_uv.x / dx), dy * floor(v_uv.y / dy));
    
    // 3. Берем цвет из нашей отрендеренной сцены по "ступенчатым" координатам
    fragColor = texture(screen_texture, pixelated_uv);
}