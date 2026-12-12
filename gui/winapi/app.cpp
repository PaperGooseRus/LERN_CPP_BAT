#include "app.hpp"
#include <windows.h>

// Обработка сообщений окна. Остальные сообщения передаются Windows.
static LRESULT CALLBACK windowProc(HWND window, UINT message,
                                   WPARAM wParam, LPARAM lParam) {
    if (message == WM_DESTROY) {
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(window, message, wParam, lParam);
}

pgr::Result runWinApiApp(int argc, char* argv[]) {
    (void)argc;
    (void)argv;
    const HINSTANCE instance = GetModuleHandleW(nullptr);
    if (!instance) return {pgr::Error::gui_init, GetLastError()};

    // Регистрируем класс обычного окна без сторонних GUI-библиотек.
    const wchar_t className[] = L"PGR_DevSync_Window";
    WNDCLASSW wc{};
    wc.lpfnWndProc = windowProc;
    wc.hInstance = instance;
    wc.lpszClassName = className;
    wc.hCursor = LoadCursorW(nullptr, MAKEINTRESOURCEW(32512));
    wc.hbrBackground = GetSysColorBrush(COLOR_WINDOW);
    if (!RegisterClassW(&wc)) return {pgr::Error::gui_init, GetLastError()};

    // Размер клиентской области соответствует прежнему окну Qt.
    RECT rect{0, 0, 320, 240};
    if (!AdjustWindowRect(&rect, WS_OVERLAPPEDWINDOW, FALSE)) return {pgr::Error::gui_window, GetLastError()};
    HWND window = CreateWindowExW(0, className, L"WinAPI Window",
        WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT,
        rect.right - rect.left, rect.bottom - rect.top,
        nullptr, nullptr, instance, nullptr);
    if (!window) return {pgr::Error::gui_window, GetLastError()};
    ShowWindow(window, SW_SHOWNORMAL);
    UpdateWindow(window);

    // GetMessageW: >0 — сообщение, 0 — выход, -1 — ошибка.
    MSG msg{};
    for (;;) {
        const BOOL result = GetMessageW(&msg, nullptr, 0, 0);
        if (result == -1) return {pgr::Error::gui_loop, GetLastError()};
        if (result == 0) return {msg.wParam == 0 ? pgr::Error::ok : pgr::Error::run, static_cast<std::uint32_t>(msg.wParam)};
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
}
