#version 330

in vec3 in_position;
in vec2 in_texcoord_0;

out vec2 v_uv;

void main() {
    // Просто передаем UV-координаты дальше во фрагментный шейдер
    v_uv = in_texcoord_0;
    
    // Полноэкранный квад уже имеет координаты от -1 до 1, 
    // поэтому матрицы проекции и вида нам здесь не нужны
    gl_Position = vec4(in_position, 1.0);
}