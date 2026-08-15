import sys
import owl_c

COLOR_MAP = {
    "red":       (220, 50, 50),
    "green":     (40, 160, 80),
    "blue":      (40, 90, 190),
    "dark":      (30, 30, 35),
    "gray":      (100, 100, 100),
    "lightgray": (180, 180, 180),
    "orange":    (230, 120, 30),
    "purple":    (140, 60, 180),
    "black":     (15, 15, 15),
    "white":     (240, 240, 240)
}

def parse_color(color_input):
    if isinstance(color_input, str):
        return COLOR_MAP.get(color_input.lower(), (100, 100, 100))
    return color_input

def adjust_brightness(color, factor=1.25):
    r, g, b = color
    return (min(255, int(r * factor)), min(255, int(g * factor)), min(255, int(b * factor)))

def safe_draw_rect(x: int, y: int, w: int, h: int, color, alpha: int = 255, radius: float = 0.0):
    r, g, b = parse_color(color) if isinstance(color, str) else color
    owl_c.draw_rect(int(x), int(y), int(w), int(h), int(r), int(g), int(b), int(alpha), float(radius))


class Window:
    def __init__(self, title: str = "Owl Application", width: int = 800, height: int = 600, bg_color="black", frameless: bool = False, icon_path: str = None):
        self.title = title
        self.width = width
        self.height = height
        self.bg_color = parse_color(bg_color)
        self.widgets = []
        self.frameless = frameless
        
        owl_c.init_window(self.width, self.height, self.title, 1 if frameless else 0)

        if icon_path:
            owl_c.set_window_icon(icon_path)

    def add(self, widget):
        self.widgets.append(widget)
        return widget

    def run(self):
        while not owl_c.window_should_close():
            owl_c.begin_drawing()
            owl_c.clear_background(*self.bg_color)

            for widget in self.widgets:
                widget.update_and_render()

            owl_c.end_drawing()

        owl_c.close_window()


