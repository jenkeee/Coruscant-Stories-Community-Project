// Feed the proven glass pass and the unchanged NIGHT renderer from one proxy.
#define refract night_refract
#include "refract.h"
#undef refract
#include "glass_pass.h"
#ifdef CS_MASK_FEATS_REVIEW
namespace mask_feats { void frame(); }
#endif

namespace refract {
void OpenContext(HGLRC context, FILE* log, bool enabled) {
    night_refract::OpenContext(context, log, enabled);
    glass::MakeCurrent(context);
}

void DeleteContext(HGLRC context) {
    glass::DeleteContext(context);
    night_refract::DeleteContext(context);
}

PROC ResolveExtension(LPCSTR name, PROC native) {
    return night_refract::ResolveExtension(name, native);
}

void Clear(GLbitfield mask) {
#ifdef CS_MASK_FEATS_REVIEW
    mask_feats::frame();
#endif
    glass::Clear(mask);
    night_refract::Clear(mask);
}

void BindTexture(GLenum target, GLuint id) {
    night_refract::BindTexture(target, id);
}

void Image(GLenum target, GLint level, GLsizei width, GLsizei height,
           GLenum format, GLenum type, const void* pixels) {
    night_refract::Image(target, level, width, height, format, type, pixels);
}

void DrawElements(GLenum mode, GLsizei count, GLenum type, const void* indices) {
    if (!glass::DeferElements(mode, count, type, indices)) {
        night_refract::DrawElements(mode, count, type, indices);
    }
}

void DrawArrays(GLenum mode, GLint first, GLsizei count) {
    night_refract::DrawArrays(mode, first, count);
}
}
