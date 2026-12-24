#pragma once
#include <windows.h>
#include <GL/gl.h>

namespace glass {
void MakeCurrent(HGLRC context);
void DeleteContext(HGLRC context);
void Clear(GLbitfield mask);
bool DeferElements(GLenum mode, GLsizei count, GLenum type, const void* indices);
}
