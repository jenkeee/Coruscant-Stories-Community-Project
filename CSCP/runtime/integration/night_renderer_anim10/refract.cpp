#include "refract.h"
#include "dispatch.h"
#include "indices.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <unordered_map>
#include <unordered_set>

namespace refract {
namespace {
constexpr GLenum textureUnit0=0x84C0;
constexpr GLenum fragmentProgram=0x8804;
constexpr GLenum programFormat=0x8875;
constexpr GLenum programBinding=0x8677;
constexpr GLenum programErrorPosition=0x864B;
constexpr GLenum clampToEdge=0x812F;
constexpr GLenum rgb8=0x8051;
constexpr GLenum bgr=0x80e0, bgra=0x80e1;
constexpr GLenum reservedSourceUnit=textureUnit0+3;

using ActiveTexture=void (APIENTRY*)(GLenum);
using GenPrograms=void (APIENTRY*)(GLsizei,GLuint*);
using BindProgram=void (APIENTRY*)(GLenum,GLuint);
using ProgramString=void (APIENTRY*)(GLenum,GLenum,GLsizei,const void*);
using ProgramParameter=void (APIENTRY*)(GLenum,GLuint,GLfloat,GLfloat,GLfloat,GLfloat);
using GetProgram=void (APIENTRY*)(GLenum,GLenum,GLint*);

ActiveTexture nativeActiveTexture{};
GenPrograms genPrograms{};
BindProgram bindProgram{};
ProgramString programString{};
ProgramParameter programParameter{};
GetProgram getProgram{};

struct Effects {
    HGLRC context{};
    FILE* log{};
    bool enabled{};
    bool attempted{};
    bool ready{};
    unsigned active{};
    unsigned depth{};
    std::array<GLuint,16> textures{};
    GLuint fieldMarker{}, exitMarker{};
    std::unordered_set<GLuint> checkedTextures;
    GLuint sceneColor{}, fieldProgram{}, exitProgram{};
    GLsizei width{},height{};
    bool copied{};
    ULONGLONG capturedAt{}, started{};
    unsigned fieldDraws{}, exitDraws{}, copiedFrames{};
};
std::unordered_map<HGLRC,Effects> contexts;
Effects disabled;
FILE* fixtureLog{};
bool fixtureEnabled{};
thread_local Effects* current=&disabled;
BOOL (WINAPI* makeContextCurrentARB)(HDC,HDC,HGLRC){};
#define effect (*current)

constexpr const char* fieldSource=R"(!!ARBfp1.0
TEMP uv, wave;
ADD uv, fragment.position, -program.local[2];
MUL uv, uv, program.local[0];
MAD wave.x, uv.y, 37.0, program.local[1].x;
MAD wave.y, uv.x, 21.0, -program.local[1].x;
SIN wave.x, wave.x;
COS wave.y, wave.y;
MAD uv.x, wave.x, program.local[1].y, uv.x;
MAD uv.y, wave.y, program.local[1].z, uv.y;
TEX result.color, uv, texture[3], 2D;
END
)";

constexpr const char* exitSource=R"(!!ARBfp1.0
TEMP uv, wave, strength;
ADD uv, fragment.position, -program.local[2];
MUL uv, uv, program.local[0];
MAD wave.x, uv.y, 78.0, program.local[1].x;
MAD wave.x, uv.x, -12.0, wave.x;
SIN wave.x, wave.x;
MAD_SAT wave.x, wave.x, 1.3, -0.36;
MUL strength.x, wave.x, program.local[1].w;
MUL result.color.rgb, strength.x, {0.15,0.21,0.61,1.0};
MOV result.color.a, strength.x;
END
)";

template<typename T> T System(unsigned index) {
    return reinterpret_cast<T>(Resolve(index));
}

void APIENTRY RecordActiveTexture(GLenum texture) {
    nativeActiveTexture(texture);
    if (texture>=textureUnit0 && texture<textureUnit0+effect.textures.size())
        effect.active=texture-textureUnit0;
}

PROC Extension(const char* name) {
    return System<decltype(&wglGetProcAddress)>(INDEX_wglGetProcAddress)(name);
}

