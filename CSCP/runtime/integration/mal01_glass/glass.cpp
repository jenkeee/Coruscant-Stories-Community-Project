// D16B late pass. The production binding is read from the installed build, not a save.
#include "dispatch.h"
#include "indices.h"
#include "glass_pass.h"
#ifndef CORUSCANT_GLASS_PRODUCTION
#include "refract.h"
#endif
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>

#define GL(fn) reinterpret_cast<decltype(&fn)>(Resolve(INDEX_##fn))

namespace {
// Fingerprints of the exact native indexed draws, not of a texture or ResRef alone.
constexpr unsigned paneIndices[] = {3480857602u, 3012830188u};
constexpr unsigned paneVertices[] = {2774226536u, 2993172288u};
constexpr GLenum elementArrayBufferBinding = 0x8895;
constexpr GLenum vertexArrayBufferBinding = 0x8896;
constexpr GLenum activeTexture = 0x84e0;
constexpr GLint texture0 = 0x84c0;

struct Binding {
    char magic[8];
    unsigned indexCount, indexHash, vertexHash;
    GLfloat doorX, doorY, doorZ, doorCos, doorSin;
};
static_assert(sizeof(Binding) == 40, "coruscant-glass.bin layout");

#ifdef CORUSCANT_GLASS_PRODUCTION
bool readBinding(Binding& binding) {
    wchar_t file[MAX_PATH]{};
    const DWORD length = GetModuleFileNameW(nullptr, file, _countof(file));
    if (!length || length >= _countof(file)) return false;
    auto* name = wcsrchr(file, L'\\');
    if (!name || _wcsicmp(name + 1, L"swkotor.exe") != 0 ||
        wcscpy_s(name + 1, _countof(file) - (name + 1 - file), L"coruscant-glass.bin")) return false;
    FILE* input{};
    if (_wfopen_s(&input, file, L"rb") != 0) return false;
    const bool complete = fread(&binding, sizeof(binding), 1, input) == 1 &&
        fgetc(input) == EOF && !ferror(input);
    fclose(input);
    return complete && memcmp(binding.magic, "CSGLASS1", 8) == 0 &&
        binding.indexCount >= 3 && binding.indexCount <= 4096 && binding.indexCount % 3 == 0 &&
        std::isfinite(binding.doorX) && std::isfinite(binding.doorY) && std::isfinite(binding.doorZ) &&
        std::abs(binding.doorCos * binding.doorCos + binding.doorSin * binding.doorSin - 1.0f) < 0.001f;
}
#endif

struct Light {
    bool enabled;
    GLfloat ambient[4], diffuse[4], specular[4], position[4];
    GLfloat attenuation[3];
};
struct Pane {
    GLfloat model[16], projection[16], color[4];
    GLfloat diffuse[4], ambient[4], specular[4], emission[4], shine;
    GLfloat vertex[30][8];
    GLushort indices[78];
    GLint texture, cullMode, front, depthFunc, src, dst;
    Light lights[8];
    bool lighting, cull;
};
struct Scene {
    HGLRC context{};
    Pane queue[2]{};
    Binding binding{};
    GLfloat cabinModel[16]{};
    unsigned pending{}, frame{}, seen{}, writes{}, discarded{};
    bool configured{}, enabled{}, cabinSeen{};
    FILE* log{};
};
thread_local Scene scene;
unsigned hashBytes(const void* ptr, unsigned n) {
    auto bytes = static_cast<const unsigned char*>(ptr);
    unsigned hash = 2166136261u;
    for (unsigned i = 0; i < n; ++i) hash = (hash ^ bytes[i]) * 16777619u;
    return hash;
}
void saveLight(GLenum id, Light& light) {
    light.enabled=GL(glIsEnabled)(id)!=0;
    if(!light.enabled) return;
    auto get=GL(glGetLightfv);
    get(id,GL_AMBIENT,light.ambient);
    get(id,GL_DIFFUSE,light.diffuse);
    get(id,GL_SPECULAR,light.specular);
    get(id,GL_POSITION,light.position);
    for(int k=0;k<3;++k)get(id,GL_CONSTANT_ATTENUATION+k,&light.attenuation[k]);
}
void replayLight(GLenum id,const Light& light) {
    if(!light.enabled){GL(glDisable)(id);return;}
    GL(glEnable)(id);
    auto set=GL(glLightfv);
    set(id,GL_AMBIENT,light.ambient);
    set(id,GL_DIFFUSE,light.diffuse);
    set(id,GL_SPECULAR,light.specular);
    set(id,GL_POSITION,light.position);
    for(int k=0;k<3;++k)set(id,GL_CONSTANT_ATTENUATION+k,&light.attenuation[k]);
}
const void* clientVertices(GLint expectedStride) {
    auto get=GL(glGetIntegerv);
    GLint stride{}, size{}, type{}, elementVbo{}, vertexVbo{};
    get(GL_VERTEX_ARRAY_STRIDE,&stride);
    if (stride != expectedStride || !GL(glIsEnabled)(GL_VERTEX_ARRAY)) return nullptr;
    get(GL_VERTEX_ARRAY_SIZE,&size);
    get(GL_VERTEX_ARRAY_TYPE,&type);
    get(elementArrayBufferBinding, &elementVbo);
    get(vertexArrayBufferBinding, &vertexVbo);
    if (elementVbo || vertexVbo || size != 3 || type != GL_FLOAT) return nullptr;
    void* data{};
    GL(glGetPointerv)(GL_VERTEX_ARRAY_POINTER, &data);
    return data;
}

void recognizeCabin(const void* indices) {
    const void* data = clientVertices(40);
    const auto& binding = scene.binding;
    if (!data || hashBytes(indices, 2 * binding.indexCount) != binding.indexHash ||
        hashBytes(data, 120) != binding.vertexHash) return;
    GL(glGetFloatv)(GL_MODELVIEW_MATRIX, scene.cabinModel);
    scene.cabinSeen = true;
}

bool isCabinDoor(const GLfloat* model) {
    // Deproject the pane origin relative to ca_v037_001 through the common,
    // rigid room basis. X varies with the native sliding clips. Y and Z do not.
    const GLfloat* room = scene.cabinModel;
    GLfloat delta[3] = {model[12]-room[12], model[13]-room[13], model[14]-room[14]};
    const auto along = [&](int column) {
        return room[column]*delta[0] + room[column+1]*delta[1] + room[column+2]*delta[2];
    };
    const auto& binding = scene.binding;
    const auto dx = along(0) - binding.doorX;
    const auto dy = along(4) - binding.doorY;
    return std::abs(binding.doorCos * dx + binding.doorSin * dy) < 5.0f &&
           std::abs(binding.doorCos * dy - binding.doorSin * dx) < 0.05f &&
           std::abs(along(8) - binding.doorZ) < 0.05f;
}

bool capture(const void* indices) {
    const void* data = clientVertices(32);
    if (!data) return false;
    const unsigned key = hashBytes(indices, 156);
    int which = -1;
    for (int i = 0; i < 2; ++i) if (key == paneIndices[i]) which = i;
    if (which < 0 || hashBytes(data, 940) != paneVertices[which]) return false;
    auto& p = scene.queue[scene.pending];
    GL(glGetFloatv)(GL_MODELVIEW_MATRIX, p.model);
    if (!isCabinDoor(p.model)) return false;
    auto get = GL(glGetIntegerv);
    GLint unit{};
    get(activeTexture, &unit);
    if (unit != texture0 || !GL(glIsEnabled)(GL_DEPTH_TEST) || !GL(glIsEnabled)(GL_BLEND)) return false;
    GL(glGetFloatv)(GL_PROJECTION_MATRIX, p.projection);
    get(GL_TEXTURE_BINDING_2D, &p.texture);
    get(GL_FRONT_FACE,&p.front);get(GL_CULL_FACE_MODE,&p.cullMode);
    get(GL_DEPTH_FUNC,&p.depthFunc);get(GL_BLEND_SRC,&p.src);get(GL_BLEND_DST,&p.dst);
    p.cull=GL(glIsEnabled)(GL_CULL_FACE)!=0;
    GLboolean write{};
    GL(glGetBooleanv)(GL_DEPTH_WRITEMASK,&write);
    if (!p.texture || p.src != GL_SRC_ALPHA || p.dst != GL_ONE_MINUS_SRC_ALPHA) return false;
    if (scene.log && (scene.seen++ < 12 || (scene.seen < 60000 && scene.seen % 2400 == 0))) {
        fprintf(scene.log,"frame=%u cabin pane=%d depth=%.3f tex=%d test=1 func=%x write=%d cull=%d/%x front=%x blend=%x/%x\n",
            scene.frame,which,-p.model[14],p.texture,
            p.depthFunc,write,p.cull,p.cullMode,p.front,p.src,p.dst);
        fflush(scene.log);
    }
    memcpy(p.vertex,data,sizeof(p.vertex));
    memcpy(p.indices,indices,sizeof(p.indices));
    GL(glGetFloatv)(GL_CURRENT_COLOR,p.color);
    auto mat=GL(glGetMaterialfv);
    mat(GL_FRONT,GL_DIFFUSE,p.diffuse);mat(GL_FRONT,GL_AMBIENT,p.ambient);
    mat(GL_FRONT,GL_SPECULAR,p.specular);mat(GL_FRONT,GL_EMISSION,p.emission);
    mat(GL_FRONT,GL_SHININESS,&p.shine);
    p.lighting=GL(glIsEnabled)(GL_LIGHTING)!=0;
    if(p.lighting)for(int i=0;i<8;++i)saveLight(GL_LIGHT0+i,p.lights[i]);
    ++scene.pending;
    return true;
}
void replay(const Pane& p) {
    GL(glMatrixMode)(GL_PROJECTION);
    GL(glLoadMatrixf)(p.projection);
    GL(glMatrixMode)(GL_MODELVIEW);
    GL(glLoadIdentity)();
    GL(glDisable)(GL_COLOR_MATERIAL);
    GL(glColor4fv)(p.color);
    if(p.lighting){
        GL(glEnable)(GL_LIGHTING);
        for(int i=0;i<8;++i)replayLight(GL_LIGHT0+i,p.lights[i]);
        auto mat=GL(glMaterialfv);
        mat(GL_FRONT_AND_BACK,GL_AMBIENT,p.ambient);mat(GL_FRONT_AND_BACK,GL_DIFFUSE,p.diffuse);
        mat(GL_FRONT_AND_BACK,GL_SPECULAR,p.specular);mat(GL_FRONT_AND_BACK,GL_EMISSION,p.emission);
        mat(GL_FRONT_AND_BACK,GL_SHININESS,&p.shine);
    }else GL(glDisable)(GL_LIGHTING);
    GL(glLoadMatrixf)(p.model);
    GL(glEnable)(GL_TEXTURE_2D);
    GL(glBindTexture)(GL_TEXTURE_2D,p.texture);
    GL(glTexEnvi)(GL_TEXTURE_ENV,GL_TEXTURE_ENV_MODE,GL_MODULATE);
    if(p.cull) GL(glEnable)(GL_CULL_FACE); else GL(glDisable)(GL_CULL_FACE);
    GL(glCullFace)(p.cullMode);
    GL(glFrontFace)(p.front);
    GL(glDepthFunc)(p.depthFunc);
    GL(glBlendFunc)(p.src,p.dst);
    GL(glBegin)(GL_TRIANGLES);
    for(auto i:p.indices) {
        const auto v=p.vertex[i];
        GL(glNormal3fv)(v+3);
        GL(glTexCoord2fv)(v+6);
        GL(glVertex3fv)(v);
    }
    GL(glEnd)();
}
void flush() {
    if(!scene.pending)return;
    GL(glPushAttrib)(GL_ALL_ATTRIB_BITS);
    GL(glMatrixMode)(GL_PROJECTION); GL(glPushMatrix)();
    GL(glMatrixMode)(GL_MODELVIEW); GL(glPushMatrix)();
    GL(glEnable)(GL_DEPTH_TEST);
    GL(glDepthMask)(GL_FALSE);
    GL(glEnable)(GL_BLEND);
    GL(glEnable)(GL_ALPHA_TEST);
    GL(glAlphaFunc)(GL_GREATER,0);
    GL(glDisable)(GL_STENCIL_TEST);
    GL(glColorMask)(1,1,1,1);
    std::sort(scene.queue,scene.queue+scene.pending,[](const Pane& a,const Pane& b){return a.model[14]<b.model[14];});
    for(unsigned n=0;n<scene.pending;++n) replay(scene.queue[n]);
    GL(glPopMatrix)();
    GL(glMatrixMode)(GL_PROJECTION); GL(glPopMatrix)();
    GL(glPopAttrib)();
    if(scene.log && (scene.writes++<6 || (scene.writes<60000 && scene.writes%600==0))) {
        fprintf(scene.log,"frame=%u replay=%u dropped=%u depthWrite=0\n",scene.frame,scene.pending,scene.discarded);
        fflush(scene.log);
    }
    scene.pending=0;
}
}
extern "C" void APIENTRY GlassDisable(GLenum cap) {
    // Stock corA03 finishes world geometry here, before the screen-space passes.
    if (cap == GL_DEPTH_TEST && scene.pending) flush();
    GL(glDisable)(cap);
}
namespace glass {
void MakeCurrent(HGLRC h) {
    if(h==scene.context)return;
    scene.discarded+=scene.pending;
    scene.pending=0;
    scene.context=h;
    scene.cabinSeen=false;
    if(!h || scene.configured)return;
    scene.configured=true;
#ifdef CORUSCANT_GLASS_PRODUCTION
    scene.enabled = readBinding(scene.binding);
#else
    // Keep the accepted, opt-in D16B comparator reproducible.
    scene.binding = {{}, 36, 1710856293u, 2052118433u, 0.0f, -17.96583f, 14.92791f, 1.0f, 0.0f};
    wchar_t file[MAX_PATH]{}, mode[4]{};
    if(GetEnvironmentVariableW(L"WB_GLASS_REVIEW",mode,4)!=1)return;
    scene.enabled = mode[0] == L'1';
    const DWORD length=GetEnvironmentVariableW(L"WB_GLASS_STATS",file,MAX_PATH);
    if(scene.enabled && length>0 && length<MAX_PATH){
        _wfopen_s(&scene.log,file,L"a");
        if (scene.log) { fputs("D16B stock-corA03 pass\n", scene.log); fflush(scene.log); }
    }
#endif
}
void DeleteContext(HGLRC h){if(h==scene.context)MakeCurrent(nullptr);}
void Clear(GLbitfield mask) {
    if(mask&GL_DEPTH_BUFFER_BIT) {
        scene.discarded+=scene.pending;
        scene.pending=0;
        scene.cabinSeen = false;
        ++scene.frame;
    }
}
bool DeferElements(GLenum mode, GLsizei count, GLenum type, const void* indices) {
    if (!scene.enabled || mode != GL_TRIANGLES || type != GL_UNSIGNED_SHORT || !indices) return false;
    if (!scene.cabinSeen && count == static_cast<GLsizei>(scene.binding.indexCount)) recognizeCabin(indices);
    return scene.cabinSeen && count == 78 && scene.pending < 2 && capture(indices);
}
}

#ifndef CORUSCANT_GLASS_PRODUCTION
namespace refract {
void OpenContext(HGLRC context, FILE*, bool) { glass::MakeCurrent(context); }
void DeleteContext(HGLRC context) { glass::DeleteContext(context); }
PROC ResolveExtension(LPCSTR, PROC native) { return native; }
void Clear(GLbitfield mask) { glass::Clear(mask); }
void BindTexture(GLenum, GLuint) {}
void Image(GLenum, GLint, GLsizei, GLsizei, GLenum, GLenum, const void*) {}
void DrawElements(GLenum mode, GLsizei count, GLenum type, const void* indices) {
    if (!glass::DeferElements(mode, count, type, indices)) GL(glDrawElements)(mode, count, type, indices);
}
void DrawArrays(GLenum mode,GLint start,GLsizei n){GL(glDrawArrays)(mode,start,n);}
}
#endif
