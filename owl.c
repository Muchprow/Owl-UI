#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include "raylib.h"

#ifdef _WIN32
void ApplyWindowsTaskbarFix(void* hwnd);
#endif

static Font customFont = { 0 };

static void AutoLoadSystemCyrillicFont(void) {
    const char* fontPaths[] = {
        "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf"
    };

    size_t count = sizeof(fontPaths) / sizeof(fontPaths[0]);
    for (size_t i = 0; i < count; i++) {
        if (FileExists(fontPaths[i])) {
            int codepoints[1200];
            int codepointsCount = 0;

            for (int c = 32; c < 255; c++) codepoints[codepointsCount++] = c;
            for (int c = 0x0400; c <= 0x04FF; c++) codepoints[codepointsCount++] = c;

            if (customFont.texture.id > 0) UnloadFont(customFont);
            customFont = LoadFontEx(fontPaths[i], 32, codepoints, codepointsCount);
            SetTextureFilter(customFont.texture, TEXTURE_FILTER_BILINEAR);
            break;
        }
    }
}

static PyObject* py_init_window(PyObject* self, PyObject* args) {
    int width, height, frameless;
    const char* title;

    if (!PyArg_ParseTuple(args, "iisi", &width, &height, &title, &frameless)) {
        return NULL;
    }

    if (frameless) {
        SetConfigFlags(FLAG_WINDOW_UNDECORATED | FLAG_WINDOW_RESIZABLE);
    } else {
        SetConfigFlags(FLAG_WINDOW_RESIZABLE);
    }

    InitWindow(width, height, title);
    SetTargetFPS(60);

#ifdef _WIN32
    if (frameless) {
        ApplyWindowsTaskbarFix(GetWindowHandle());
    }
#endif

    AutoLoadSystemCyrillicFont();

    Py_RETURN_NONE;
}

static PyObject* py_window_should_close(PyObject* self, PyObject* args) {
    if (WindowShouldClose()) Py_RETURN_TRUE;
    Py_RETURN_FALSE;
}

static PyObject* py_close_window(PyObject* self, PyObject* args) {
    if (customFont.texture.id > 0) UnloadFont(customFont);
    CloseWindow();
    Py_RETURN_NONE;
}

static PyObject* py_begin_drawing(PyObject* self, PyObject* args) {
    BeginDrawing();
    Py_RETURN_NONE;
}

static PyObject* py_end_drawing(PyObject* self, PyObject* args) {
    EndDrawing();
    Py_RETURN_NONE;
}

static PyObject* py_clear_background(PyObject* self, PyObject* args) {
    int r, g, b;
    if (!PyArg_ParseTuple(args, "iii", &r, &g, &b)) return NULL;
    ClearBackground((Color){ (unsigned char)r, (unsigned char)g, (unsigned char)b, 255 });
    Py_RETURN_NONE;
}

static PyObject* py_minimize_window(PyObject* self, PyObject* args) {
    MinimizeWindow();
    Py_RETURN_NONE;
}

static PyObject* py_toggle_maximize(PyObject* self, PyObject* args) {
    if (IsWindowMaximized()) RestoreWindow();
    else MaximizeWindow();
    Py_RETURN_NONE;
}

static PyObject* py_is_window_maximized(PyObject* self, PyObject* args) {
    if (IsWindowMaximized()) Py_RETURN_TRUE;
    Py_RETURN_FALSE;
}

static PyObject* py_get_screen_width(PyObject* self, PyObject* args) {
    return PyLong_FromLong(GetScreenWidth());
}

static PyObject* py_get_screen_height(PyObject* self, PyObject* args) {
    return PyLong_FromLong(GetScreenHeight());
}

static PyObject* py_set_window_icon(PyObject* self, PyObject* args) {
    const char* image_path;
    if (!PyArg_ParseTuple(args, "s", &image_path)) return NULL;
    if (FileExists(image_path)) {
        Image icon = LoadImage(image_path);
        if (icon.data != NULL) {
            SetWindowIcon(icon);
            UnloadImage(icon);
            Py_RETURN_TRUE;
        }
    }
    Py_RETURN_FALSE;
}

static PyObject* py_get_window_position(PyObject* self, PyObject* args) {
    Vector2 pos = GetWindowPosition();
    return Py_BuildValue("(i,i)", (int)pos.x, (int)pos.y);
}

