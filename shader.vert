#version 330

// Входящие данные из Python
in vec3 in_position;
in vec3 in_color;
in vec2 in_uv;

// Передаем данные дальше во фрагментный шейдер
out vec3 v_color;
out vec2 v_uv;

// Матрицы 3D проекции
uniform mat4 m_proj;
uniform mat4 m_modelview;

void main() {
    v_color = in_color;
    v_uv = in_uv;
    
    // Переводим 3D координаты в 2D пространство экрана
    gl_Position = m_proj * m_modelview * vec4(in_position, 1.0);
}