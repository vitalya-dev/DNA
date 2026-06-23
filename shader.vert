#version 330

in vec3 in_position;
in vec3 in_color;
in vec2 in_uv;

out vec3 v_color;
out vec2 v_uv;
out vec3 v_obj_pos; // Передаем 3D-позицию

uniform mat4 m_proj;
uniform mat4 m_modelview;

void main() {
    v_color = in_color;
    v_uv = in_uv;
    v_obj_pos = in_position; // Запоминаем локальные координаты точки
    
    gl_Position = m_proj * m_modelview * vec4(in_position, 1.0);
}