import ctypes
from ctypes import wintypes
import sys
import unicodedata

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
LWA_ALPHA = 0x00000002
WM_HOTKEY = 0x0312
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
VK_Q = 0x51
VK_T = 0x54

DEFAULT_OPACITY = 210
DEFAULT_WINDOW_TITLE = "RubinOT Client - Shocolate Turco"
TOGGLE_HOTKEY_ID = 1
EXIT_HOTKEY_ID = 2

user32 = ctypes.windll.user32
EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def clamp_opacity(value):
    return max(0, min(255, value))


def get_window_title(hwnd):
    length = user32.GetWindowTextLengthW(hwnd)
    if length <= 0:
        return ""

    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value.strip()


def enumerate_visible_windows():
    windows = []

    @EnumWindowsProc
    def callback(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True

        title = get_window_title(hwnd)
        if title:
            windows.append({"hwnd": hwnd, "title": title})

        return True

    user32.EnumWindows(callback, 0)
    return windows


def list_titles_with_fallback():
    return sorted({window["title"] for window in enumerate_visible_windows()})


def find_windows_with_fallback():
    return enumerate_visible_windows()


def list_window_titles():
    titles = list_titles_with_fallback()

    if not titles:
        print("Nenhuma janela com título visível foi encontrada.")
        print("Dica: abra o cliente do Tibia e execute novamente.")
        return

    print("Janelas abertas encontradas:")
    for title in titles:
        print(f"- {title}")


def normalize_title(title):
    normalized = unicodedata.normalize("NFKC", title or "")
    return " ".join(normalized.strip().casefold().split())


def get_config():
    args = sys.argv[1:]

    if args and args[0].lower() in {"--listar", "-l"}:
        list_window_titles()
        sys.exit(0)

    toggle_mode = False
    if args and args[0].lower() in {"--alternar", "--toggle", "-t"}:
        toggle_mode = True
        args = args[1:]

    window_title = args[0] if args else DEFAULT_WINDOW_TITLE

    if len(args) > 1:
        try:
            opacity = clamp_opacity(int(args[1]))
        except ValueError:
            print("Opacidade inválida. Use um número entre 0 e 255.")
            sys.exit(1)
    else:
        opacity = DEFAULT_OPACITY

    return window_title, opacity, toggle_mode


def find_target_window(window_title):
    desired_title = normalize_title(window_title)
    windows = find_windows_with_fallback()

    exact_matches = [window for window in windows if normalize_title(window["title"]) == desired_title]
    if exact_matches:
        return exact_matches[0]

    partial_matches = [
        window
        for window in windows
        if desired_title in normalize_title(window["title"])
        or normalize_title(window["title"]) in desired_title
    ]
    if partial_matches:
        return partial_matches[0]

    return None


def get_similar_titles(window_title, limit=5):
    desired_title = normalize_title(window_title)
    words = [word for word in desired_title.split() if len(word) >= 3]
    titles = list_titles_with_fallback()

    similar_titles = []
    for title in titles:
        normalized_title = normalize_title(title)
        if desired_title and (desired_title in normalized_title or normalized_title in desired_title):
            similar_titles.append(title)
            continue

        if words and any(word in normalized_title for word in words):
            similar_titles.append(title)

    return similar_titles[:limit]


def set_window_opacity(target_hwnd, opacity):
    ex_style = user32.GetWindowLongW(target_hwnd, GWL_EXSTYLE)
    user32.SetWindowLongW(target_hwnd, GWL_EXSTYLE, ex_style | WS_EX_LAYERED)
    user32.SetLayeredWindowAttributes(target_hwnd, 0, opacity, LWA_ALPHA)


def restore_window_opacity(target_hwnd):
    set_window_opacity(target_hwnd, 255)


def apply_transparency(window_title, opacity):
    target_window = find_target_window(window_title)

    if target_window is None:
        print(f'Janela "{window_title}" não encontrada.')
        similar_titles = get_similar_titles(window_title)
        if similar_titles:
            print("Títulos parecidos encontrados:")
            for title in similar_titles:
                print(f"- {title}")
        else:
            print("Dica: execute com --listar e copie apenas parte do título, por exemplo: Tibia")
        return None

    target_hwnd = target_window["hwnd"]
    set_window_opacity(target_hwnd, opacity)

    print(f'Opacidade da janela "{target_window["title"]}" alterada para {opacity}.')
    return target_window


def watch_toggle_mode(window_title, opacity):
    target_window = apply_transparency(window_title, opacity)
    if target_window is None:
        return False

    target_hwnd = target_window["hwnd"]
    current_opacity = opacity
    message = wintypes.MSG()

    if not user32.RegisterHotKey(None, TOGGLE_HOTKEY_ID, MOD_CONTROL | MOD_SHIFT, VK_T):
        print("Não foi possível registrar o atalho Ctrl+Shift+T.")
        return False

    if not user32.RegisterHotKey(None, EXIT_HOTKEY_ID, MOD_CONTROL | MOD_SHIFT, VK_Q):
        user32.UnregisterHotKey(None, TOGGLE_HOTKEY_ID)
        print("Não foi possível registrar o atalho Ctrl+Shift+Q.")
        return False

    print("Modo de atalho ativado.")
    print("Ctrl+Shift+T alterna entre opaco e semi-transparente.")
    print("Ctrl+Shift+Q restaura a opacidade e encerra o modo de atalho.")

    try:
        while user32.GetMessageW(ctypes.byref(message), None, 0, 0) != 0:
            if message.message != WM_HOTKEY:
                continue

            if message.wParam == TOGGLE_HOTKEY_ID:
                current_opacity = 255 if current_opacity != 255 else opacity
                set_window_opacity(target_hwnd, current_opacity)
                print(f'Janela "{target_window["title"]}" agora está com opacidade {current_opacity}.')
            elif message.wParam == EXIT_HOTKEY_ID:
                restore_window_opacity(target_hwnd)
                print(f'Janela "{target_window["title"]}" restaurada para opacidade 255.')
                break
    finally:
        user32.UnregisterHotKey(None, TOGGLE_HOTKEY_ID)
        user32.UnregisterHotKey(None, EXIT_HOTKEY_ID)

    return True


if __name__ == "__main__":
    title, opacity_value, toggle_mode = get_config()

    if toggle_mode:
        watch_toggle_mode(title, opacity_value)
    else:
        apply_transparency(title, opacity_value)