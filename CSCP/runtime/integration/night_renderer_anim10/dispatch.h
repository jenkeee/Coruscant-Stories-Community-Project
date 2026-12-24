#pragma once
#include <windows.h>
extern void* dispatch[];
extern const char* const exports[];
extern const unsigned exportCount;
extern "C" void* __stdcall Resolve(unsigned index);
