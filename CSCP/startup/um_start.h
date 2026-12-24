/* um.vision startup changes, 2026-12-24. English diagnostics. PyInstaller bootloader license and exception. */
#pragma once
#include <windows.h>
#include <stdio.h>
#include <shellapi.h>
#pragma comment(lib, "shell32.lib")
#define UM_URL L"https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170"
static const wchar_t *um_title(void) {
    wchar_t file[32768] = {0};
    GetModuleFileNameW(NULL, file, 32767);
    const wchar_t *leaf = wcsrchr(file, L'\\');
    return !_wcsicmp(leaf ? leaf+1 : file, L"K1ResolutionFix.exe") ?
        L"K1 Resolution Fix" : L"Coruscant Stories Setup";
}
static int um_supported(DWORD major, DWORD minor) {
    return major > 6 || (major == 6 && minor >= 3);
}
static int um_start(void) {
    typedef LONG (WINAPI *VersionFn)(OSVERSIONINFOW *);
    VersionFn read_version = (VersionFn)GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "RtlGetVersion");
    OSVERSIONINFOW v = {0};
    v.dwOSVersionInfoSize = sizeof(v);
    if (!read_version || read_version(&v) != 0) {
        MessageBoxW(NULL,L"Could not determine the Windows version. Report code OS-01 to the developers.",um_title(),MB_ICONERROR);
        return 0;
    }
    if (!um_supported(v.dwMajorVersion,v.dwMinorVersion)) {
        MessageBoxW(NULL,L"This program cannot run on Windows versions older than 8.1, including Windows 7. Use 64-bit Windows 10 or 11. You do not need to install Python.",um_title(),MB_ICONERROR);
        return 0;
    }
    return 1;
}
static void um_error(const wchar_t *details, DWORD code) {
    wchar_t message[4096];
    _snwprintf_s(message,4096,_TRUNCATE,L"Startup error (%lu). Extract the complete download to a writable folder and try again. If this happens again, report the error code to the developers.\n\n%ls",code,details);
    MessageBoxW(NULL,message,um_title(),MB_ICONERROR);
}
/* Only a separately proven external requirement may enable this path.
   Bundled VCRUNTIME files are NOT external prerequisites. */
static void um_dependency_error(DWORD code, int proven_external_vc, int package_verified) {
    if (!proven_external_vc || !package_verified) {
        um_error(L"Could not load the bundled Python interpreter. Do not install Python or individual DLL files.",code);
        return;
    }
    if (MessageBoxW(NULL,L"The 64-bit Visual C++ runtime is unavailable. Open the Microsoft repair page? Choose No to close.",um_title(),MB_YESNO|MB_DEFBUTTON2|MB_ICONERROR)==IDYES) {
        if ((INT_PTR)ShellExecuteW(NULL,L"open",UM_URL,NULL,NULL,SW_SHOWNORMAL)<=32)
            MessageBoxW(NULL,UM_URL,um_title(),MB_ICONINFORMATION);
    }
}