bool Compile(GLuint& slot,const char* text) {
    genPrograms(1,&slot);
    bindProgram(fragmentProgram,slot);
    programString(fragmentProgram,programFormat,static_cast<GLsizei>(std::strlen(text)),text);
    GLint error=-1;
    System<decltype(&glGetIntegerv)>(INDEX_glGetIntegerv)(programErrorPosition,&error);
    if (error>=0 && effect.log)
        std::fprintf(effect.log,"fragment program error pos=%d %s\n",error,
            System<decltype(&glGetString)>(INDEX_glGetString)(0x8874));
    return error<0;
}

bool Prepare() {
    if (effect.attempted) return effect.ready;
    effect.attempted=true;
    if (!nativeActiveTexture)
        nativeActiveTexture=reinterpret_cast<ActiveTexture>(Extension("glActiveTextureARB"));
    genPrograms=reinterpret_cast<GenPrograms>(Extension("glGenProgramsARB"));
    bindProgram=reinterpret_cast<BindProgram>(Extension("glBindProgramARB"));
    programString=reinterpret_cast<ProgramString>(Extension("glProgramStringARB"));
    programParameter=reinterpret_cast<ProgramParameter>(Extension("glProgramLocalParameter4fARB"));
    getProgram=reinterpret_cast<GetProgram>(Extension("glGetProgramivARB"));
    GLint units=0;
    auto query=System<decltype(&glGetIntegerv)>(INDEX_glGetIntegerv);
    query(0x8872,&units);  // GL_MAX_TEXTURE_IMAGE_UNITS
    if (units<4 || !nativeActiveTexture || !genPrograms || !bindProgram ||
        !programString || !programParameter || !getProgram) return false;
    GLint original=0;
    getProgram(fragmentProgram,programBinding,&original);
    effect.ready=Compile(effect.fieldProgram,fieldSource) && Compile(effect.exitProgram,exitSource);
    bindProgram(fragmentProgram,static_cast<GLuint>(original));
    if (effect.ready)
        System<decltype(&glGenTextures)>(INDEX_glGenTextures)(1,&effect.sceneColor);
    if (effect.log)
        std::fprintf(effect.log,"fragment programs %s, texture units=%d\n",effect.ready?"ready":"failed",units);
    return effect.ready;
}

void RecoverMarker() {
    const auto id=effect.textures[0];
    if (!id || (effect.fieldMarker && effect.exitMarker) || !nativeActiveTexture ||
        !effect.checkedTextures.insert(id).second) return;
    nativeActiveTexture(textureUnit0);
    auto query=System<decltype(&glGetTexLevelParameteriv)>(INDEX_glGetTexLevelParameteriv);
    GLint width=0, height=0;
    query(GL_TEXTURE_2D,0,GL_TEXTURE_WIDTH,&width);
    query(GL_TEXTURE_2D,0,GL_TEXTURE_HEIGHT,&height);
    if (width==8 && (height==128 || height==256)) {
        std::array<unsigned char,8*256*4> pixels{};
        System<decltype(&glPushClientAttrib)>(INDEX_glPushClientAttrib)(GL_CLIENT_PIXEL_STORE_BIT);
        auto store=System<decltype(&glPixelStorei)>(INDEX_glPixelStorei);
        store(GL_PACK_ALIGNMENT,1);
        store(GL_PACK_ROW_LENGTH,0);
        store(GL_PACK_SKIP_ROWS,0);
        store(GL_PACK_SKIP_PIXELS,0);
        System<decltype(&glGetTexImage)>(INDEX_glGetTexImage)(GL_TEXTURE_2D,0,GL_RGBA,GL_UNSIGNED_BYTE,pixels.data());
        System<decltype(&glPopClientAttrib)>(INDEX_glPopClientAttrib)();
        if (height==128 && pixels[0]==62 && pixels[1]==173 && pixels[2]==85) effect.fieldMarker=id;
        if (height==256 && pixels[0]==231 && pixels[1]==83 && pixels[2]==51) effect.exitMarker=id;
    }
    nativeActiveTexture(textureUnit0+effect.active);
}

bool FieldTexture() {return effect.fieldMarker && effect.textures[0]==effect.fieldMarker;}
bool ExitTexture() {return effect.exitMarker && effect.textures[0]==effect.exitMarker;}

