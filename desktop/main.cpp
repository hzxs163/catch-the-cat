// 围住小猫 —— Windows 桌面壳 (原生 WebView2 + Win32 + WRL)
// 用系统 WebView2 (Chromium 内核) 渲染，前端以自包含 HTML 内嵌进 exe。
// 静态链接 WebView2LoaderStatic.lib，产物为单个便携 exe。
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <string>
#include <WebView2.h>
#include <wrl/client.h>
#include <wrl/event.h>
#include "bundle_html.h"

#pragma comment(lib, "WebView2LoaderStatic.lib")
#pragma comment(lib, "user32.lib")
#pragma comment(lib, "ole32.lib")

using Microsoft::WRL::ComPtr;
using Microsoft::WRL::Callback;

static HWND g_hwnd = nullptr;
static ComPtr<ICoreWebView2Controller> g_controller;

static std::wstring utf8_to_wide(const char *data, size_t len) {
    int wlen = MultiByteToWideChar(CP_UTF8, 0, data, (int)len, nullptr, 0);
    std::wstring out(wlen, L'\0');
    if (wlen > 0) MultiByteToWideChar(CP_UTF8, 0, data, (int)len, &out[0], wlen);
    return out;
}

static void update_bounds() {
    if (!g_controller) return;
    RECT rc;
    GetClientRect(g_hwnd, &rc);
    g_controller->put_Bounds(rc);
}

static LRESULT CALLBACK WndProc(HWND h, UINT msg, WPARAM w, LPARAM l) {
    switch (msg) {
        case WM_SIZE:
            update_bounds();
            return 0;
        case WM_DESTROY:
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProc(h, msg, w, l);
}

static void create_webview() {
    HRESULT hr = CreateCoreWebView2EnvironmentWithOptions(
        nullptr, nullptr, nullptr,
        Callback<ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler>(
            [](HRESULT result, ICoreWebView2Environment *envArg) -> HRESULT {
                if (FAILED(result) || !envArg) return result;
                ComPtr<ICoreWebView2Environment> env;
                env = envArg;
                return env->CreateCoreWebView2Controller(
                    g_hwnd,
                    Callback<ICoreWebView2CreateCoreWebView2ControllerCompletedHandler>(
                        [](HRESULT r2, ICoreWebView2Controller *ctrlArg) -> HRESULT {
                            if (FAILED(r2) || !ctrlArg) return r2;
                            g_controller = ctrlArg;
                            ComPtr<ICoreWebView2> webview;
                            g_controller->get_CoreWebView2(&webview);
                            if (webview) {
                                std::wstring html =
                                    utf8_to_wide((const char *)bundle_html, bundle_html_len);
                                webview->NavigateToString(html.c_str());
                            }
                            update_bounds();
                            return S_OK;
                        }).Get());
            }).Get());
    if (FAILED(hr)) {
        MessageBoxW(nullptr, L"初始化 WebView2 失败，请确认系统已安装 WebView2 Runtime。",
                    L"围住小猫", MB_OK | MB_ICONERROR);
    }
}

int WINAPI wWinMain(HINSTANCE hInst, HINSTANCE, LPWSTR, int) {
    WNDCLASSW wc{};
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hInst;
    wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
    wc.hbrBackground = (HBRUSH)(COLOR_WINDOW + 1);
    wc.lpszClassName = L"CatchTheCatWndClass";
    RegisterClassW(&wc);

    g_hwnd = CreateWindowW(wc.lpszClassName, L"围住小猫", WS_OVERLAPPEDWINDOW,
                           CW_USEDEFAULT, CW_USEDEFAULT, 560, 660,
                           nullptr, nullptr, hInst, nullptr);
    if (!g_hwnd) return 1;
    ShowWindow(g_hwnd, SW_SHOW);
    UpdateWindow(g_hwnd);

    create_webview();

    MSG m;
    while (GetMessage(&m, nullptr, 0, 0)) {
        TranslateMessage(&m);
        DispatchMessage(&m);
    }
    return (int)m.wParam;
}
