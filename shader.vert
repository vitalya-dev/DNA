#version 330

// Входящие данные из Python (координаты и цвет)
in vec3 in_position;
in vec3 in_color;

// Исходящие данные для фрагментного шейдера
out vec3 v_color;

// Матрицы для 3D (проекция и положение камеры/модели)
uniform mat4 m_proj;
uniform mat4 m_modelview;

void main() {
    // Просто передаем цвет дальше
    v_color = in_color;
    
    // Умножаем координаты на матрицы, чтобы получить 3D перспективу
    gl_Position = m_proj * m_modelview * vec4(in_position, 1.0);
}