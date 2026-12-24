#include "dispatch.h"
void* dispatch[368] = {};
const char* const exports[] = {
    "GlmfBeginGlsBlock",
    "GlmfCloseMetaFile",
    "GlmfEndGlsBlock",
    "GlmfEndPlayback",
    "GlmfInitPlayback",
    "GlmfPlayGlsRecord",
    "glAccum",
    "glAlphaFunc",
    "glAreTexturesResident",
    "glArrayElement",
    "glBegin",
    "glBindTexture",
    "glBitmap",
    "glBlendFunc",
    "glCallList",
    "glCallLists",
    "glClear",
    "glClearAccum",
    "glClearColor",
    "glClearDepth",
    "glClearIndex",
    "glClearStencil",
    "glClipPlane",
    "glColor3b",
    "glColor3bv",
    "glColor3d",
    "glColor3dv",
    "glColor3f",
    "glColor3fv",
    "glColor3i",
    "glColor3iv",
    "glColor3s",
    "glColor3sv",
    "glColor3ub",
    "glColor3ubv",
    "glColor3ui",
    "glColor3uiv",
    "glColor3us",
    "glColor3usv",
    "glColor4b",
    "glColor4bv",
    "glColor4d",
    "glColor4dv",
    "glColor4f",
    "glColor4fv",
    "glColor4i",
    "glColor4iv",
    "glColor4s",
    "glColor4sv",
    "glColor4ub",
    "glColor4ubv",
    "glColor4ui",
    "glColor4uiv",
    "glColor4us",
    "glColor4usv",
    "glColorMask",
    "glColorMaterial",
    "glColorPointer",
    "glCopyPixels",
    "glCopyTexImage1D",
    "glCopyTexImage2D",
    "glCopyTexSubImage1D",
    "glCopyTexSubImage2D",
    "glCullFace",
    "glDebugEntry",
    "glDeleteLists",
    "glDeleteTextures",
    "glDepthFunc",
    "glDepthMask",
    "glDepthRange",
    "glDisable",
    "glDisableClientState",
    "glDrawArrays",
    "glDrawBuffer",
    "glDrawElements",
    "glDrawPixels",
    "glEdgeFlag",
    "glEdgeFlagPointer",
    "glEdgeFlagv",
    "glEnable",
    "glEnableClientState",
    "glEnd",
    "glEndList",
    "glEvalCoord1d",
    "glEvalCoord1dv",
    "glEvalCoord1f",
    "glEvalCoord1fv",
    "glEvalCoord2d",
    "glEvalCoord2dv",
    "glEvalCoord2f",
    "glEvalCoord2fv",
    "glEvalMesh1",
    "glEvalMesh2",
    "glEvalPoint1",
    "glEvalPoint2",
    "glFeedbackBuffer",
    "glFinish",
    "glFlush",
    "glFogf",
    "glFogfv",
    "glFogi",
    "glFogiv",
    "glFrontFace",
    "glFrustum",
    "glGenLists",
    "glGenTextures",
    "glGetBooleanv",
    "glGetClipPlane",
    "glGetDoublev",
    "glGetError",
    "glGetFloatv",
    "glGetIntegerv",
    "glGetLightfv",
    "glGetLightiv",
    "glGetMapdv",
    "glGetMapfv",
    "glGetMapiv",
    "glGetMaterialfv",
    "glGetMaterialiv",
    "glGetPixelMapfv",
    "glGetPixelMapuiv",
    "glGetPixelMapusv",
    "glGetPointerv",
    "glGetPolygonStipple",
    "glGetString",
    "glGetTexEnvfv",
    "glGetTexEnviv",
    "glGetTexGendv",
    "glGetTexGenfv",
    "glGetTexGeniv",
    "glGetTexImage",
    "glGetTexLevelParameterfv",
    "glGetTexLevelParameteriv",
    "glGetTexParameterfv",
    "glGetTexParameteriv",
    "glHint",
    "glIndexMask",
    "glIndexPointer",
    "glIndexd",
    "glIndexdv",
    "glIndexf",
    "glIndexfv",
    "glIndexi",
    "glIndexiv",
    "glIndexs",
    "glIndexsv",
    "glIndexub",
    "glIndexubv",
    "glInitNames",
    "glInterleavedArrays",
    "glIsEnabled",
    "glIsList",
    "glIsTexture",
    "glLightModelf",
    "glLightModelfv",
    "glLightModeli",
    "glLightModeliv",
    "glLightf",
    "glLightfv",
    "glLighti",
    "glLightiv",
    "glLineStipple",
    "glLineWidth",
    "glListBase",
    "glLoadIdentity",
    "glLoadMatrixd",
    "glLoadMatrixf",
    "glLoadName",
    "glLogicOp",
    "glMap1d",
    "glMap1f",
    "glMap2d",
    "glMap2f",
    "glMapGrid1d",
    "glMapGrid1f",
    "glMapGrid2d",
    "glMapGrid2f",
    "glMaterialf",
    "glMaterialfv",
    "glMateriali",
    "glMaterialiv",
    "glMatrixMode",
    "glMultMatrixd",
    "glMultMatrixf",
    "glNewList",
    "glNormal3b",
    "glNormal3bv",
    "glNormal3d",
    "glNormal3dv",
    "glNormal3f",
    "glNormal3fv",
    "glNormal3i",
    "glNormal3iv",
    "glNormal3s",
    "glNormal3sv",
    "glNormalPointer",
    "glOrtho",
    "glPassThrough",
    "glPixelMapfv",
    "glPixelMapuiv",
    "glPixelMapusv",
    "glPixelStoref",
    "glPixelStorei",
    "glPixelTransferf",
    "glPixelTransferi",
    "glPixelZoom",
    "glPointSize",
    "glPolygonMode",
    "glPolygonOffset",
    "glPolygonStipple",
    "glPopAttrib",
    "glPopClientAttrib",
    "glPopMatrix",
    "glPopName",
    "glPrioritizeTextures",
    "glPushAttrib",
    "glPushClientAttrib",
    "glPushMatrix",
    "glPushName",
    "glRasterPos2d",
    "glRasterPos2dv",
    "glRasterPos2f",
    "glRasterPos2fv",
    "glRasterPos2i",
    "glRasterPos2iv",
    "glRasterPos2s",
    "glRasterPos2sv",
    "glRasterPos3d",
    "glRasterPos3dv",
    "glRasterPos3f",
    "glRasterPos3fv",
    "glRasterPos3i",
    "glRasterPos3iv",
    "glRasterPos3s",
    "glRasterPos3sv",
    "glRasterPos4d",
    "glRasterPos4dv",
    "glRasterPos4f",
    "glRasterPos4fv",
    "glRasterPos4i",
    "glRasterPos4iv",
    "glRasterPos4s",
    "glRasterPos4sv",
    "glReadBuffer",
    "glReadPixels",
    "glRectd",
    "glRectdv",
    "glRectf",
    "glRectfv",
    "glRecti",
    "glRectiv",
    "glRects",
    "glRectsv",
    "glRenderMode",
    "glRotated",
    "glRotatef",
    "glScaled",
    "glScalef",
    "glScissor",
    "glSelectBuffer",
    "glShadeModel",
    "glStencilFunc",
    "glStencilMask",
    "glStencilOp",
    "glTexCoord1d",
    "glTexCoord1dv",
    "glTexCoord1f",
    "glTexCoord1fv",
    "glTexCoord1i",
    "glTexCoord1iv",
    "glTexCoord1s",
    "glTexCoord1sv",
    "glTexCoord2d",
    "glTexCoord2dv",
    "glTexCoord2f",
    "glTexCoord2fv",
    "glTexCoord2i",
    "glTexCoord2iv",
    "glTexCoord2s",
    "glTexCoord2sv",
    "glTexCoord3d",
    "glTexCoord3dv",
    "glTexCoord3f",
    "glTexCoord3fv",
    "glTexCoord3i",
    "glTexCoord3iv",
    "glTexCoord3s",
    "glTexCoord3sv",
    "glTexCoord4d",
    "glTexCoord4dv",
    "glTexCoord4f",
    "glTexCoord4fv",
    "glTexCoord4i",
    "glTexCoord4iv",
    "glTexCoord4s",
    "glTexCoord4sv",
    "glTexCoordPointer",
    "glTexEnvf",
    "glTexEnvfv",
    "glTexEnvi",
    "glTexEnviv",
    "glTexGend",
    "glTexGendv",
    "glTexGenf",
    "glTexGenfv",
    "glTexGeni",
    "glTexGeniv",
    "glTexImage1D",
    "glTexImage2D",
    "glTexParameterf",
    "glTexParameterfv",
    "glTexParameteri",
    "glTexParameteriv",
    "glTexSubImage1D",
    "glTexSubImage2D",
    "glTranslated",
    "glTranslatef",
    "glVertex2d",
    "glVertex2dv",
    "glVertex2f",
    "glVertex2fv",
    "glVertex2i",
    "glVertex2iv",
    "glVertex2s",
    "glVertex2sv",
    "glVertex3d",
    "glVertex3dv",
    "glVertex3f",
    "glVertex3fv",
    "glVertex3i",
    "glVertex3iv",
    "glVertex3s",
    "glVertex3sv",
    "glVertex4d",
    "glVertex4dv",
    "glVertex4f",
    "glVertex4fv",
    "glVertex4i",
    "glVertex4iv",
    "glVertex4s",
    "glVertex4sv",
    "glVertexPointer",
    "glViewport",
    "wglChoosePixelFormat",
    "wglCopyContext",
    "wglCreateContext",
    "wglCreateLayerContext",
    "wglDeleteContext",
    "wglDescribeLayerPlane",
    "wglDescribePixelFormat",
    "wglGetCurrentContext",
    "wglGetCurrentDC",
    "wglGetDefaultProcAddress",
    "wglGetLayerPaletteEntries",
    "wglGetPixelFormat",
    "wglGetProcAddress",
    "wglMakeCurrent",
    "wglRealizeLayerPalette",
    "wglSetLayerPaletteEntries",
    "wglSetPixelFormat",
    "wglShareLists",
    "wglSwapBuffers",
    "wglSwapLayerBuffers",
    "wglSwapMultipleBuffers",
    "wglUseFontBitmapsA",
    "wglUseFontBitmapsW",
    "wglUseFontOutlinesA",
    "wglUseFontOutlinesW",
};
const unsigned exportCount=368;

