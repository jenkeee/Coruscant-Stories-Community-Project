#include "dispatch.h"
#include "indices.h"
#include "refract.h"
#include <GL/gl.h>
#include <cstdio>
#include <cstring>

#if defined(CORUSCANT_GLASS_PRODUCTION) && defined(CS_MASK_FEATS_REVIEW)
namespace mask_feats { bool supported(); }
#endif

namespace {
INIT_ONCE dispatchOnce = INIT_ONCE_STATIC_INIT;
HMODULE systemGl{};
FILE* logFile{};
ULONGLONG started{};
bool isFixture{};
bool enableRefraction{};
unsigned copyCount{}, programCount{};
unsigned textureShaderCount{};

BOOL CALLBACK LoadSystemGl(PINIT_ONCE, PVOID, PVOID*) {
    wchar_t systemPath[MAX_PATH]{};
    if (!GetSystemDirectoryW(systemPath, MAX_PATH) || wcscat_s(systemPath,L"\\opengl32.dll"))
        return FALSE;
    systemGl = LoadLibraryExW(systemPath, nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32);
    if (!systemGl) return FALSE;
    for (unsigned index = 0; index != exportCount; ++index)
        dispatch[index] = reinterpret_cast<void*>(GetProcAddress(systemGl, exports[index]));
    wchar_t image[32768]{};
    const DWORD imageLength = GetModuleFileNameW(nullptr, image, _countof(image));
    wchar_t selectedImage[32768]{};
    const DWORD selectedLength = GetEnvironmentVariableW(
        L"CORUSCANT_NIGHT_GAME_EXE", selectedImage, _countof(selectedImage));
    wchar_t optIn[2]{};
    const bool diagnostic = imageLength != 0 && imageLength < _countof(image)
        && selectedLength == imageLength
        && GetEnvironmentVariableW(L"CORUSCANT_NIGHT_REFRACTION", optIn, _countof(optIn)) == 1
        && optIn[0] == L'1'
        && _wcsicmp(image, selectedImage) == 0;
#if defined(CORUSCANT_GLASS_PRODUCTION) && defined(CS_MASK_FEATS_REVIEW)
    enableRefraction = mask_feats::supported();
#else
    enableRefraction = diagnostic;
#endif
    isFixture = diagnostic && enableRefraction;
    if (isFixture) {
        started = GetTickCount64();
        _wfopen_s(&logFile, L"STAGE02-GL-TRACE.txt", L"w");
        if (logFile) {
            std::setvbuf(logFile, nullptr, _IONBF, 0);
            std::fputs("STAGE02 renderer observer active\n", logFile);
        }
    }
    return TRUE;
}

template<typename T> T Get(unsigned index) {
    return reinterpret_cast<T>(Resolve(index));
}

using ProgramString = void (APIENTRY*)(GLenum,GLenum,GLsizei,const void*);
ProgramString nativeProgramString{};

void APIENTRY RecordProgramString(GLenum target, GLenum format, GLsizei length, const void* src) {
    if (logFile && programCount++ < 64)
        std::fprintf(logFile, "%llu program target=0x%x format=0x%x len=%d\n",
            GetTickCount64()-started, target, format, length);
    nativeProgramString(target, format, length, src);
}
}

extern "C" void* __stdcall Resolve(unsigned index) {
    if (!InitOnceExecuteOnce(&dispatchOnce, LoadSystemGl, nullptr, nullptr) ||
        index >= exportCount || !dispatch[index])
        RaiseFailFastException(nullptr,nullptr,0);
    return dispatch[index];
}

extern "C" BOOL WINAPI ProbeMakeCurrent(HDC dc, HGLRC context) {
    const BOOL result = Get<decltype(&wglMakeCurrent)>(INDEX_wglMakeCurrent)(dc, context);
    if (result) {
        refract::OpenContext(context,logFile,enableRefraction);
        if (logFile)
            std::fprintf(logFile,"%llu context current\n",GetTickCount64()-started);
    }
    return result;
}

extern "C" BOOL WINAPI ProbeDeleteContext(HGLRC context) {
    const BOOL success=Get<decltype(&wglDeleteContext)>(INDEX_wglDeleteContext)(context);
    if (success) refract::DeleteContext(context);
    return success;
}
extern "C" PROC WINAPI ProbeGetProcAddress(LPCSTR name) {
    const PROC native = Get<decltype(&wglGetProcAddress)>(INDEX_wglGetProcAddress)(name);
    if (!native || !name || !enableRefraction) return native;
    if (logFile)
        std::fprintf(logFile,"%llu extension %s\n",GetTickCount64()-started,name);
    if (logFile && std::strcmp(name,"glProgramStringARB")==0) {
        nativeProgramString = reinterpret_cast<ProgramString>(native);
        return reinterpret_cast<PROC>(RecordProgramString);
    }
    return refract::ResolveExtension(name,native);
}

extern "C" void APIENTRY ProbeCopyImage(GLenum target, GLint level, GLenum format,
        GLint x, GLint y, GLsizei width, GLsizei height, GLint border) {
    if (logFile && (++copyCount<24 || copyCount%120==0))
        std::fprintf(logFile,"%llu copyimage %d %d %d %d fmt=0x%x n=%u\n",
                     GetTickCount64()-started,x,y,width,height,format,copyCount);
    Get<decltype(&glCopyTexImage2D)>(INDEX_glCopyTexImage2D)(target,level,format,x,y,width,height,border);
}

extern "C" void APIENTRY ProbeCopySubImage(GLenum target, GLint level, GLint xOffset,
        GLint yOffset, GLint x, GLint y, GLsizei width, GLsizei height) {
    if (logFile && (++copyCount<24 || copyCount%120==0))
        std::fprintf(logFile,"%llu copysub %d %d %d %d n=%u\n",
                     GetTickCount64()-started,x,y,width,height,copyCount);
    Get<decltype(&glCopyTexSubImage2D)>(INDEX_glCopyTexSubImage2D)(
        target,level,xOffset,yOffset,x,y,width,height);
}

extern "C" void APIENTRY ProbeTexEnvi(GLenum target, GLenum name, GLint param) {
    if (logFile && target==0x86DE && (++textureShaderCount<70 || textureShaderCount%120==0))
        std::fprintf(logFile,"%llu texture shader name=0x%x param=0x%x n=%u\n",
                     GetTickCount64()-started,name,param,textureShaderCount);
    Get<decltype(&glTexEnvi)>(INDEX_glTexEnvi)(target,name,param);
}

extern "C" void APIENTRY ProbeClear(GLbitfield mask) {
    refract::Clear(mask);
    Get<decltype(&glClear)>(INDEX_glClear)(mask);
}

extern "C" void APIENTRY ProbeBindTexture(GLenum target,GLuint id) {
    refract::BindTexture(target,id);
    Get<decltype(&glBindTexture)>(INDEX_glBindTexture)(target,id);
}

extern "C" void APIENTRY ProbeTexImage(GLenum target,GLint level,GLint internal,GLsizei width,
                                      GLsizei height,GLint border,GLenum format,GLenum type,const void* pixels) {
    refract::Image(target,level,width,height,format,type,pixels);
    Get<decltype(&glTexImage2D)>(INDEX_glTexImage2D)(target,level,internal,width,height,border,format,type,pixels);
}

extern "C" void APIENTRY ProbeDrawElements(GLenum mode,GLsizei count,GLenum type,const void* indices) {
    refract::DrawElements(mode,count,type,indices);
}

extern "C" void APIENTRY ProbeDrawArrays(GLenum mode,GLint first,GLsizei count) {
    refract::DrawArrays(mode,first,count);
}