static PyObject* py_set_window_position(PyObject* self, PyObject* args) {
    int x, y;
    if (!PyArg_ParseTuple(args, "ii", &x, &y)) return NULL;
    SetWindowPosition(x, y);
    Py_RETURN_NONE;
}

static PyObject* py_get_mouse_x(PyObject* self, PyObject* args) {
    return PyLong_FromLong(GetMouseX());
}

static PyObject* py_get_mouse_y(PyObject* self, PyObject* args) {
    return PyLong_FromLong(GetMouseY());
}

static PyObject* py_is_mouse_button_pressed(PyObject* self, PyObject* args) {
    int button;
    if (!PyArg_ParseTuple(args, "i", &button)) return NULL;
    if (IsMouseButtonPressed(button)) Py_RETURN_TRUE;
    Py_RETURN_FALSE;
}

static PyObject* py_is_mouse_button_down(PyObject* self, PyObject* args) {
    int button;
    if (!PyArg_ParseTuple(args, "i", &button)) return NULL;
    if (IsMouseButtonDown(button)) Py_RETURN_TRUE;
    Py_RETURN_FALSE;
}

static PyObject* py_get_mouse_wheel_move(PyObject* self, PyObject* args) {
    return PyFloat_FromDouble((double)GetMouseWheelMove());
}

static PyObject* py_get_char_pressed(PyObject* self, PyObject* args) {
    return PyLong_FromLong(GetCharPressed());
}

static PyObject* py_is_key_pressed(PyObject* self, PyObject* args) {
    int key;
    if (!PyArg_ParseTuple(args, "i", &key)) return NULL;
    if (IsKeyPressed(key)) Py_RETURN_TRUE;
    Py_RETURN_FALSE;
}

static PyObject* py_load_font(PyObject* self, PyObject* args) {
    const char* fontPath;
    int fontSize;
    if (!PyArg_ParseTuple(args, "si", &fontPath, &fontSize)) return NULL;

    if (FileExists(fontPath)) {
        int codepoints[1200];
        int codepointsCount = 0;
        
        for (int i = 32; i < 255; i++) codepoints[codepointsCount++] = i;
        for (int i = 0x0400; i <= 0x04FF; i++) codepoints[codepointsCount++] = i;

        if (customFont.texture.id > 0) UnloadFont(customFont);
        customFont = LoadFontEx(fontPath, fontSize, codepoints, codepointsCount);
        SetTextureFilter(customFont.texture, TEXTURE_FILTER_BILINEAR);
        Py_RETURN_TRUE;
    }
    Py_RETURN_FALSE;
}

static PyObject* py_draw_rect(PyObject* self, PyObject* args) {
    int x, y, w, h, r, g, b, a;
    float roundness;

    if (!PyArg_ParseTuple(args, "iiiiiiiif", &x, &y, &w, &h, &r, &g, &b, &a, &roundness)) return NULL;

    Color color = { (unsigned char)r, (unsigned char)g, (unsigned char)b, (unsigned char)a };
    
    if (roundness > 0.0f) {
        DrawRectangleRounded((Rectangle){ (float)x, (float)y, (float)w, (float)h }, roundness, 8, color);
    } else {
        DrawRectangle(x, y, w, h, color);
    }

    Py_RETURN_NONE;
}

static PyObject* py_draw_text(PyObject* self, PyObject* args) {
    const char* text;
    int x, y, fontSize, r, g, b;

    if (!PyArg_ParseTuple(args, "siiiiii", &text, &x, &y, &fontSize, &r, &g, &b)) return NULL;

    Color color = { (unsigned char)r, (unsigned char)g, (unsigned char)b, 255 };

    if (customFont.texture.id > 0) {
        DrawTextEx(customFont, text, (Vector2){ (float)x, (float)y }, (float)fontSize, 1.0f, color);
    } else {
        DrawText(text, x, y, fontSize, color);
    }

    Py_RETURN_NONE;
}

static PyObject* py_load_texture(PyObject* self, PyObject* args) {
    const char* path;
    if (!PyArg_ParseTuple(args, "s", &path)) return NULL;

    Texture2D tex = LoadTexture(path);
    return Py_BuildValue("(i,i,i,i)", tex.id, tex.width, tex.height, tex.mipmaps);
}

