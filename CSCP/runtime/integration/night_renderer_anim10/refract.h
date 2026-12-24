#pragma once
#include <windows.h>
#include <GL/gl.h>
#include <cstdio>

namespace refract {
void DeleteContext(HGLRC context);
void OpenContext(HGLRC context, FILE* log, bool enabled);
PROC ResolveExtension(LPCSTR name, PROC native);
void Clear(GLbitfield mask);
void BindTexture(GLenum target, GLuint id);
void Image(GLenum target, GLint level, GLsizei width, GLsizei height,
           GLenum format, GLenum type, const void* pixels);
void DrawElements(GLenum mode, GLsizei count, GLenum type, const void* indices);
void DrawArrays(GLenum mode, GLint first, GLsizei count);
}
