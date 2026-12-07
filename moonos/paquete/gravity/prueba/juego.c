// Prueba de Gravity: un «juego» mínimo de Windows con Direct3D 11 (igual que la mayoría de los juegos).
// Abre una ventana, dibuja 300 cuadros con colores que cambian, lee el último cuadro de la tarjeta
// de video y lo guarda en cuadro.bmp. Escribe en resultado.txt qué tarjeta usó (con Gravity debe
// aparecer la de Vulkan, señal de que DXVK está traduciendo DirectX).
#define COBJMACROS
#include <windows.h>
#include <d3d11.h>
#include <stdio.h>
#include <math.h>

static LRESULT CALLBACK wp(HWND h, UINT m, WPARAM w, LPARAM l) { return DefWindowProcW(h, m, w, l); }

int main(void) {
    FILE *r = fopen("resultado.txt", "w");
    WNDCLASSW wc = {0}; wc.lpfnWndProc = wp; wc.hInstance = GetModuleHandleW(0); wc.lpszClassName = L"gravity";
    RegisterClassW(&wc);
    HWND hw = CreateWindowW(L"gravity", L"Prueba de Gravity", WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                            0, 0, 1280, 720, 0, 0, wc.hInstance, 0);
    DXGI_SWAP_CHAIN_DESC sd = {0};
    sd.BufferCount = 2; sd.BufferDesc.Width = 1280; sd.BufferDesc.Height = 720;
    sd.BufferDesc.Format = DXGI_FORMAT_R8G8B8A8_UNORM; sd.BufferUsage = DXGI_USAGE_RENDER_TARGET_OUTPUT;
    sd.OutputWindow = hw; sd.SampleDesc.Count = 1; sd.Windowed = TRUE; sd.SwapEffect = DXGI_SWAP_EFFECT_FLIP_DISCARD;
    IDXGISwapChain *sc; ID3D11Device *dev; ID3D11DeviceContext *ctx; D3D_FEATURE_LEVEL fl;
    HRESULT hr = D3D11CreateDeviceAndSwapChain(0, D3D_DRIVER_TYPE_HARDWARE, 0, 0, 0, 0, D3D11_SDK_VERSION,
                                               &sd, &sc, &dev, &fl, &ctx);
    if (FAILED(hr)) { fprintf(r, "FALLO: no se pudo crear Direct3D 11 (0x%08lx)\n", hr); fclose(r); return 1; }

    IDXGIDevice *xd; IDXGIAdapter *ad; DXGI_ADAPTER_DESC desc;
    ID3D11Device_QueryInterface(dev, &IID_IDXGIDevice, (void **)&xd);
    IDXGIDevice_GetAdapter(xd, &ad); IDXGIAdapter_GetDesc(ad, &desc);
    fprintf(r, "Tarjeta: %ls\nNivel de Direct3D: %x\n", desc.Description, fl);

    ID3D11Texture2D *bb; ID3D11RenderTargetView *rtv;
    IDXGISwapChain_GetBuffer(sc, 0, &IID_ID3D11Texture2D, (void **)&bb);
    ID3D11Device_CreateRenderTargetView(dev, (ID3D11Resource *)bb, 0, &rtv);
    DWORD t0 = GetTickCount(); int n;
    for (n = 0; n < 300; n++) {
        MSG msg; while (PeekMessageW(&msg, 0, 0, 0, PM_REMOVE)) DispatchMessageW(&msg);
        float k = n / 300.0f;
        float c[4] = {0.10f + 0.3f * k, 0.15f, 0.35f + 0.5f * (float)sin(k * 3.14159f), 1};
        ID3D11DeviceContext_ClearRenderTargetView(ctx, rtv, c);
        IDXGISwapChain_Present(sc, 0, 0);
    }
    DWORD ms = GetTickCount() - t0;
    // dejar la ventana a la vista 10 s más, para la foto
    for (DWORD t1 = GetTickCount(); GetTickCount() - t1 < 10000;) {
        MSG msg; while (PeekMessageW(&msg, 0, 0, 0, PM_REMOVE)) DispatchMessageW(&msg);
        ID3D11DeviceContext_ClearRenderTargetView(ctx, rtv, (float[4]){0.2f, 0.25f, 0.85f, 1});
        IDXGISwapChain_Present(sc, 1, 0);
    }
    fprintf(r, "Cuadros: %d en %lu ms\n", n, ms);

    // leer el último cuadro
    D3D11_TEXTURE2D_DESC td; ID3D11Texture2D_GetDesc(bb, &td);
    td.Usage = D3D11_USAGE_STAGING; td.BindFlags = 0; td.CPUAccessFlags = D3D11_CPU_ACCESS_READ; td.MiscFlags = 0;
    ID3D11Texture2D *st; ID3D11Device_CreateTexture2D(dev, &td, 0, &st);
    ID3D11DeviceContext_ClearRenderTargetView(ctx, rtv, (float[4]){0.2f, 0.25f, 0.85f, 1});
    ID3D11DeviceContext_CopyResource(ctx, (ID3D11Resource *)st, (ID3D11Resource *)bb);
    D3D11_MAPPED_SUBRESOURCE mp;
    if (FAILED(ID3D11DeviceContext_Map(ctx, (ID3D11Resource *)st, 0, D3D11_MAP_READ, 0, &mp))) {
        fprintf(r, "FALLO: no se pudo leer el cuadro\n"); fclose(r); return 1;
    }
    unsigned char *px = mp.pData;
    fprintf(r, "Color del centro: %d %d %d\n", px[360 * mp.RowPitch + 640 * 4], px[360 * mp.RowPitch + 640 * 4 + 1],
            px[360 * mp.RowPitch + 640 * 4 + 2]);
    FILE *b = fopen("cuadro.bmp", "wb");
    int W = 1280, H = 720, tam = 54 + W * H * 3;
    unsigned char hd[54] = {'B', 'M'}; *(int *)(hd + 2) = tam; *(int *)(hd + 10) = 54; *(int *)(hd + 14) = 40;
    *(int *)(hd + 18) = W; *(int *)(hd + 22) = H; *(short *)(hd + 26) = 1; *(short *)(hd + 28) = 24;
    fwrite(hd, 1, 54, b);
    for (int y = H - 1; y >= 0; y--)
        for (int x = 0; x < W; x++) { unsigned char *p = px + y * mp.RowPitch + x * 4; fputc(p[2], b); fputc(p[1], b); fputc(p[0], b); }
    fclose(b);
    fprintf(r, "OK\n"); fclose(r);
    return 0;
}