class TitleBar:
    def __init__(
        self, 
        title: str = "Owl Window", 
        height: int = 35, 
        bg="dark", 
        title_color="white",
        icon_path: str = None,
        icon_size: int = 20,
        show_control_buttons: bool = True,
        close_bg_hover="red",
        on_close=None
    ):
        self.title = title
        self.height = height
        self.bg = parse_color(bg)
        self.title_color = parse_color(title_color)
        self.show_control_buttons = show_control_buttons
        self.close_bg_hover = parse_color(close_bg_hover)
        self.on_close = on_close
        
        self.icon_path = icon_path
        self.icon_size = icon_size
        self.icon_tex = owl_c.load_texture(icon_path) if icon_path else None

        self.drag_start_x = 0
        self.drag_start_y = 0
        self.is_dragging = False

    def update_and_render(self):
        mx, my = owl_c.get_mouse_x(), owl_c.get_mouse_y()
        win_w = owl_c.get_screen_width()

        safe_draw_rect(0, 0, win_w, self.height, self.bg)
        
        start_x = 12
        if self.icon_tex:
            tex_id, tex_w, tex_h, _ = self.icon_tex
            icon_y = (self.height - self.icon_size) // 2
            owl_c.draw_texture(tex_id, tex_w, tex_h, start_x, icon_y, self.icon_size, self.icon_size)
            start_x += self.icon_size + 10

        text_y = max(2, (self.height - 18) // 2)
        owl_c.draw_text(self.title, start_x, text_y, 16, *self.title_color)

        is_hovering_controls = False

        if self.show_control_buttons:
            btn_w = 35
            btn_h = self.height - 8
            btn_y = 4
            
            close_x = win_w - btn_w - 5
            max_x = close_x - btn_w - 4
            min_x = max_x - btn_w - 4

            is_close_hover = (close_x <= mx <= close_x + btn_w) and (btn_y <= my <= btn_y + btn_h)
            is_max_hover   = (max_x <= mx <= max_x + btn_w) and (btn_y <= my <= btn_y + btn_h)
            is_min_hover   = (min_x <= mx <= min_x + btn_w) and (btn_y <= my <= btn_y + btn_h)

            is_hovering_controls = is_close_hover or is_max_hover or is_min_hover

            min_bg = (90, 90, 95) if is_min_hover else (60, 60, 65)
            safe_draw_rect(min_x, btn_y, btn_w, btn_h, min_bg, 255, 0.2)
            owl_c.draw_text("-", min_x + 13, btn_y + (btn_h // 4) - 2, 18, 255, 255, 255)

            max_bg = (90, 90, 95) if is_max_hover else (60, 60, 65)
            safe_draw_rect(max_x, btn_y, btn_w, btn_h, max_bg, 255, 0.2)
            is_maxed = owl_c.is_window_maximized()
            max_icon = "=" if is_maxed else "[]"
            owl_c.draw_text(max_icon, max_x + 11, btn_y + (btn_h // 4) - 2, 14, 255, 255, 255)

            close_bg = self.close_bg_hover if is_close_hover else (60, 60, 65)
            safe_draw_rect(close_x, btn_y, btn_w, btn_h, close_bg, 255, 0.2)
            owl_c.draw_text("X", close_x + 12, btn_y + (btn_h // 4), 16, 255, 255, 255)

            if owl_c.is_mouse_button_pressed(0):
                if is_min_hover:
                    owl_c.minimize_window()
                elif is_max_hover:
                    owl_c.toggle_maximize()
                elif is_close_hover:
                    if self.on_close:
                        self.on_close()
                    else:
                        owl_c.close_window()
                        sys.exit(0)

        if my <= self.height and not is_hovering_controls and owl_c.is_mouse_button_pressed(0):
            self.is_dragging = True
            self.drag_start_x = mx
            self.drag_start_y = my

        if self.is_dragging:
            if owl_c.is_mouse_button_down(0):
                wx, wy = owl_c.get_window_position()
                owl_c.set_window_position(wx + (mx - self.drag_start_x), wy + (my - self.drag_start_y))
            else:
                self.is_dragging = False


class VBox:
    def __init__(self, x: int = 0, y: int = 0, spacing: int = 15):
        self.x = x
        self.y = y
        self.spacing = spacing
        self.widgets = []

    def add(self, widget):
        self.widgets.append(widget)
        return widget

    @property
    def width(self):
        return max((w.width for w in self.widgets), default=0)

    @property
    def height(self):
        if not self.widgets: return 0
        return sum(w.height for w in self.widgets) + self.spacing * (len(self.widgets) - 1)

    def update_and_render(self):
        current_y = self.y
        for widget in self.widgets:
            widget.x = self.x
            widget.y = current_y
            widget.update_and_render()
            current_y += widget.height + self.spacing


class HBox:
    def __init__(self, x: int = 0, y: int = 0, spacing: int = 15):
        self.x = x
        self.y = y
        self.spacing = spacing
        self.widgets = []

    def add(self, widget):
        self.widgets.append(widget)
        return widget

    @property
    def width(self):
        if not self.widgets: return 0
        return sum(w.width for w in self.widgets) + self.spacing * (len(self.widgets) - 1)

    @property
    def height(self):
        return max((w.height for w in self.widgets), default=0)

    def update_and_render(self):
        current_x = self.x
        for widget in self.widgets:
            widget.x = current_x
            widget.y = self.y
            widget.update_and_render()
            current_x += widget.width + self.spacing


class ScrollView:
    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.scroll_y = 0
        self.content = None

    def add(self, widget):
        self.content = widget
        return widget

    def update_and_render(self):
        mx, my = owl_c.get_mouse_x(), owl_c.get_mouse_y()

        if self.x <= mx <= self.x + self.width and self.y <= my <= self.y + self.height:
            wheel = owl_c.get_mouse_wheel_move()
            if wheel != 0:
                self.scroll_y += wheel * 20
                if self.scroll_y > 0: self.scroll_y = 0

        owl_c.begin_scissor_mode(self.x, self.y, self.width, self.height)

        if self.content:
            self.content.x = self.x
            self.content.y = self.y + int(self.scroll_y)
            self.content.update_and_render()

        owl_c.end_scissor_mode()


class Label:
    def __init__(self, text: str, x: int = 0, y: int = 0, size: int = 20, color="white"):
        self.text = text
        self.x = x
        self.y = y
        self.size = size
        self.color = parse_color(color)

    @property
    def width(self): return len(self.text) * (self.size // 2)
    @property
    def height(self): return self.size

    def update_and_render(self):
        owl_c.draw_text(self.text, self.x, self.y, self.size, *self.color)


class Button:
    def __init__(self, text: str, x: int = 0, y: int = 0, width: int = None, height: int = 40, on_click=None, bg="blue", padding: int = 20, radius: float = 0.2):
        self.text = text
        self.x = x
        self.y = y
        self.height = height
        self.on_click = on_click
        self.padding = padding
        self.radius = radius
        self.width = len(text) * 10 + (padding * 2) if width is None else width
        self.bg_idle = parse_color(bg)
        self.bg_hover = adjust_brightness(self.bg_idle)

    def update_and_render(self):
        mx, my = owl_c.get_mouse_x(), owl_c.get_mouse_y()
        is_hover = (self.x <= mx <= self.x + self.width) and (self.y <= my <= self.y + self.height)
        color = self.bg_hover if is_hover else self.bg_idle

        safe_draw_rect(self.x, self.y, self.width, self.height, color, 255, self.radius)

        if is_hover and owl_c.is_mouse_button_pressed(0):
            if self.on_click: self.on_click()

        owl_c.draw_text(self.text, self.x + self.padding, self.y + (self.height // 4), 18, 255, 255, 255)


class Slider:
    def __init__(self, min_val: float = 0.0, max_val: float = 100.0, value: float = 50.0, x: int = 0, y: int = 0, width: int = 200, height: int = 20, on_change=None):
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.on_change = on_change
        self.is_dragging = False

    def update_and_render(self):
        mx, my = owl_c.get_mouse_x(), owl_c.get_mouse_y()

        if owl_c.is_mouse_button_pressed(0) and (self.x <= mx <= self.x + self.width) and (self.y <= my <= self.y + self.height):
            self.is_dragging = True

        if self.is_dragging:
            if owl_c.is_mouse_button_down(0):
                pct = max(0.0, min(1.0, (mx - self.x) / float(self.width)))
                self.value = self.min_val + pct * (self.max_val - self.min_val)
                if self.on_change: self.on_change(self.value)
            else:
                self.is_dragging = False

        safe_draw_rect(self.x, self.y + 6, self.width, 8, (60, 60, 60), 255, 0.4)
        pct = (self.value - self.min_val) / (self.max_val - self.min_val)
        fill_w = int(self.width * pct)
        safe_draw_rect(self.x, self.y + 6, fill_w, 8, (40, 160, 80), 255, 0.4)

        handle_x = self.x + fill_w - 6
        safe_draw_rect(handle_x, self.y, 12, self.height, (240, 240, 240), 255, 0.5)


class ProgressBar:
    def __init__(self, value: float = 0.0, x: int = 0, y: int = 0, width: int = 200, height: int = 20, color="green"):
        self.value = value
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = parse_color(color)

    def update_and_render(self):
        safe_draw_rect(self.x, self.y, self.width, self.height, (40, 40, 40), 255, 0.3)
        pct = max(0.0, min(1.0, self.value / 100.0))
        fill_w = int(self.width * pct)
        if fill_w > 0:
            safe_draw_rect(self.x, self.y, fill_w, self.height, self.color, 255, 0.3)


class TextInput:
    def __init__(self, placeholder: str = "Type here...", x: int = 0, y: int = 0, width: int = 250, height: int = 40):
        self.placeholder = placeholder
        self.text = ""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_focused = False

    def update_and_render(self):
        mx, my = owl_c.get_mouse_x(), owl_c.get_mouse_y()

        if owl_c.is_mouse_button_pressed(0):
            self.is_focused = (self.x <= mx <= self.x + self.width) and (self.y <= my <= self.y + self.height)

        if self.is_focused:
            char = owl_c.get_char_pressed()
            while char > 0:
                if 32 <= char <= 126 or char >= 0x0400:
                    self.text += chr(char)
                char = owl_c.get_char_pressed()

            if owl_c.is_key_pressed(259) and len(self.text) > 0:
                self.text = self.text[:-1]

        border_color = (70, 130, 240) if self.is_focused else (80, 80, 80)
        safe_draw_rect(self.x, self.y, self.width, self.height, border_color, 255, 0.2)
        safe_draw_rect(self.x + 2, self.y + 2, self.width - 4, self.height - 4, (30, 30, 30), 255, 0.2)

        display_text = self.text if self.text else self.placeholder
        text_color = (255, 255, 255) if self.text else (120, 120, 120)
        owl_c.draw_text(display_text, self.x + 10, self.y + 10, 18, *text_color)


class Checkbox:
    def __init__(self, label: str, checked: bool = False, x: int = 0, y: int = 0, on_change=None):
        self.label = label
        self.checked = checked
        self.x = x
        self.y = y
        self.size = 24
        self.on_change = on_change

    @property
    def width(self): return self.size + 10 + len(self.label) * 10
    @property
    def height(self): return self.size

    def update_and_render(self):
        mx, my = owl_c.get_mouse_x(), owl_c.get_mouse_y()
        is_hover = (self.x <= mx <= self.x + self.width) and (self.y <= my <= self.y + self.height)

        if is_hover and owl_c.is_mouse_button_pressed(0):
            self.checked = not self.checked
            if self.on_change: self.on_change(self.checked)

        bg_col = (50, 180, 80) if self.checked else ((70, 70, 70) if is_hover else (40, 40, 40))
        safe_draw_rect(self.x, self.y, self.size, self.size, bg_col, 255, 0.3)

        if self.checked:
            owl_c.draw_text("V", self.x + 6, self.y + 2, 18, 255, 255, 255)

        owl_c.draw_text(self.label, self.x + self.size + 10, self.y + 2, 18, 240, 240, 240)


class Image:
    def __init__(self, path: str, width: int = 100, height: int = 100, x: int = 0, y: int = 0):
        self.path = path
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.tex_data = owl_c.load_texture(path)

    def update_and_render(self):
        tex_id, tex_w, tex_h, _ = self.tex_data
        owl_c.draw_texture(tex_id, tex_w, tex_h, self.x, self.y, self.width, self.height)