extern "C" __declspec(naked) void Thunk_GlmfBeginGlsBlock() {
    __asm {
        cmp dword ptr [dispatch+0], 0
        jne ready
        pushad
        push 0
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+0]
    }
}
extern "C" __declspec(naked) void Thunk_GlmfCloseMetaFile() {
    __asm {
        cmp dword ptr [dispatch+4], 0
        jne ready
        pushad
        push 1
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+4]
    }
}
extern "C" __declspec(naked) void Thunk_GlmfEndGlsBlock() {
    __asm {
        cmp dword ptr [dispatch+8], 0
        jne ready
        pushad
        push 2
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+8]
    }
}
extern "C" __declspec(naked) void Thunk_GlmfEndPlayback() {
    __asm {
        cmp dword ptr [dispatch+12], 0
        jne ready
        pushad
        push 3
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+12]
    }
}
extern "C" __declspec(naked) void Thunk_GlmfInitPlayback() {
    __asm {
        cmp dword ptr [dispatch+16], 0
        jne ready
        pushad
        push 4
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+16]
    }
}
extern "C" __declspec(naked) void Thunk_GlmfPlayGlsRecord() {
    __asm {
        cmp dword ptr [dispatch+20], 0
        jne ready
        pushad
        push 5
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+20]
    }
}
extern "C" __declspec(naked) void Thunk_glAccum() {
    __asm {
        cmp dword ptr [dispatch+24], 0
        jne ready
        pushad
        push 6
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+24]
    }
}
extern "C" __declspec(naked) void Thunk_glAlphaFunc() {
    __asm {
        cmp dword ptr [dispatch+28], 0
        jne ready
        pushad
        push 7
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+28]
    }
}
extern "C" __declspec(naked) void Thunk_glAreTexturesResident() {
    __asm {
        cmp dword ptr [dispatch+32], 0
        jne ready
        pushad
        push 8
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+32]
    }
}
extern "C" __declspec(naked) void Thunk_glArrayElement() {
    __asm {
        cmp dword ptr [dispatch+36], 0
        jne ready
        pushad
        push 9
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+36]
    }
}
extern "C" __declspec(naked) void Thunk_glBegin() {
    __asm {
        cmp dword ptr [dispatch+40], 0
        jne ready
        pushad
        push 10
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+40]
    }
}
extern "C" __declspec(naked) void Thunk_glBitmap() {
    __asm {
        cmp dword ptr [dispatch+48], 0
        jne ready
        pushad
        push 12
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+48]
    }
}
extern "C" __declspec(naked) void Thunk_glBlendFunc() {
    __asm {
        cmp dword ptr [dispatch+52], 0
        jne ready
        pushad
        push 13
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+52]
    }
}
extern "C" __declspec(naked) void Thunk_glCallList() {
    __asm {
        cmp dword ptr [dispatch+56], 0
        jne ready
        pushad
        push 14
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+56]
    }
}
extern "C" __declspec(naked) void Thunk_glCallLists() {
    __asm {
        cmp dword ptr [dispatch+60], 0
        jne ready
        pushad
        push 15
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+60]
    }
}
extern "C" __declspec(naked) void Thunk_glClearAccum() {
    __asm {
        cmp dword ptr [dispatch+68], 0
        jne ready
        pushad
        push 17
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+68]
    }
}
extern "C" __declspec(naked) void Thunk_glClearColor() {
    __asm {
        cmp dword ptr [dispatch+72], 0
        jne ready
        pushad
        push 18
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+72]
    }
}
extern "C" __declspec(naked) void Thunk_glClearDepth() {
    __asm {
        cmp dword ptr [dispatch+76], 0
        jne ready
        pushad
        push 19
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+76]
    }
}
extern "C" __declspec(naked) void Thunk_glClearIndex() {
    __asm {
        cmp dword ptr [dispatch+80], 0
        jne ready
        pushad
        push 20
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+80]
    }
}
extern "C" __declspec(naked) void Thunk_glClearStencil() {
    __asm {
        cmp dword ptr [dispatch+84], 0
        jne ready
        pushad
        push 21
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+84]
    }
}
extern "C" __declspec(naked) void Thunk_glClipPlane() {
    __asm {
        cmp dword ptr [dispatch+88], 0
        jne ready
        pushad
        push 22
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+88]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3b() {
    __asm {
        cmp dword ptr [dispatch+92], 0
        jne ready
        pushad
        push 23
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+92]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3bv() {
    __asm {
        cmp dword ptr [dispatch+96], 0
        jne ready
        pushad
        push 24
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+96]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3d() {
    __asm {
        cmp dword ptr [dispatch+100], 0
        jne ready
        pushad
        push 25
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+100]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3dv() {
    __asm {
        cmp dword ptr [dispatch+104], 0
        jne ready
        pushad
        push 26
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+104]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3f() {
    __asm {
        cmp dword ptr [dispatch+108], 0
        jne ready
        pushad
        push 27
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+108]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3fv() {
    __asm {
        cmp dword ptr [dispatch+112], 0
        jne ready
        pushad
        push 28
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+112]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3i() {
    __asm {
        cmp dword ptr [dispatch+116], 0
        jne ready
        pushad
        push 29
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+116]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3iv() {
    __asm {
        cmp dword ptr [dispatch+120], 0
        jne ready
        pushad
        push 30
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+120]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3s() {
    __asm {
        cmp dword ptr [dispatch+124], 0
        jne ready
        pushad
        push 31
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+124]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3sv() {
    __asm {
        cmp dword ptr [dispatch+128], 0
        jne ready
        pushad
        push 32
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+128]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3ub() {
    __asm {
        cmp dword ptr [dispatch+132], 0
        jne ready
        pushad
        push 33
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+132]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3ubv() {
    __asm {
        cmp dword ptr [dispatch+136], 0
        jne ready
        pushad
        push 34
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+136]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3ui() {
    __asm {
        cmp dword ptr [dispatch+140], 0
        jne ready
        pushad
        push 35
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+140]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3uiv() {
    __asm {
        cmp dword ptr [dispatch+144], 0
        jne ready
        pushad
        push 36
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+144]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3us() {
    __asm {
        cmp dword ptr [dispatch+148], 0
        jne ready
        pushad
        push 37
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+148]
    }
}
extern "C" __declspec(naked) void Thunk_glColor3usv() {
    __asm {
        cmp dword ptr [dispatch+152], 0
        jne ready
        pushad
        push 38
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+152]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4b() {
    __asm {
        cmp dword ptr [dispatch+156], 0
        jne ready
        pushad
        push 39
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+156]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4bv() {
    __asm {
        cmp dword ptr [dispatch+160], 0
        jne ready
        pushad
        push 40
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+160]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4d() {
    __asm {
        cmp dword ptr [dispatch+164], 0
        jne ready
        pushad
        push 41
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+164]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4dv() {
    __asm {
        cmp dword ptr [dispatch+168], 0
        jne ready
        pushad
        push 42
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+168]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4f() {
    __asm {
        cmp dword ptr [dispatch+172], 0
        jne ready
        pushad
        push 43
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+172]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4fv() {
    __asm {
        cmp dword ptr [dispatch+176], 0
        jne ready
        pushad
        push 44
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+176]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4i() {
    __asm {
        cmp dword ptr [dispatch+180], 0
        jne ready
        pushad
        push 45
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+180]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4iv() {
    __asm {
        cmp dword ptr [dispatch+184], 0
        jne ready
        pushad
        push 46
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+184]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4s() {
    __asm {
        cmp dword ptr [dispatch+188], 0
        jne ready
        pushad
        push 47
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+188]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4sv() {
    __asm {
        cmp dword ptr [dispatch+192], 0
        jne ready
        pushad
        push 48
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+192]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4ub() {
    __asm {
        cmp dword ptr [dispatch+196], 0
        jne ready
        pushad
        push 49
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+196]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4ubv() {
    __asm {
        cmp dword ptr [dispatch+200], 0
        jne ready
        pushad
        push 50
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+200]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4ui() {
    __asm {
        cmp dword ptr [dispatch+204], 0
        jne ready
        pushad
        push 51
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+204]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4uiv() {
    __asm {
        cmp dword ptr [dispatch+208], 0
        jne ready
        pushad
        push 52
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+208]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4us() {
    __asm {
        cmp dword ptr [dispatch+212], 0
        jne ready
        pushad
        push 53
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+212]
    }
}
extern "C" __declspec(naked) void Thunk_glColor4usv() {
    __asm {
        cmp dword ptr [dispatch+216], 0
        jne ready
        pushad
        push 54
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+216]
    }
}
extern "C" __declspec(naked) void Thunk_glColorMask() {
    __asm {
        cmp dword ptr [dispatch+220], 0
        jne ready
        pushad
        push 55
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+220]
    }
}
extern "C" __declspec(naked) void Thunk_glColorMaterial() {
    __asm {
        cmp dword ptr [dispatch+224], 0
        jne ready
        pushad
        push 56
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+224]
    }
}
extern "C" __declspec(naked) void Thunk_glColorPointer() {
    __asm {
        cmp dword ptr [dispatch+228], 0
        jne ready
        pushad
        push 57
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+228]
    }
}
extern "C" __declspec(naked) void Thunk_glCopyPixels() {
    __asm {
        cmp dword ptr [dispatch+232], 0
        jne ready
        pushad
        push 58
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+232]
    }
}
extern "C" __declspec(naked) void Thunk_glCopyTexImage1D() {
    __asm {
        cmp dword ptr [dispatch+236], 0
        jne ready
        pushad
        push 59
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+236]
    }
}
extern "C" __declspec(naked) void Thunk_glCopyTexSubImage1D() {
    __asm {
        cmp dword ptr [dispatch+244], 0
        jne ready
        pushad
        push 61
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+244]
    }
}
extern "C" __declspec(naked) void Thunk_glCullFace() {
    __asm {
        cmp dword ptr [dispatch+252], 0
        jne ready
        pushad
        push 63
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+252]
    }
}
extern "C" __declspec(naked) void Thunk_glDebugEntry() {
    __asm {
        cmp dword ptr [dispatch+256], 0
        jne ready
        pushad
        push 64
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+256]
    }
}
extern "C" __declspec(naked) void Thunk_glDeleteLists() {
    __asm {
        cmp dword ptr [dispatch+260], 0
        jne ready
        pushad
        push 65
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+260]
    }
}
extern "C" __declspec(naked) void Thunk_glDeleteTextures() {
    __asm {
        cmp dword ptr [dispatch+264], 0
        jne ready
        pushad
        push 66
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+264]
    }
}
extern "C" __declspec(naked) void Thunk_glDepthFunc() {
    __asm {
        cmp dword ptr [dispatch+268], 0
        jne ready
        pushad
        push 67
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+268]
    }
}
extern "C" __declspec(naked) void Thunk_glDepthMask() {
    __asm {
        cmp dword ptr [dispatch+272], 0
        jne ready
        pushad
        push 68
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+272]
    }
}
extern "C" __declspec(naked) void Thunk_glDepthRange() {
    __asm {
        cmp dword ptr [dispatch+276], 0
        jne ready
        pushad
        push 69
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+276]
    }
}
extern "C" __declspec(naked) void Thunk_glDisable() {
    __asm {
        cmp dword ptr [dispatch+280], 0
        jne ready
        pushad
        push 70
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+280]
    }
}
extern "C" __declspec(naked) void Thunk_glDisableClientState() {
    __asm {
        cmp dword ptr [dispatch+284], 0
        jne ready
        pushad
        push 71
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+284]
    }
}
extern "C" __declspec(naked) void Thunk_glDrawBuffer() {
    __asm {
        cmp dword ptr [dispatch+292], 0
        jne ready
        pushad
        push 73
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+292]
    }
}
extern "C" __declspec(naked) void Thunk_glDrawPixels() {
    __asm {
        cmp dword ptr [dispatch+300], 0
        jne ready
        pushad
        push 75
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+300]
    }
}
extern "C" __declspec(naked) void Thunk_glEdgeFlag() {
    __asm {
        cmp dword ptr [dispatch+304], 0
        jne ready
        pushad
        push 76
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+304]
    }
}
extern "C" __declspec(naked) void Thunk_glEdgeFlagPointer() {
    __asm {
        cmp dword ptr [dispatch+308], 0
        jne ready
        pushad
        push 77
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+308]
    }
}
extern "C" __declspec(naked) void Thunk_glEdgeFlagv() {
    __asm {
        cmp dword ptr [dispatch+312], 0
        jne ready
        pushad
        push 78
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+312]
    }
}
extern "C" __declspec(naked) void Thunk_glEnable() {
    __asm {
        cmp dword ptr [dispatch+316], 0
        jne ready
        pushad
        push 79
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+316]
    }
}
extern "C" __declspec(naked) void Thunk_glEnableClientState() {
    __asm {
        cmp dword ptr [dispatch+320], 0
        jne ready
        pushad
        push 80
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+320]
    }
}
extern "C" __declspec(naked) void Thunk_glEnd() {
    __asm {
        cmp dword ptr [dispatch+324], 0
        jne ready
        pushad
        push 81
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+324]
    }
}
extern "C" __declspec(naked) void Thunk_glEndList() {
    __asm {
        cmp dword ptr [dispatch+328], 0
        jne ready
        pushad
        push 82
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+328]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord1d() {
    __asm {
        cmp dword ptr [dispatch+332], 0
        jne ready
        pushad
        push 83
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+332]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord1dv() {
    __asm {
        cmp dword ptr [dispatch+336], 0
        jne ready
        pushad
        push 84
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+336]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord1f() {
    __asm {
        cmp dword ptr [dispatch+340], 0
        jne ready
        pushad
        push 85
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+340]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord1fv() {
    __asm {
        cmp dword ptr [dispatch+344], 0
        jne ready
        pushad
        push 86
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+344]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord2d() {
    __asm {
        cmp dword ptr [dispatch+348], 0
        jne ready
        pushad
        push 87
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+348]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord2dv() {
    __asm {
        cmp dword ptr [dispatch+352], 0
        jne ready
        pushad
        push 88
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+352]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord2f() {
    __asm {
        cmp dword ptr [dispatch+356], 0
        jne ready
        pushad
        push 89
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+356]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalCoord2fv() {
    __asm {
        cmp dword ptr [dispatch+360], 0
        jne ready
        pushad
        push 90
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+360]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalMesh1() {
    __asm {
        cmp dword ptr [dispatch+364], 0
        jne ready
        pushad
        push 91
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+364]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalMesh2() {
    __asm {
        cmp dword ptr [dispatch+368], 0
        jne ready
        pushad
        push 92
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+368]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalPoint1() {
    __asm {
        cmp dword ptr [dispatch+372], 0
        jne ready
        pushad
        push 93
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+372]
    }
}
extern "C" __declspec(naked) void Thunk_glEvalPoint2() {
    __asm {
        cmp dword ptr [dispatch+376], 0
        jne ready
        pushad
        push 94
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+376]
    }
}
extern "C" __declspec(naked) void Thunk_glFeedbackBuffer() {
    __asm {
        cmp dword ptr [dispatch+380], 0
        jne ready
        pushad
        push 95
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+380]
    }
}
extern "C" __declspec(naked) void Thunk_glFinish() {
    __asm {
        cmp dword ptr [dispatch+384], 0
        jne ready
        pushad
        push 96
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+384]
    }
}
extern "C" __declspec(naked) void Thunk_glFlush() {
    __asm {
        cmp dword ptr [dispatch+388], 0
        jne ready
        pushad
        push 97
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+388]
    }
}
extern "C" __declspec(naked) void Thunk_glFogf() {
    __asm {
        cmp dword ptr [dispatch+392], 0
        jne ready
        pushad
        push 98
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+392]
    }
}
extern "C" __declspec(naked) void Thunk_glFogfv() {
    __asm {
        cmp dword ptr [dispatch+396], 0
        jne ready
        pushad
        push 99
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+396]
    }
}
extern "C" __declspec(naked) void Thunk_glFogi() {
    __asm {
        cmp dword ptr [dispatch+400], 0
        jne ready
        pushad
        push 100
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+400]
    }
}
extern "C" __declspec(naked) void Thunk_glFogiv() {
    __asm {
        cmp dword ptr [dispatch+404], 0
        jne ready
        pushad
        push 101
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+404]
    }
}
extern "C" __declspec(naked) void Thunk_glFrontFace() {
    __asm {
        cmp dword ptr [dispatch+408], 0
        jne ready
        pushad
        push 102
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+408]
    }
}
extern "C" __declspec(naked) void Thunk_glFrustum() {
    __asm {
        cmp dword ptr [dispatch+412], 0
        jne ready
        pushad
        push 103
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+412]
    }
}
extern "C" __declspec(naked) void Thunk_glGenLists() {
    __asm {
        cmp dword ptr [dispatch+416], 0
        jne ready
        pushad
        push 104
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+416]
    }
}
extern "C" __declspec(naked) void Thunk_glGenTextures() {
    __asm {
        cmp dword ptr [dispatch+420], 0
        jne ready
        pushad
        push 105
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+420]
    }
}
extern "C" __declspec(naked) void Thunk_glGetBooleanv() {
    __asm {
        cmp dword ptr [dispatch+424], 0
        jne ready
        pushad
        push 106
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+424]
    }
}
extern "C" __declspec(naked) void Thunk_glGetClipPlane() {
    __asm {
        cmp dword ptr [dispatch+428], 0
        jne ready
        pushad
        push 107
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+428]
    }
}
extern "C" __declspec(naked) void Thunk_glGetDoublev() {
    __asm {
        cmp dword ptr [dispatch+432], 0
        jne ready
        pushad
        push 108
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+432]
    }
}
extern "C" __declspec(naked) void Thunk_glGetError() {
    __asm {
        cmp dword ptr [dispatch+436], 0
        jne ready
        pushad
        push 109
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+436]
    }
}
extern "C" __declspec(naked) void Thunk_glGetFloatv() {
    __asm {
        cmp dword ptr [dispatch+440], 0
        jne ready
        pushad
        push 110
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+440]
    }
}
extern "C" __declspec(naked) void Thunk_glGetIntegerv() {
    __asm {
        cmp dword ptr [dispatch+444], 0
        jne ready
        pushad
        push 111
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+444]
    }
}
extern "C" __declspec(naked) void Thunk_glGetLightfv() {
    __asm {
        cmp dword ptr [dispatch+448], 0
        jne ready
        pushad
        push 112
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+448]
    }
}
extern "C" __declspec(naked) void Thunk_glGetLightiv() {
    __asm {
        cmp dword ptr [dispatch+452], 0
        jne ready
        pushad
        push 113
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+452]
    }
}
extern "C" __declspec(naked) void Thunk_glGetMapdv() {
    __asm {
        cmp dword ptr [dispatch+456], 0
        jne ready
        pushad
        push 114
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+456]
    }
}
extern "C" __declspec(naked) void Thunk_glGetMapfv() {
    __asm {
        cmp dword ptr [dispatch+460], 0
        jne ready
        pushad
        push 115
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+460]
    }
}
extern "C" __declspec(naked) void Thunk_glGetMapiv() {
    __asm {
        cmp dword ptr [dispatch+464], 0
        jne ready
        pushad
        push 116
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+464]
    }
}
extern "C" __declspec(naked) void Thunk_glGetMaterialfv() {
    __asm {
        cmp dword ptr [dispatch+468], 0
        jne ready
        pushad
        push 117
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+468]
    }
}
extern "C" __declspec(naked) void Thunk_glGetMaterialiv() {
    __asm {
        cmp dword ptr [dispatch+472], 0
        jne ready
        pushad
        push 118
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+472]
    }
}
extern "C" __declspec(naked) void Thunk_glGetPixelMapfv() {
    __asm {
        cmp dword ptr [dispatch+476], 0
        jne ready
        pushad
        push 119
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+476]
    }
}
extern "C" __declspec(naked) void Thunk_glGetPixelMapuiv() {
    __asm {
        cmp dword ptr [dispatch+480], 0
        jne ready
        pushad
        push 120
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+480]
    }
}
extern "C" __declspec(naked) void Thunk_glGetPixelMapusv() {
    __asm {
        cmp dword ptr [dispatch+484], 0
        jne ready
        pushad
        push 121
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+484]
    }
}
extern "C" __declspec(naked) void Thunk_glGetPointerv() {
    __asm {
        cmp dword ptr [dispatch+488], 0
        jne ready
        pushad
        push 122
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+488]
    }
}
extern "C" __declspec(naked) void Thunk_glGetPolygonStipple() {
    __asm {
        cmp dword ptr [dispatch+492], 0
        jne ready
        pushad
        push 123
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+492]
    }
}
extern "C" __declspec(naked) void Thunk_glGetString() {
    __asm {
        cmp dword ptr [dispatch+496], 0
        jne ready
        pushad
        push 124
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+496]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexEnvfv() {
    __asm {
        cmp dword ptr [dispatch+500], 0
        jne ready
        pushad
        push 125
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+500]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexEnviv() {
    __asm {
        cmp dword ptr [dispatch+504], 0
        jne ready
        pushad
        push 126
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+504]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexGendv() {
    __asm {
        cmp dword ptr [dispatch+508], 0
        jne ready
        pushad
        push 127
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+508]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexGenfv() {
    __asm {
        cmp dword ptr [dispatch+512], 0
        jne ready
        pushad
        push 128
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+512]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexGeniv() {
    __asm {
        cmp dword ptr [dispatch+516], 0
        jne ready
        pushad
        push 129
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+516]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexImage() {
    __asm {
        cmp dword ptr [dispatch+520], 0
        jne ready
        pushad
        push 130
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+520]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexLevelParameterfv() {
    __asm {
        cmp dword ptr [dispatch+524], 0
        jne ready
        pushad
        push 131
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+524]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexLevelParameteriv() {
    __asm {
        cmp dword ptr [dispatch+528], 0
        jne ready
        pushad
        push 132
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+528]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexParameterfv() {
    __asm {
        cmp dword ptr [dispatch+532], 0
        jne ready
        pushad
        push 133
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+532]
    }
}
extern "C" __declspec(naked) void Thunk_glGetTexParameteriv() {
    __asm {
        cmp dword ptr [dispatch+536], 0
        jne ready
        pushad
        push 134
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+536]
    }
}
extern "C" __declspec(naked) void Thunk_glHint() {
    __asm {
        cmp dword ptr [dispatch+540], 0
        jne ready
        pushad
        push 135
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+540]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexMask() {
    __asm {
        cmp dword ptr [dispatch+544], 0
        jne ready
        pushad
        push 136
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+544]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexPointer() {
    __asm {
        cmp dword ptr [dispatch+548], 0
        jne ready
        pushad
        push 137
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+548]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexd() {
    __asm {
        cmp dword ptr [dispatch+552], 0
        jne ready
        pushad
        push 138
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+552]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexdv() {
    __asm {
        cmp dword ptr [dispatch+556], 0
        jne ready
        pushad
        push 139
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+556]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexf() {
    __asm {
        cmp dword ptr [dispatch+560], 0
        jne ready
        pushad
        push 140
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+560]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexfv() {
    __asm {
        cmp dword ptr [dispatch+564], 0
        jne ready
        pushad
        push 141
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+564]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexi() {
    __asm {
        cmp dword ptr [dispatch+568], 0
        jne ready
        pushad
        push 142
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+568]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexiv() {
    __asm {
        cmp dword ptr [dispatch+572], 0
        jne ready
        pushad
        push 143
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+572]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexs() {
    __asm {
        cmp dword ptr [dispatch+576], 0
        jne ready
        pushad
        push 144
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+576]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexsv() {
    __asm {
        cmp dword ptr [dispatch+580], 0
        jne ready
        pushad
        push 145
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+580]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexub() {
    __asm {
        cmp dword ptr [dispatch+584], 0
        jne ready
        pushad
        push 146
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+584]
    }
}
extern "C" __declspec(naked) void Thunk_glIndexubv() {
    __asm {
        cmp dword ptr [dispatch+588], 0
        jne ready
        pushad
        push 147
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+588]
    }
}
extern "C" __declspec(naked) void Thunk_glInitNames() {
    __asm {
        cmp dword ptr [dispatch+592], 0
        jne ready
        pushad
        push 148
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+592]
    }
}
extern "C" __declspec(naked) void Thunk_glInterleavedArrays() {
    __asm {
        cmp dword ptr [dispatch+596], 0
        jne ready
        pushad
        push 149
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+596]
    }
}
extern "C" __declspec(naked) void Thunk_glIsEnabled() {
    __asm {
        cmp dword ptr [dispatch+600], 0
        jne ready
        pushad
        push 150
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+600]
    }
}
extern "C" __declspec(naked) void Thunk_glIsList() {
    __asm {
        cmp dword ptr [dispatch+604], 0
        jne ready
        pushad
        push 151
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+604]
    }
}
extern "C" __declspec(naked) void Thunk_glIsTexture() {
    __asm {
        cmp dword ptr [dispatch+608], 0
        jne ready
        pushad
        push 152
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+608]
    }
}
extern "C" __declspec(naked) void Thunk_glLightModelf() {
    __asm {
        cmp dword ptr [dispatch+612], 0
        jne ready
        pushad
        push 153
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+612]
    }
}
extern "C" __declspec(naked) void Thunk_glLightModelfv() {
    __asm {
        cmp dword ptr [dispatch+616], 0
        jne ready
        pushad
        push 154
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+616]
    }
}
extern "C" __declspec(naked) void Thunk_glLightModeli() {
    __asm {
        cmp dword ptr [dispatch+620], 0
        jne ready
        pushad
        push 155
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+620]
    }
}
extern "C" __declspec(naked) void Thunk_glLightModeliv() {
    __asm {
        cmp dword ptr [dispatch+624], 0
        jne ready
        pushad
        push 156
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+624]
    }
}
extern "C" __declspec(naked) void Thunk_glLightf() {
    __asm {
        cmp dword ptr [dispatch+628], 0
        jne ready
        pushad
        push 157
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+628]
    }
}
extern "C" __declspec(naked) void Thunk_glLightfv() {
    __asm {
        cmp dword ptr [dispatch+632], 0
        jne ready
        pushad
        push 158
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+632]
    }
}
extern "C" __declspec(naked) void Thunk_glLighti() {
    __asm {
        cmp dword ptr [dispatch+636], 0
        jne ready
        pushad
        push 159
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+636]
    }
}
extern "C" __declspec(naked) void Thunk_glLightiv() {
    __asm {
        cmp dword ptr [dispatch+640], 0
        jne ready
        pushad
        push 160
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+640]
    }
}
extern "C" __declspec(naked) void Thunk_glLineStipple() {
    __asm {
        cmp dword ptr [dispatch+644], 0
        jne ready
        pushad
        push 161
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+644]
    }
}
extern "C" __declspec(naked) void Thunk_glLineWidth() {
    __asm {
        cmp dword ptr [dispatch+648], 0
        jne ready
        pushad
        push 162
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+648]
    }
}
extern "C" __declspec(naked) void Thunk_glListBase() {
    __asm {
        cmp dword ptr [dispatch+652], 0
        jne ready
        pushad
        push 163
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+652]
    }
}
extern "C" __declspec(naked) void Thunk_glLoadIdentity() {
    __asm {
        cmp dword ptr [dispatch+656], 0
        jne ready
        pushad
        push 164
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+656]
    }
}
extern "C" __declspec(naked) void Thunk_glLoadMatrixd() {
    __asm {
        cmp dword ptr [dispatch+660], 0
        jne ready
        pushad
        push 165
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+660]
    }
}
extern "C" __declspec(naked) void Thunk_glLoadMatrixf() {
    __asm {
        cmp dword ptr [dispatch+664], 0
        jne ready
        pushad
        push 166
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+664]
    }
}
extern "C" __declspec(naked) void Thunk_glLoadName() {
    __asm {
        cmp dword ptr [dispatch+668], 0
        jne ready
        pushad
        push 167
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+668]
    }
}
extern "C" __declspec(naked) void Thunk_glLogicOp() {
    __asm {
        cmp dword ptr [dispatch+672], 0
        jne ready
        pushad
        push 168
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+672]
    }
}
extern "C" __declspec(naked) void Thunk_glMap1d() {
    __asm {
        cmp dword ptr [dispatch+676], 0
        jne ready
        pushad
        push 169
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+676]
    }
}
extern "C" __declspec(naked) void Thunk_glMap1f() {
    __asm {
        cmp dword ptr [dispatch+680], 0
        jne ready
        pushad
        push 170
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+680]
    }
}
extern "C" __declspec(naked) void Thunk_glMap2d() {
    __asm {
        cmp dword ptr [dispatch+684], 0
        jne ready
        pushad
        push 171
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+684]
    }
}
extern "C" __declspec(naked) void Thunk_glMap2f() {
    __asm {
        cmp dword ptr [dispatch+688], 0
        jne ready
        pushad
        push 172
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+688]
    }
}
extern "C" __declspec(naked) void Thunk_glMapGrid1d() {
    __asm {
        cmp dword ptr [dispatch+692], 0
        jne ready
        pushad
        push 173
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+692]
    }
}
extern "C" __declspec(naked) void Thunk_glMapGrid1f() {
    __asm {
        cmp dword ptr [dispatch+696], 0
        jne ready
        pushad
        push 174
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+696]
    }
}
extern "C" __declspec(naked) void Thunk_glMapGrid2d() {
    __asm {
        cmp dword ptr [dispatch+700], 0
        jne ready
        pushad
        push 175
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+700]
    }
}
extern "C" __declspec(naked) void Thunk_glMapGrid2f() {
    __asm {
        cmp dword ptr [dispatch+704], 0
        jne ready
        pushad
        push 176
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+704]
    }
}
extern "C" __declspec(naked) void Thunk_glMaterialf() {
    __asm {
        cmp dword ptr [dispatch+708], 0
        jne ready
        pushad
        push 177
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+708]
    }
}
extern "C" __declspec(naked) void Thunk_glMaterialfv() {
    __asm {
        cmp dword ptr [dispatch+712], 0
        jne ready
        pushad
        push 178
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+712]
    }
}
extern "C" __declspec(naked) void Thunk_glMateriali() {
    __asm {
        cmp dword ptr [dispatch+716], 0
        jne ready
        pushad
        push 179
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+716]
    }
}
extern "C" __declspec(naked) void Thunk_glMaterialiv() {
    __asm {
        cmp dword ptr [dispatch+720], 0
        jne ready
        pushad
        push 180
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+720]
    }
}
extern "C" __declspec(naked) void Thunk_glMatrixMode() {
    __asm {
        cmp dword ptr [dispatch+724], 0
        jne ready
        pushad
        push 181
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+724]
    }
}
extern "C" __declspec(naked) void Thunk_glMultMatrixd() {
    __asm {
        cmp dword ptr [dispatch+728], 0
        jne ready
        pushad
        push 182
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+728]
    }
}
extern "C" __declspec(naked) void Thunk_glMultMatrixf() {
    __asm {
        cmp dword ptr [dispatch+732], 0
        jne ready
        pushad
        push 183
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+732]
    }
}
extern "C" __declspec(naked) void Thunk_glNewList() {
    __asm {
        cmp dword ptr [dispatch+736], 0
        jne ready
        pushad
        push 184
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+736]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3b() {
    __asm {
        cmp dword ptr [dispatch+740], 0
        jne ready
        pushad
        push 185
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+740]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3bv() {
    __asm {
        cmp dword ptr [dispatch+744], 0
        jne ready
        pushad
        push 186
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+744]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3d() {
    __asm {
        cmp dword ptr [dispatch+748], 0
        jne ready
        pushad
        push 187
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+748]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3dv() {
    __asm {
        cmp dword ptr [dispatch+752], 0
        jne ready
        pushad
        push 188
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+752]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3f() {
    __asm {
        cmp dword ptr [dispatch+756], 0
        jne ready
        pushad
        push 189
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+756]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3fv() {
    __asm {
        cmp dword ptr [dispatch+760], 0
        jne ready
        pushad
        push 190
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+760]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3i() {
    __asm {
        cmp dword ptr [dispatch+764], 0
        jne ready
        pushad
        push 191
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+764]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3iv() {
    __asm {
        cmp dword ptr [dispatch+768], 0
        jne ready
        pushad
        push 192
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+768]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3s() {
    __asm {
        cmp dword ptr [dispatch+772], 0
        jne ready
        pushad
        push 193
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+772]
    }
}
extern "C" __declspec(naked) void Thunk_glNormal3sv() {
    __asm {
        cmp dword ptr [dispatch+776], 0
        jne ready
        pushad
        push 194
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+776]
    }
}
extern "C" __declspec(naked) void Thunk_glNormalPointer() {
    __asm {
        cmp dword ptr [dispatch+780], 0
        jne ready
        pushad
        push 195
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+780]
    }
}
extern "C" __declspec(naked) void Thunk_glOrtho() {
    __asm {
        cmp dword ptr [dispatch+784], 0
        jne ready
        pushad
        push 196
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+784]
    }
}
extern "C" __declspec(naked) void Thunk_glPassThrough() {
    __asm {
        cmp dword ptr [dispatch+788], 0
        jne ready
        pushad
        push 197
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+788]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelMapfv() {
    __asm {
        cmp dword ptr [dispatch+792], 0
        jne ready
        pushad
        push 198
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+792]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelMapuiv() {
    __asm {
        cmp dword ptr [dispatch+796], 0
        jne ready
        pushad
        push 199
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+796]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelMapusv() {
    __asm {
        cmp dword ptr [dispatch+800], 0
        jne ready
        pushad
        push 200
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+800]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelStoref() {
    __asm {
        cmp dword ptr [dispatch+804], 0
        jne ready
        pushad
        push 201
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+804]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelStorei() {
    __asm {
        cmp dword ptr [dispatch+808], 0
        jne ready
        pushad
        push 202
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+808]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelTransferf() {
    __asm {
        cmp dword ptr [dispatch+812], 0
        jne ready
        pushad
        push 203
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+812]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelTransferi() {
    __asm {
        cmp dword ptr [dispatch+816], 0
        jne ready
        pushad
        push 204
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+816]
    }
}
extern "C" __declspec(naked) void Thunk_glPixelZoom() {
    __asm {
        cmp dword ptr [dispatch+820], 0
        jne ready
        pushad
        push 205
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+820]
    }
}
extern "C" __declspec(naked) void Thunk_glPointSize() {
    __asm {
        cmp dword ptr [dispatch+824], 0
        jne ready
        pushad
        push 206
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+824]
    }
}
extern "C" __declspec(naked) void Thunk_glPolygonMode() {
    __asm {
        cmp dword ptr [dispatch+828], 0
        jne ready
        pushad
        push 207
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+828]
    }
}
extern "C" __declspec(naked) void Thunk_glPolygonOffset() {
    __asm {
        cmp dword ptr [dispatch+832], 0
        jne ready
        pushad
        push 208
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+832]
    }
}
extern "C" __declspec(naked) void Thunk_glPolygonStipple() {
    __asm {
        cmp dword ptr [dispatch+836], 0
        jne ready
        pushad
        push 209
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+836]
    }
}
extern "C" __declspec(naked) void Thunk_glPopAttrib() {
    __asm {
        cmp dword ptr [dispatch+840], 0
        jne ready
        pushad
        push 210
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+840]
    }
}
extern "C" __declspec(naked) void Thunk_glPopClientAttrib() {
    __asm {
        cmp dword ptr [dispatch+844], 0
        jne ready
        pushad
        push 211
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+844]
    }
}
extern "C" __declspec(naked) void Thunk_glPopMatrix() {
    __asm {
        cmp dword ptr [dispatch+848], 0
        jne ready
        pushad
        push 212
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+848]
    }
}
extern "C" __declspec(naked) void Thunk_glPopName() {
    __asm {
        cmp dword ptr [dispatch+852], 0
        jne ready
        pushad
        push 213
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+852]
    }
}
extern "C" __declspec(naked) void Thunk_glPrioritizeTextures() {
    __asm {
        cmp dword ptr [dispatch+856], 0
        jne ready
        pushad
        push 214
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+856]
    }
}
extern "C" __declspec(naked) void Thunk_glPushAttrib() {
    __asm {
        cmp dword ptr [dispatch+860], 0
        jne ready
        pushad
        push 215
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+860]
    }
}
extern "C" __declspec(naked) void Thunk_glPushClientAttrib() {
    __asm {
        cmp dword ptr [dispatch+864], 0
        jne ready
        pushad
        push 216
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+864]
    }
}
extern "C" __declspec(naked) void Thunk_glPushMatrix() {
    __asm {
        cmp dword ptr [dispatch+868], 0
        jne ready
        pushad
        push 217
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+868]
    }
}
extern "C" __declspec(naked) void Thunk_glPushName() {
    __asm {
        cmp dword ptr [dispatch+872], 0
        jne ready
        pushad
        push 218
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+872]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2d() {
    __asm {
        cmp dword ptr [dispatch+876], 0
        jne ready
        pushad
        push 219
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+876]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2dv() {
    __asm {
        cmp dword ptr [dispatch+880], 0
        jne ready
        pushad
        push 220
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+880]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2f() {
    __asm {
        cmp dword ptr [dispatch+884], 0
        jne ready
        pushad
        push 221
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+884]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2fv() {
    __asm {
        cmp dword ptr [dispatch+888], 0
        jne ready
        pushad
        push 222
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+888]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2i() {
    __asm {
        cmp dword ptr [dispatch+892], 0
        jne ready
        pushad
        push 223
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+892]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2iv() {
    __asm {
        cmp dword ptr [dispatch+896], 0
        jne ready
        pushad
        push 224
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+896]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2s() {
    __asm {
        cmp dword ptr [dispatch+900], 0
        jne ready
        pushad
        push 225
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+900]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos2sv() {
    __asm {
        cmp dword ptr [dispatch+904], 0
        jne ready
        pushad
        push 226
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+904]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3d() {
    __asm {
        cmp dword ptr [dispatch+908], 0
        jne ready
        pushad
        push 227
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+908]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3dv() {
    __asm {
        cmp dword ptr [dispatch+912], 0
        jne ready
        pushad
        push 228
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+912]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3f() {
    __asm {
        cmp dword ptr [dispatch+916], 0
        jne ready
        pushad
        push 229
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+916]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3fv() {
    __asm {
        cmp dword ptr [dispatch+920], 0
        jne ready
        pushad
        push 230
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+920]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3i() {
    __asm {
        cmp dword ptr [dispatch+924], 0
        jne ready
        pushad
        push 231
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+924]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3iv() {
    __asm {
        cmp dword ptr [dispatch+928], 0
        jne ready
        pushad
        push 232
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+928]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3s() {
    __asm {
        cmp dword ptr [dispatch+932], 0
        jne ready
        pushad
        push 233
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+932]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos3sv() {
    __asm {
        cmp dword ptr [dispatch+936], 0
        jne ready
        pushad
        push 234
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+936]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4d() {
    __asm {
        cmp dword ptr [dispatch+940], 0
        jne ready
        pushad
        push 235
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+940]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4dv() {
    __asm {
        cmp dword ptr [dispatch+944], 0
        jne ready
        pushad
        push 236
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+944]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4f() {
    __asm {
        cmp dword ptr [dispatch+948], 0
        jne ready
        pushad
        push 237
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+948]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4fv() {
    __asm {
        cmp dword ptr [dispatch+952], 0
        jne ready
        pushad
        push 238
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+952]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4i() {
    __asm {
        cmp dword ptr [dispatch+956], 0
        jne ready
        pushad
        push 239
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+956]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4iv() {
    __asm {
        cmp dword ptr [dispatch+960], 0
        jne ready
        pushad
        push 240
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+960]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4s() {
    __asm {
        cmp dword ptr [dispatch+964], 0
        jne ready
        pushad
        push 241
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+964]
    }
}
extern "C" __declspec(naked) void Thunk_glRasterPos4sv() {
    __asm {
        cmp dword ptr [dispatch+968], 0
        jne ready
        pushad
        push 242
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+968]
    }
}
extern "C" __declspec(naked) void Thunk_glReadBuffer() {
    __asm {
        cmp dword ptr [dispatch+972], 0
        jne ready
        pushad
        push 243
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+972]
    }
}
extern "C" __declspec(naked) void Thunk_glReadPixels() {
    __asm {
        cmp dword ptr [dispatch+976], 0
        jne ready
        pushad
        push 244
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+976]
    }
}
extern "C" __declspec(naked) void Thunk_glRectd() {
    __asm {
        cmp dword ptr [dispatch+980], 0
        jne ready
        pushad
        push 245
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+980]
    }
}
extern "C" __declspec(naked) void Thunk_glRectdv() {
    __asm {
        cmp dword ptr [dispatch+984], 0
        jne ready
        pushad
        push 246
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+984]
    }
}
extern "C" __declspec(naked) void Thunk_glRectf() {
    __asm {
        cmp dword ptr [dispatch+988], 0
        jne ready
        pushad
        push 247
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+988]
    }
}
extern "C" __declspec(naked) void Thunk_glRectfv() {
    __asm {
        cmp dword ptr [dispatch+992], 0
        jne ready
        pushad
        push 248
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+992]
    }
}
extern "C" __declspec(naked) void Thunk_glRecti() {
    __asm {
        cmp dword ptr [dispatch+996], 0
        jne ready
        pushad
        push 249
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+996]
    }
}
extern "C" __declspec(naked) void Thunk_glRectiv() {
    __asm {
        cmp dword ptr [dispatch+1000], 0
        jne ready
        pushad
        push 250
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1000]
    }
}
extern "C" __declspec(naked) void Thunk_glRects() {
    __asm {
        cmp dword ptr [dispatch+1004], 0
        jne ready
        pushad
        push 251
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1004]
    }
}
extern "C" __declspec(naked) void Thunk_glRectsv() {
    __asm {
        cmp dword ptr [dispatch+1008], 0
        jne ready
        pushad
        push 252
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1008]
    }
}
extern "C" __declspec(naked) void Thunk_glRenderMode() {
    __asm {
        cmp dword ptr [dispatch+1012], 0
        jne ready
        pushad
        push 253
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1012]
    }
}
extern "C" __declspec(naked) void Thunk_glRotated() {
    __asm {
        cmp dword ptr [dispatch+1016], 0
        jne ready
        pushad
        push 254
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1016]
    }
}
extern "C" __declspec(naked) void Thunk_glRotatef() {
    __asm {
        cmp dword ptr [dispatch+1020], 0
        jne ready
        pushad
        push 255
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1020]
    }
}
extern "C" __declspec(naked) void Thunk_glScaled() {
    __asm {
        cmp dword ptr [dispatch+1024], 0
        jne ready
        pushad
        push 256
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1024]
    }
}
extern "C" __declspec(naked) void Thunk_glScalef() {
    __asm {
        cmp dword ptr [dispatch+1028], 0
        jne ready
        pushad
        push 257
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1028]
    }
}
extern "C" __declspec(naked) void Thunk_glScissor() {
    __asm {
        cmp dword ptr [dispatch+1032], 0
        jne ready
        pushad
        push 258
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1032]
    }
}
extern "C" __declspec(naked) void Thunk_glSelectBuffer() {
    __asm {
        cmp dword ptr [dispatch+1036], 0
        jne ready
        pushad
        push 259
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1036]
    }
}
extern "C" __declspec(naked) void Thunk_glShadeModel() {
    __asm {
        cmp dword ptr [dispatch+1040], 0
        jne ready
        pushad
        push 260
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1040]
    }
}
extern "C" __declspec(naked) void Thunk_glStencilFunc() {
    __asm {
        cmp dword ptr [dispatch+1044], 0
        jne ready
        pushad
        push 261
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1044]
    }
}
extern "C" __declspec(naked) void Thunk_glStencilMask() {
    __asm {
        cmp dword ptr [dispatch+1048], 0
        jne ready
        pushad
        push 262
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1048]
    }
}
extern "C" __declspec(naked) void Thunk_glStencilOp() {
    __asm {
        cmp dword ptr [dispatch+1052], 0
        jne ready
        pushad
        push 263
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1052]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1d() {
    __asm {
        cmp dword ptr [dispatch+1056], 0
        jne ready
        pushad
        push 264
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1056]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1dv() {
    __asm {
        cmp dword ptr [dispatch+1060], 0
        jne ready
        pushad
        push 265
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1060]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1f() {
    __asm {
        cmp dword ptr [dispatch+1064], 0
        jne ready
        pushad
        push 266
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1064]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1fv() {
    __asm {
        cmp dword ptr [dispatch+1068], 0
        jne ready
        pushad
        push 267
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1068]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1i() {
    __asm {
        cmp dword ptr [dispatch+1072], 0
        jne ready
        pushad
        push 268
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1072]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1iv() {
    __asm {
        cmp dword ptr [dispatch+1076], 0
        jne ready
        pushad
        push 269
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1076]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1s() {
    __asm {
        cmp dword ptr [dispatch+1080], 0
        jne ready
        pushad
        push 270
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1080]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord1sv() {
    __asm {
        cmp dword ptr [dispatch+1084], 0
        jne ready
        pushad
        push 271
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1084]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2d() {
    __asm {
        cmp dword ptr [dispatch+1088], 0
        jne ready
        pushad
        push 272
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1088]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2dv() {
    __asm {
        cmp dword ptr [dispatch+1092], 0
        jne ready
        pushad
        push 273
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1092]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2f() {
    __asm {
        cmp dword ptr [dispatch+1096], 0
        jne ready
        pushad
        push 274
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1096]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2fv() {
    __asm {
        cmp dword ptr [dispatch+1100], 0
        jne ready
        pushad
        push 275
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1100]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2i() {
    __asm {
        cmp dword ptr [dispatch+1104], 0
        jne ready
        pushad
        push 276
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1104]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2iv() {
    __asm {
        cmp dword ptr [dispatch+1108], 0
        jne ready
        pushad
        push 277
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1108]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2s() {
    __asm {
        cmp dword ptr [dispatch+1112], 0
        jne ready
        pushad
        push 278
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1112]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord2sv() {
    __asm {
        cmp dword ptr [dispatch+1116], 0
        jne ready
        pushad
        push 279
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1116]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3d() {
    __asm {
        cmp dword ptr [dispatch+1120], 0
        jne ready
        pushad
        push 280
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1120]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3dv() {
    __asm {
        cmp dword ptr [dispatch+1124], 0
        jne ready
        pushad
        push 281
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1124]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3f() {
    __asm {
        cmp dword ptr [dispatch+1128], 0
        jne ready
        pushad
        push 282
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1128]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3fv() {
    __asm {
        cmp dword ptr [dispatch+1132], 0
        jne ready
        pushad
        push 283
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1132]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3i() {
    __asm {
        cmp dword ptr [dispatch+1136], 0
        jne ready
        pushad
        push 284
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1136]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3iv() {
    __asm {
        cmp dword ptr [dispatch+1140], 0
        jne ready
        pushad
        push 285
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1140]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3s() {
    __asm {
        cmp dword ptr [dispatch+1144], 0
        jne ready
        pushad
        push 286
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1144]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord3sv() {
    __asm {
        cmp dword ptr [dispatch+1148], 0
        jne ready
        pushad
        push 287
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1148]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4d() {
    __asm {
        cmp dword ptr [dispatch+1152], 0
        jne ready
        pushad
        push 288
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1152]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4dv() {
    __asm {
        cmp dword ptr [dispatch+1156], 0
        jne ready
        pushad
        push 289
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1156]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4f() {
    __asm {
        cmp dword ptr [dispatch+1160], 0
        jne ready
        pushad
        push 290
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1160]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4fv() {
    __asm {
        cmp dword ptr [dispatch+1164], 0
        jne ready
        pushad
        push 291
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1164]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4i() {
    __asm {
        cmp dword ptr [dispatch+1168], 0
        jne ready
        pushad
        push 292
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1168]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4iv() {
    __asm {
        cmp dword ptr [dispatch+1172], 0
        jne ready
        pushad
        push 293
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1172]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4s() {
    __asm {
        cmp dword ptr [dispatch+1176], 0
        jne ready
        pushad
        push 294
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1176]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoord4sv() {
    __asm {
        cmp dword ptr [dispatch+1180], 0
        jne ready
        pushad
        push 295
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1180]
    }
}
extern "C" __declspec(naked) void Thunk_glTexCoordPointer() {
    __asm {
        cmp dword ptr [dispatch+1184], 0
        jne ready
        pushad
        push 296
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1184]
    }
}
extern "C" __declspec(naked) void Thunk_glTexEnvf() {
    __asm {
        cmp dword ptr [dispatch+1188], 0
        jne ready
        pushad
        push 297
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1188]
    }
}
extern "C" __declspec(naked) void Thunk_glTexEnvfv() {
    __asm {
        cmp dword ptr [dispatch+1192], 0
        jne ready
        pushad
        push 298
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1192]
    }
}
extern "C" __declspec(naked) void Thunk_glTexEnviv() {
    __asm {
        cmp dword ptr [dispatch+1200], 0
        jne ready
        pushad
        push 300
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1200]
    }
}
extern "C" __declspec(naked) void Thunk_glTexGend() {
    __asm {
        cmp dword ptr [dispatch+1204], 0
        jne ready
        pushad
        push 301
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1204]
    }
}
extern "C" __declspec(naked) void Thunk_glTexGendv() {
    __asm {
        cmp dword ptr [dispatch+1208], 0
        jne ready
        pushad
        push 302
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1208]
    }
}
extern "C" __declspec(naked) void Thunk_glTexGenf() {
    __asm {
        cmp dword ptr [dispatch+1212], 0
        jne ready
        pushad
        push 303
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1212]
    }
}
extern "C" __declspec(naked) void Thunk_glTexGenfv() {
    __asm {
        cmp dword ptr [dispatch+1216], 0
        jne ready
        pushad
        push 304
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1216]
    }
}
extern "C" __declspec(naked) void Thunk_glTexGeni() {
    __asm {
        cmp dword ptr [dispatch+1220], 0
        jne ready
        pushad
        push 305
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1220]
    }
}
extern "C" __declspec(naked) void Thunk_glTexGeniv() {
    __asm {
        cmp dword ptr [dispatch+1224], 0
        jne ready
        pushad
        push 306
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1224]
    }
}
extern "C" __declspec(naked) void Thunk_glTexImage1D() {
    __asm {
        cmp dword ptr [dispatch+1228], 0
        jne ready
        pushad
        push 307
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1228]
    }
}
extern "C" __declspec(naked) void Thunk_glTexParameterf() {
    __asm {
        cmp dword ptr [dispatch+1236], 0
        jne ready
        pushad
        push 309
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1236]
    }
}
extern "C" __declspec(naked) void Thunk_glTexParameterfv() {
    __asm {
        cmp dword ptr [dispatch+1240], 0
        jne ready
        pushad
        push 310
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1240]
    }
}
extern "C" __declspec(naked) void Thunk_glTexParameteri() {
    __asm {
        cmp dword ptr [dispatch+1244], 0
        jne ready
        pushad
        push 311
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1244]
    }
}
extern "C" __declspec(naked) void Thunk_glTexParameteriv() {
    __asm {
        cmp dword ptr [dispatch+1248], 0
        jne ready
        pushad
        push 312
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1248]
    }
}
extern "C" __declspec(naked) void Thunk_glTexSubImage1D() {
    __asm {
        cmp dword ptr [dispatch+1252], 0
        jne ready
        pushad
        push 313
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1252]
    }
}
extern "C" __declspec(naked) void Thunk_glTexSubImage2D() {
    __asm {
        cmp dword ptr [dispatch+1256], 0
        jne ready
        pushad
        push 314
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1256]
    }
}
extern "C" __declspec(naked) void Thunk_glTranslated() {
    __asm {
        cmp dword ptr [dispatch+1260], 0
        jne ready
        pushad
        push 315
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1260]
    }
}
extern "C" __declspec(naked) void Thunk_glTranslatef() {
    __asm {
        cmp dword ptr [dispatch+1264], 0
        jne ready
        pushad
        push 316
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1264]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2d() {
    __asm {
        cmp dword ptr [dispatch+1268], 0
        jne ready
        pushad
        push 317
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1268]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2dv() {
    __asm {
        cmp dword ptr [dispatch+1272], 0
        jne ready
        pushad
        push 318
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1272]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2f() {
    __asm {
        cmp dword ptr [dispatch+1276], 0
        jne ready
        pushad
        push 319
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1276]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2fv() {
    __asm {
        cmp dword ptr [dispatch+1280], 0
        jne ready
        pushad
        push 320
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1280]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2i() {
    __asm {
        cmp dword ptr [dispatch+1284], 0
        jne ready
        pushad
        push 321
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1284]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2iv() {
    __asm {
        cmp dword ptr [dispatch+1288], 0
        jne ready
        pushad
        push 322
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1288]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2s() {
    __asm {
        cmp dword ptr [dispatch+1292], 0
        jne ready
        pushad
        push 323
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1292]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex2sv() {
    __asm {
        cmp dword ptr [dispatch+1296], 0
        jne ready
        pushad
        push 324
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1296]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3d() {
    __asm {
        cmp dword ptr [dispatch+1300], 0
        jne ready
        pushad
        push 325
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1300]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3dv() {
    __asm {
        cmp dword ptr [dispatch+1304], 0
        jne ready
        pushad
        push 326
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1304]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3f() {
    __asm {
        cmp dword ptr [dispatch+1308], 0
        jne ready
        pushad
        push 327
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1308]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3fv() {
    __asm {
        cmp dword ptr [dispatch+1312], 0
        jne ready
        pushad
        push 328
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1312]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3i() {
    __asm {
        cmp dword ptr [dispatch+1316], 0
        jne ready
        pushad
        push 329
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1316]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3iv() {
    __asm {
        cmp dword ptr [dispatch+1320], 0
        jne ready
        pushad
        push 330
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1320]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3s() {
    __asm {
        cmp dword ptr [dispatch+1324], 0
        jne ready
        pushad
        push 331
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1324]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex3sv() {
    __asm {
        cmp dword ptr [dispatch+1328], 0
        jne ready
        pushad
        push 332
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1328]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4d() {
    __asm {
        cmp dword ptr [dispatch+1332], 0
        jne ready
        pushad
        push 333
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1332]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4dv() {
    __asm {
        cmp dword ptr [dispatch+1336], 0
        jne ready
        pushad
        push 334
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1336]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4f() {
    __asm {
        cmp dword ptr [dispatch+1340], 0
        jne ready
        pushad
        push 335
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1340]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4fv() {
    __asm {
        cmp dword ptr [dispatch+1344], 0
        jne ready
        pushad
        push 336
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1344]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4i() {
    __asm {
        cmp dword ptr [dispatch+1348], 0
        jne ready
        pushad
        push 337
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1348]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4iv() {
    __asm {
        cmp dword ptr [dispatch+1352], 0
        jne ready
        pushad
        push 338
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1352]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4s() {
    __asm {
        cmp dword ptr [dispatch+1356], 0
        jne ready
        pushad
        push 339
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1356]
    }
}
extern "C" __declspec(naked) void Thunk_glVertex4sv() {
    __asm {
        cmp dword ptr [dispatch+1360], 0
        jne ready
        pushad
        push 340
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1360]
    }
}
extern "C" __declspec(naked) void Thunk_glVertexPointer() {
    __asm {
        cmp dword ptr [dispatch+1364], 0
        jne ready
        pushad
        push 341
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1364]
    }
}
extern "C" __declspec(naked) void Thunk_glViewport() {
    __asm {
        cmp dword ptr [dispatch+1368], 0
        jne ready
        pushad
        push 342
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1368]
    }
}
extern "C" __declspec(naked) void Thunk_wglChoosePixelFormat() {
    __asm {
        cmp dword ptr [dispatch+1372], 0
        jne ready
        pushad
        push 343
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1372]
    }
}
extern "C" __declspec(naked) void Thunk_wglCopyContext() {
    __asm {
        cmp dword ptr [dispatch+1376], 0
        jne ready
        pushad
        push 344
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1376]
    }
}
extern "C" __declspec(naked) void Thunk_wglCreateContext() {
    __asm {
        cmp dword ptr [dispatch+1380], 0
        jne ready
        pushad
        push 345
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1380]
    }
}
extern "C" __declspec(naked) void Thunk_wglCreateLayerContext() {
    __asm {
        cmp dword ptr [dispatch+1384], 0
        jne ready
        pushad
        push 346
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1384]
    }
}
extern "C" __declspec(naked) void Thunk_wglDescribeLayerPlane() {
    __asm {
        cmp dword ptr [dispatch+1392], 0
        jne ready
        pushad
        push 348
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1392]
    }
}
extern "C" __declspec(naked) void Thunk_wglDescribePixelFormat() {
    __asm {
        cmp dword ptr [dispatch+1396], 0
        jne ready
        pushad
        push 349
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1396]
    }
}
extern "C" __declspec(naked) void Thunk_wglGetCurrentContext() {
    __asm {
        cmp dword ptr [dispatch+1400], 0
        jne ready
        pushad
        push 350
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1400]
    }
}
extern "C" __declspec(naked) void Thunk_wglGetCurrentDC() {
    __asm {
        cmp dword ptr [dispatch+1404], 0
        jne ready
        pushad
        push 351
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1404]
    }
}
extern "C" __declspec(naked) void Thunk_wglGetDefaultProcAddress() {
    __asm {
        cmp dword ptr [dispatch+1408], 0
        jne ready
        pushad
        push 352
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1408]
    }
}
extern "C" __declspec(naked) void Thunk_wglGetLayerPaletteEntries() {
    __asm {
        cmp dword ptr [dispatch+1412], 0
        jne ready
        pushad
        push 353
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1412]
    }
}
extern "C" __declspec(naked) void Thunk_wglGetPixelFormat() {
    __asm {
        cmp dword ptr [dispatch+1416], 0
        jne ready
        pushad
        push 354
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1416]
    }
}
extern "C" __declspec(naked) void Thunk_wglRealizeLayerPalette() {
    __asm {
        cmp dword ptr [dispatch+1428], 0
        jne ready
        pushad
        push 357
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1428]
    }
}
extern "C" __declspec(naked) void Thunk_wglSetLayerPaletteEntries() {
    __asm {
        cmp dword ptr [dispatch+1432], 0
        jne ready
        pushad
        push 358
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1432]
    }
}
extern "C" __declspec(naked) void Thunk_wglSetPixelFormat() {
    __asm {
        cmp dword ptr [dispatch+1436], 0
        jne ready
        pushad
        push 359
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1436]
    }
}
extern "C" __declspec(naked) void Thunk_wglShareLists() {
    __asm {
        cmp dword ptr [dispatch+1440], 0
        jne ready
        pushad
        push 360
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1440]
    }
}
extern "C" __declspec(naked) void Thunk_wglSwapBuffers() {
    __asm {
        cmp dword ptr [dispatch+1444], 0
        jne ready
        pushad
        push 361
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1444]
    }
}
extern "C" __declspec(naked) void Thunk_wglSwapLayerBuffers() {
    __asm {
        cmp dword ptr [dispatch+1448], 0
        jne ready
        pushad
        push 362
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1448]
    }
}
extern "C" __declspec(naked) void Thunk_wglSwapMultipleBuffers() {
    __asm {
        cmp dword ptr [dispatch+1452], 0
        jne ready
        pushad
        push 363
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1452]
    }
}
extern "C" __declspec(naked) void Thunk_wglUseFontBitmapsA() {
    __asm {
        cmp dword ptr [dispatch+1456], 0
        jne ready
        pushad
        push 364
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1456]
    }
}
extern "C" __declspec(naked) void Thunk_wglUseFontBitmapsW() {
    __asm {
        cmp dword ptr [dispatch+1460], 0
        jne ready
        pushad
        push 365
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1460]
    }
}
extern "C" __declspec(naked) void Thunk_wglUseFontOutlinesA() {
    __asm {
        cmp dword ptr [dispatch+1464], 0
        jne ready
        pushad
        push 366
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1464]
    }
}
extern "C" __declspec(naked) void Thunk_wglUseFontOutlinesW() {
    __asm {
        cmp dword ptr [dispatch+1468], 0
        jne ready
        pushad
        push 367
        call Resolve
        popad
    ready:
        jmp dword ptr [dispatch+1468]
    }
}
