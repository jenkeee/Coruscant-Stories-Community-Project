@echo off
setlocal
if not defined WindowsSdkDir exit /b 2
if not "%VSCMD_ARG_TGT_ARCH%"=="x86" exit /b 3
if not exist "%~1" mkdir "%~1"
pushd "%~1"
if errorlevel 1 exit /b 1
cl.exe /nologo /std:c++17 /W4 /O2 /MT /EHsc /DNOMINMAX /I"%~dp0integration\night_renderer_anim10" /c /Drefract=night_refract /Fonight_refraction.obj "%~dp0integration\night_renderer_anim10\refract.cpp"
if errorlevel 1 exit /b 1
cl.exe /nologo /std:c++17 /W4 /O2 /MT /EHsc /DNOMINMAX /I"%~dp0integration\night_renderer_anim10" /LD /DCORUSCANT_GLASS_PRODUCTION "%~dp0integration\mal01_glass\production_dispatch.cpp" night_refraction.obj /DCS_MASK_FEATS_REVIEW "%~dp0integration\mal01_glass\mask_feats.cpp" advapi32.lib "%~dp0integration\night_renderer_anim10\forwarders.cpp" "%~dp0integration\night_renderer_anim10\probe.cpp" "%~dp0integration\mal01_glass\glass.cpp" /link /Brepro /DEF:"%~dp0glass.def" /OUT:opengl32.dll
exit /b %errorlevel%