class ActiveEffect {
public:
    ActiveEffect() {
        if (!effect.enabled || !effect.context || effect.depth) return;
        RecoverMarker();
        if (!FieldTexture() && !ExitTexture()) return;
        GLfloat diffuse[4]{};
        System<decltype(&glGetMaterialfv)>(INDEX_glGetMaterialfv)(GL_FRONT,GL_DIFFUSE,diffuse);
        if (diffuse[3]<.003f || !Prepare())
            return;
        const auto query=System<decltype(&glGetIntegerv)>(INDEX_glGetIntegerv);
        query(GL_VIEWPORT,viewport);
        if (viewport[2]<320 || viewport[3]<240)
            return;
        const bool field=FieldTexture();
        const ULONGLONG now=GetTickCount64();
        const auto push=System<decltype(&glPushAttrib)>(INDEX_glPushAttrib);
        const auto disable=System<decltype(&glDisable)>(INDEX_glDisable);
        const auto enable=System<decltype(&glEnable)>(INDEX_glEnable);
        const auto bind=System<decltype(&glBindTexture)>(INDEX_glBindTexture);
        push(GL_ENABLE_BIT | GL_TEXTURE_BIT | GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        savedUnit=effect.active;
        getProgram(fragmentProgram,programBinding,&previous);
        disable(GL_ALPHA_TEST);
        disable(GL_FOG);
        System<decltype(&glDepthMask)>(INDEX_glDepthMask)(GL_FALSE);
        if (field) {
            disable(GL_BLEND);
            nativeActiveTexture(reservedSourceUnit);
            bind(GL_TEXTURE_2D,effect.sceneColor);
            CopyScene(now);
        } else {
            enable(GL_BLEND);
            System<decltype(&glBlendFunc)>(INDEX_glBlendFunc)(GL_SRC_ALPHA,GL_ONE);
        }
        bindProgram(fragmentProgram,field?effect.fieldProgram:effect.exitProgram);
        programParameter(fragmentProgram,0,1.0f/viewport[2],1.0f/viewport[3],0.0f,0.0f);
        programParameter(fragmentProgram,2,static_cast<float>(viewport[0]),static_cast<float>(viewport[1]),0.0f,0.0f);
        const auto phase=static_cast<float>(std::fmod(static_cast<double>(now)*.021,6.28318530718));
        if (field) {
            const float strength=std::min(1.0f,diffuse[3]/.34f);
            programParameter(fragmentProgram,1,phase,.0037f*strength,.0030f*strength,1.0f);
        } else {
            programParameter(fragmentProgram,1,-2.0f*phase,0.0f,0.0f,.85f*diffuse[3]);
        }
        enable(fragmentProgram);
        nativeActiveTexture(textureUnit0+savedUnit);
        active=true;
        ++effect.depth;
        unsigned& draws=field?effect.fieldDraws:effect.exitDraws;
        if (effect.log && (++draws<3 || draws%240==0))
            std::fprintf(effect.log,"%llu %s draw %u viewport=%d,%d %dx%d frame copies=%u\n",
                now-effect.started, field?"refraction":"removal",draws,viewport[0],viewport[1],
                viewport[2],viewport[3],effect.copiedFrames);
    }

    ~ActiveEffect() {
        if (!active) return;
        bindProgram(fragmentProgram,static_cast<GLuint>(previous));
        System<decltype(&glPopAttrib)>(INDEX_glPopAttrib)();
        nativeActiveTexture(textureUnit0+savedUnit);
        --effect.depth;
    }

private:
    void CopyScene(ULONGLONG now) {
        const int width=viewport[2], height=viewport[3];
        if (width!=effect.width || height!=effect.height) {
            const auto param=System<decltype(&glTexParameteri)>(INDEX_glTexParameteri);
            param(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
            param(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
            param(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,clampToEdge);
            param(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,clampToEdge);
            const auto tex=System<decltype(&glTexImage2D)>(INDEX_glTexImage2D);
            tex(GL_TEXTURE_2D,0,rgb8,width,height,0,GL_RGB,GL_UNSIGNED_BYTE,nullptr);
            effect.width=width;
            effect.height=height;
            effect.copied=false;
        }
        if (!effect.copied || now-effect.capturedAt>25) {
            System<decltype(&glCopyTexSubImage2D)>(INDEX_glCopyTexSubImage2D)(
                GL_TEXTURE_2D,0,0,0,viewport[0],viewport[1],width,height);
            effect.copied=true;
            effect.capturedAt=now;
            ++effect.copiedFrames;
        }
        // gl_FragCoord refers to the framebuffer, while the copied texture starts at its viewport.
        // The shader subtracts the viewport origin before sampling the local texture.
    }

    bool active{};
    GLint viewport[4]{};
    GLint previous{};
    unsigned savedUnit{};
};
}

void OpenContext(HGLRC context, FILE* log, bool enabled) {
    fixtureLog=log; fixtureEnabled=enabled;
    if (!context) {current=&disabled; return;}
    auto [slot,inserted]=contexts.try_emplace(context);
    current=&slot->second;
    if (!inserted) return;
    effect.context=context;
    effect.log=log;
    effect.enabled=enabled;
    effect.started=GetTickCount64();
}

void DeleteContext(HGLRC context) {
    if (effect.context==context) current=&disabled;
    contexts.erase(context);
}

BOOL WINAPI SetupArbContext(HDC draw,HDC read,HGLRC context) {
    FILE* log=fixtureLog;
    const bool enabled=fixtureEnabled;
    const BOOL success=makeContextCurrentARB(draw,read,context);
    if (success) OpenContext(context,log,enabled);
    return success;
}
PROC ResolveExtension(LPCSTR name, PROC native) {
    if (std::strcmp(name,"wglMakeContextCurrentARB")==0) {
        makeContextCurrentARB=reinterpret_cast<decltype(makeContextCurrentARB)>(native);
        return reinterpret_cast<PROC>(SetupArbContext);
    }
    if (std::strcmp(name,"glActiveTextureARB")==0 || std::strcmp(name,"glActiveTexture")==0) {
        nativeActiveTexture=reinterpret_cast<ActiveTexture>(native);
        return reinterpret_cast<PROC>(RecordActiveTexture);
    }
    return native;
}

void Clear(GLbitfield mask) {
    if (mask & GL_COLOR_BUFFER_BIT) effect.copied=false;
}

void BindTexture(GLenum target,GLuint id) {
    if (target==GL_TEXTURE_2D) effect.textures[effect.active]=id;
}

void Image(GLenum target,GLint level,GLsizei width,GLsizei height,GLenum format,
        GLenum type,const void* pixels) {
    if (effect.enabled && level==0 && target==GL_TEXTURE_2D)
        effect.checkedTextures.erase(effect.textures[effect.active]);
    if (!effect.enabled || target!=GL_TEXTURE_2D || level!=0 || width!=8 ||
        (height!=128 && height!=256) || type!=GL_UNSIGNED_BYTE || !pixels)
        return;
    if (format!=GL_RGB && format!=GL_RGBA && format!=bgr && format!=bgra)
        return;
    const auto* data=static_cast<const unsigned char*>(pixels);
    const bool swapped=format==bgr || format==bgra;
    const unsigned r=data[swapped?2:0],g=data[1],b=data[swapped?0:2];
    if (height==128 && r==62 && g==173 && b==85)
        effect.fieldMarker=effect.textures[effect.active];
    else if (height==256 && r==231 && g==83 && b==51)
        effect.exitMarker=effect.textures[effect.active];
    if (effect.log)
        std::fprintf(effect.log,"marker upload 8x%d rgb=(%u,%u,%u) id=%u\n",height,r,g,b,
            effect.textures[effect.active]);
}

void DrawElements(GLenum mode,GLsizei count,GLenum type,const void* indices) {
    ActiveEffect active;
    System<decltype(&glDrawElements)>(INDEX_glDrawElements)(mode,count,type,indices);
}

void DrawArrays(GLenum mode,GLint first,GLsizei count) {
    ActiveEffect active;
    System<decltype(&glDrawArrays)>(INDEX_glDrawArrays)(mode,first,count);
}
}