static PyObject* py_draw_texture(PyObject* self, PyObject* args) {
    int id, orig_w, orig_h, x, y, w, h;
    if (!PyArg_ParseTuple(args, "iiiiiii", &id, &orig_w, &orig_h, &x, &y, &w, &h)) return NULL;

    Texture2D tex = { id, orig_w, orig_h, 1, PIXELFORMAT_UNCOMPRESSED_R8G8B8A8 };
    Rectangle src = { 0.0f, 0.0f, (float)orig_w, (float)orig_h };
    Rectangle dest = { (float)x, (float)y, (float)w, (float)h };
    Vector2 origin = { 0.0f, 0.0f };

    DrawTexturePro(tex, src, dest, origin, 0.0f, WHITE);
    Py_RETURN_NONE;
}

static PyObject* py_begin_scissor_mode(PyObject* self, PyObject* args) {
    int x, y, w, h;
    if (!PyArg_ParseTuple(args, "iiii", &x, &y, &w, &h)) return NULL;
    BeginScissorMode(x, y, w, h);
    Py_RETURN_NONE;
}

static PyObject* py_end_scissor_mode(PyObject* self, PyObject* args) {
    EndScissorMode();
    Py_RETURN_NONE;
}

static PyMethodDef OwlMethods[] = {
    {"init_window", py_init_window, METH_VARARGS, "Initialize Window"},
    {"window_should_close", py_window_should_close, METH_NOARGS, "Check window close"},
    {"close_window", py_close_window, METH_NOARGS, "Close Window"},
    {"begin_drawing", py_begin_drawing, METH_NOARGS, "Begin Drawing"},
    {"end_drawing", py_end_drawing, METH_NOARGS, "End Drawing"},
    {"clear_background", py_clear_background, METH_VARARGS, "Clear Background"},
    
    {"minimize_window", py_minimize_window, METH_NOARGS, "Minimize window"},
    {"toggle_maximize", py_toggle_maximize, METH_NOARGS, "Toggle maximize window"},
    {"is_window_maximized", py_is_window_maximized, METH_NOARGS, "Check if window is maximized"},
    {"get_screen_width", py_get_screen_width, METH_NOARGS, "Get screen width"},
    {"get_screen_height", py_get_screen_height, METH_NOARGS, "Get screen height"},
    {"set_window_icon", py_set_window_icon, METH_VARARGS, "Set window icon"},
    
    {"get_window_position", py_get_window_position, METH_NOARGS, "Get window position"},
    {"set_window_position", py_set_window_position, METH_VARARGS, "Set window position"},
    {"get_mouse_x", py_get_mouse_x, METH_NOARGS, "Get Mouse X"},
    {"get_mouse_y", py_get_mouse_y, METH_NOARGS, "Get Mouse Y"},
    {"is_mouse_button_pressed", py_is_mouse_button_pressed, METH_VARARGS, "Is mouse button pressed"},
    {"is_mouse_button_down", py_is_mouse_button_down, METH_VARARGS, "Is mouse button down"},
    {"get_mouse_wheel_move", py_get_mouse_wheel_move, METH_NOARGS, "Get mouse wheel delta"},
    {"get_char_pressed", py_get_char_pressed, METH_NOARGS, "Get character pressed"},
    {"is_key_pressed", py_is_key_pressed, METH_VARARGS, "Check if key was pressed"},
    
    {"load_font", py_load_font, METH_VARARGS, "Load custom TTF font for UTF-8"},
    {"draw_rect", py_draw_rect, METH_VARARGS, "Draw Rectangle"},
    {"draw_text", py_draw_text, METH_VARARGS, "Draw Text"},
    {"load_texture", py_load_texture, METH_VARARGS, "Load Texture"},
    {"draw_texture", py_draw_texture, METH_VARARGS, "Draw Texture"},
    {"begin_scissor_mode", py_begin_scissor_mode, METH_VARARGS, "Begin Scissor Mode"},
    {"end_scissor_mode", py_end_scissor_mode, METH_VARARGS, "End Scissor Mode"},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef owlmodule = {
    PyModuleDef_HEAD_INIT,
    "owl_c",
    "C extension for Owl Framework",
    -1,
    OwlMethods
};

PyMODINIT_FUNC PyInit_owl_c(void) {
    return PyModule_Create(&owlmodule);
}
