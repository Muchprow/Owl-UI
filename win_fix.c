#ifdef _WIN32
#include <windows.h>

void ApplyWindowsTaskbarFix(void* hwnd) {
    if (!hwnd) return;
    LONG style = GetWindowLongA((HWND)hwnd, GWL_STYLE);
    SetWindowLongA((HWND)hwnd, GWL_STYLE, style | WS_MINIMIZEBOX | WS_SYSMENU);
    SetWindowPos((HWND)hwnd, NULL, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED);
}
#endif