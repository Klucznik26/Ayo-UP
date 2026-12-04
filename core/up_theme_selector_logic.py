from core.up_settings_logic import SettingsLogic


DARK_THEME = {
    'name': 'dark',
    'bg_main': '#0F1412',
    'bg_panel': '#161D1A',
    'bg_panel_alt': '#121917',
    'panel_bg': '#161D1A',
    'narrow_bg': '#161D1A',
    'border': '#25332D',
    'panel_border': '#1F2A25',
    'narrow_border': '#1F2A25',
    'text': '#CFE8DC',
    'text_muted': '#7FAF9D',
    'button_bg': '#1C2622',
    'button_hover': '#1F3A30',
    'button_pressed': '#04E38A',
    'button_disabled_bg': '#121917',
    'button_disabled_text': 'rgba(207, 232, 220, 0.4)',
    'button_text': '#1AA178',
    'button_hover_text': '#E6FFF6',
    'button_pressed_text': '#0F1412',
    'icon_color': '#CFE8DC',
    'hover': 'rgba(255, 255, 255, 0.15)',
    'title': '#E6FFF6',
    'danger': '#ff5a5a',
    'danger_hover': 'rgba(255, 90, 90, 0.18)',
    'field_bg': '#121917',
    'field_alt_bg': '#121917',
    'corner_bg': '#121917',
    'selection_bg': '#04E38A',
    'selection_text': '#0F1412',
    'accent': '#04E38A',
    'accent_hover': '#1F3A30',
    'accent_pressed': '#03B86F',
    'scrollbar_handle': '#25332D',
    'scrollbar_handle_hover': '#04E38A',
    'run_btn_bg': '#1F3A30',
    'run_btn_color': '#1AA178',
    'run_btn_border': '1px solid #25332D',
    'run_btn_hover_bg': '#04E38A',
    'run_btn_hover_color': '#0F1412',
    'run_btn_hover_border': '1px solid #04E38A',
    'run_btn_pressed_bg': '#03B86F',
}

LIGHT_THEME = {
    'name': 'light',
    'bg_main': '#F4EFE6',
    'bg_panel': '#FFFFFF',
    'bg_panel_alt': '#F0E8DC',
    'panel_bg': '#FFFFFF',
    'narrow_bg': '#FFFFFF',
    'border': '#D6C8B4',
    'panel_border': '#D6C8B4',
    'narrow_border': '#D6C8B4',
    'text': '#2F2620',
    'text_muted': '#7A6B5C',
    'button_bg': '#F0E8DC',
    'button_hover': '#E6DED4',
    'button_pressed': '#DCD4CA',
    'button_disabled_bg': '#F4EFE6',
    'button_disabled_text': '#7A6B5C',
    'button_text': '#0B6B52',
    'button_hover_text': '#0B6B52',
    'button_pressed_text': '#0B6B52',
    'icon_color': '#2F2620',
    'hover': '#F0E8DC',
    'title': '#2F2620',
    'danger': '#C2410C',
    'danger_hover': 'rgba(201, 106, 58, 0.18)',
    'field_bg': '#F0E8DC',
    'field_alt_bg': '#FFFFFF',
    'corner_bg': '#F0E8DC',
    'selection_bg': '#C96A3A',
    'selection_text': '#FFFFFF',
    'accent': '#C96A3A',
    'accent_hover': '#D97A4A',
    'accent_pressed': '#B95A2A',
    'scrollbar_handle': '#C96A3A',
    'scrollbar_handle_hover': '#D97A4A',
    'run_btn_bg': '#C96A3A',
    'run_btn_color': '#084A39',
    'run_btn_border': 'none',
    'run_btn_hover_bg': '#D97A4A',
    'run_btn_hover_color': '#084A39',
    'run_btn_hover_border': 'none',
    'run_btn_pressed_bg': '#B95A2A',
}

CREATIVE_THEME = {
    'name': 'creative',
    'bg_main': '#2A1418',
    'bg_panel': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2A1418, stop:1 #4A2A30)',
    'bg_panel_alt': '#2A1418',
    'panel_bg': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2A1418, stop:1 #4A2A30)',
    'narrow_bg': 'qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2A1418, stop:1 #4A2A30)',
    'border': 'rgba(255, 243, 232, 0.1)',
    'panel_border': 'rgba(255, 243, 232, 0.1)',
    'narrow_border': 'rgba(255, 243, 232, 0.1)',
    'text': '#FFF3E8',
    'text_muted': 'rgba(255, 243, 232, 0.6)',
    'button_bg': '#E6C7A1',
    'button_hover': '#FF8A3D',
    'button_pressed': '#D66A20',
    'button_disabled_bg': '#4A2A30',
    'button_disabled_text': 'rgba(255, 243, 232, 0.4)',
    'button_text': '#0B6B52',
    'button_hover_text': '#084A39',
    'button_pressed_text': '#FFF3E8',
    'icon_color': '#FFF3E8',
    'hover': '#4A2A30',
    'title': '#FFF3E8',
    'danger': '#FF8A3D',
    'danger_hover': 'rgba(255, 138, 61, 0.18)',
    'field_bg': '#2A1418',
    'field_alt_bg': '#2A1418',
    'corner_bg': '#2A1418',
    'selection_bg': '#FF8A3D',
    'selection_text': '#2A1418',
    'accent': '#FF8A3D',
    'accent_hover': '#FFAB73',
    'accent_pressed': '#D66A20',
    'scrollbar_handle': '#E6C7A1',
    'scrollbar_handle_hover': '#FF8A3D',
    'run_btn_bg': '#FF8A3D',
    'run_btn_color': '#084A39',
    'run_btn_border': 'none',
    'run_btn_hover_bg': '#04E38A',
    'run_btn_hover_color': '#0F1412',
    'run_btn_hover_border': 'none',
    'run_btn_pressed_bg': '#D66A20',
}

RELAX_THEME = {
    'name': 'relax',
    'bg_main': '#C0D3AC',
    'bg_panel': '#E7E3D8',
    'bg_panel_alt': '#F0EDE5',
    'panel_bg': '#E7E3D8',
    'narrow_bg': '#E7E3D8',
    'border': '#88B283',
    'panel_border': '#88B283',
    'narrow_border': '#88B283',
    'text': '#2F3E36',
    'text_muted': '#6B7F72',
    'button_bg': '#E7E3D8',
    'button_hover': '#F2EFE7',
    'button_pressed': '#D7D3C8',
    'button_disabled_bg': '#C9D2BE',
    'button_disabled_text': '#6B7F72',
    'button_text': '#0B6B52',
    'button_hover_text': '#0B6B52',
    'button_pressed_text': '#0B6B52',
    'icon_color': '#2F3E36',
    'hover': '#E7E3D8',
    'title': '#2F3E36',
    'danger': '#A8552F',
    'danger_hover': 'rgba(115, 174, 116, 0.18)',
    'field_bg': '#F0EDE5',
    'field_alt_bg': '#F7FBF3',
    'corner_bg': '#F0EDE5',
    'selection_bg': '#73AE74',
    'selection_text': '#FFFFFF',
    'accent': '#73AE74',
    'accent_hover': '#98C998',
    'accent_pressed': '#5B8A5E',
    'scrollbar_handle': '#73AE74',
    'scrollbar_handle_hover': '#98C998',
    'run_btn_bg': '#73AE74',
    'run_btn_color': '#084A39',
    'run_btn_border': 'none',
    'run_btn_hover_bg': '#98C998',
    'run_btn_hover_color': '#084A39',
    'run_btn_hover_border': 'none',
    'run_btn_pressed_bg': '#5B8A5E',
}

ARCTIC_THEME = {
    'name': 'arctic',
    'bg_main': '#0A1423',
    'bg_panel': '#101D33',
    'bg_panel_alt': '#12213A',
    'panel_bg': '#101D33',
    'narrow_bg': '#101D33',
    'border': 'rgba(255, 255, 255, 0.06)',
    'panel_border': 'rgba(200, 230, 245, 0.08)',
    'narrow_border': 'rgba(200, 230, 245, 0.08)',
    'text': '#D6F0FF',
    'text_muted': '#8FA9B5',
    'button_bg': '#12213A',
    'button_hover': '#3A639E',
    'button_pressed': '#04E38A',
    'button_disabled_bg': '#0A1423',
    'button_disabled_text': 'rgba(214, 240, 255, 0.4)',
    'button_text': '#1AA178',
    'button_hover_text': '#FFFFFF',
    'button_pressed_text': '#0A1423',
    'icon_color': '#D6F0FF',
    'hover': 'rgba(58, 99, 158, 0.22)',
    'title': '#FFFFFF',
    'danger': '#4B7ABF',
    'danger_hover': 'rgba(58, 99, 158, 0.18)',
    'field_bg': '#12213A',
    'field_alt_bg': '#12213A',
    'corner_bg': '#12213A',
    'selection_bg': '#035C3E',
    'selection_text': '#D6F0FF',
    'accent': '#04E38A',
    'accent_hover': '#3A639E',
    'accent_pressed': '#2D4E84',
    'scrollbar_handle': '#3A639E',
    'scrollbar_handle_hover': '#04E38A',
    'run_btn_bg': '#12213A',
    'run_btn_color': '#1AA178',
    'run_btn_border': '1px solid rgba(58, 99, 158, 0.6)',
    'run_btn_hover_bg': '#3A639E',
    'run_btn_hover_color': '#FFFFFF',
    'run_btn_hover_border': '1px solid #4B7ABF',
    'run_btn_pressed_bg': '#2D4E84',
}

SYSTEM_THEME = {
    'name': 'system',
    'bg_main': 'palette(window)',
    'bg_panel': 'palette(base)',
    'bg_panel_alt': 'palette(base)',
    'panel_bg': 'palette(base)',
    'narrow_bg': 'palette(button)',
    'border': 'palette(mid)',
    'panel_border': 'palette(mid)',
    'narrow_border': 'palette(mid)',
    'text': 'palette(text)',
    'text_muted': 'palette(mid)',
    'button_bg': 'palette(button)',
    'button_hover': 'palette(mid)',
    'button_pressed': 'palette(dark)',
    'button_disabled_bg': 'palette(window)',
    'button_disabled_text': 'palette(mid)',
    'button_text': '#0B6B52',
    'button_hover_text': '#0B6B52',
    'button_pressed_text': 'palette(text)',
    'icon_color': 'palette(text)',
    'hover': 'palette(midlight)',
    'title': 'palette(text)',
    'danger': '#035C3E',
    'danger_hover': 'rgba(3, 92, 62, 0.16)',
    'field_bg': 'palette(base)',
    'field_alt_bg': 'palette(base)',
    'corner_bg': 'palette(base)',
    'selection_bg': '#035C3E',
    'selection_text': '#FFFFFF',
    'accent': '#035C3E',
    'accent_hover': '#04E38A',
    'accent_pressed': 'palette(dark)',
    'scrollbar_handle': '#035C3E',
    'scrollbar_handle_hover': '#04E38A',
    'run_btn_bg': '#035C3E',
    'run_btn_color': '#FFFFFF',
    'run_btn_border': '1px solid palette(mid)',
    'run_btn_hover_bg': '#04E38A',
    'run_btn_hover_color': '#0F1412',
    'run_btn_hover_border': '1px solid #04E38A',
    'run_btn_pressed_bg': 'palette(dark)',
}


EMERALD_THEME = {
    'name': 'emerald',
    'bg_main': '#0B1211',
    'bg_panel': '#152320',
    'bg_panel_alt': '#101C19',
    'panel_bg': '#152320',
    'narrow_bg': '#101716',
    'border': '#29443B',
    'panel_border': '#243A34',
    'narrow_border': '#243A34',
    'text': '#D4EAE3',
    'text_muted': '#92B5A9',
    'button_bg': '#04D9A0',
    'button_hover': '#36EDBA',
    'button_pressed': '#00B889',
    'button_disabled_bg': '#20332E',
    'button_disabled_text': '#698A7E',
    'button_text': '#08251E',
    'button_hover_text': '#08251E',
    'button_pressed_text': '#061C16',
    'icon_color': '#D4EAE3',
    'hover': 'rgba(4, 217, 160, 0.16)',
    'title': '#E9FFF7',
    'danger': '#FF7777',
    'danger_hover': 'rgba(255, 119, 119, 0.18)',
    'field_bg': '#101C19',
    'field_alt_bg': '#20332E',
    'corner_bg': '#101C19',
    'selection_bg': '#04D9A0',
    'selection_text': '#08251E',
    'accent': '#04D9A0',
    'accent_hover': '#36EDBA',
    'accent_pressed': '#00B889',
    'scrollbar_handle': '#34564A',
    'scrollbar_handle_hover': '#04D9A0',
    'run_btn_bg': '#04D9A0',
    'run_btn_color': '#08251E',
    'run_btn_border': '1px solid #04D9A0',
    'run_btn_hover_bg': '#36EDBA',
    'run_btn_hover_color': '#08251E',
    'run_btn_hover_border': '1px solid #36EDBA',
    'run_btn_pressed_bg': '#00B889',
}


_THEME_MAP = {
    'emerald': EMERALD_THEME,
    'dark': DARK_THEME,
    'light': LIGHT_THEME,
    'creative': CREATIVE_THEME,
    'relax': RELAX_THEME,
    'arctic': ARCTIC_THEME,
    'system': SYSTEM_THEME,
}


class ThemeSelectorLogic:
    @staticmethod
    def get_theme(theme_name: str | None = None) -> dict:
        return _THEME_MAP.get(theme_name or SettingsLogic.get_theme(), SYSTEM_THEME)

    @staticmethod
    def get_stylesheet(theme_name: str | None = None) -> str:
        t = ThemeSelectorLogic.get_theme(theme_name)
        header_text = t['button_text'] if t['name'] == 'emerald' else t['text']
        return f"""
        QWidget {{ color: {t['text']}; font-size: 11px; }}
        QWidget#main_widget, QMainWindow {{ background-color: {t['bg_main']}; }}
        QDialog {{ background-color: {t['bg_main']}; color: {t['text']}; }}
        QFrame#leftPanel, QFrame#rightPanel {{ background: {t['panel_bg']}; border: 1px solid {t['panel_border']}; border-radius: 14px; }}
        QFrame#narrowPanel {{ background: {t['narrow_bg']}; border: 1px solid {t['narrow_border']}; border-radius: 14px; }}
        QFrame#glassPanel {{ background: {t['panel_bg']}; border: 1px solid {t['panel_border']}; border-radius: 12px; }}
        QFrame#startupPanel {{ background: {t['panel_bg']}; border-radius: 18px; border: 1px solid {t['panel_border']}; }}
        QLabel {{ color: {t['text']}; }}
        QLabel[secondary='true'] {{ color: {t['text_muted']}; }}
        QLabel#dropArea {{ background: transparent; color: {t['text_muted']}; font-size: 18px; border: none; border-radius: 10px; padding: 15px; }}
        QLabel#cornerLogo {{ min-width: 150px; min-height: 150px; padding: 0; background-color: {t['corner_bg']}; border: 1px solid {t['border']}; border-radius: 12px; }}
        QLabel#fileCountLabel {{ background-color: {t['corner_bg']}; color: {t['text']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 4px 8px; }}
        QLabel#startupTitle {{ color: {t['title']}; font-size: 34px; font-weight: 700; letter-spacing: 1px; }}
        QLabel#startupStatus {{ color: {t['text_muted']}; font-size: 15px; }}
        QPushButton {{ background-color: {t['button_bg']}; color: {t['button_text']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 8px 12px; }}
        QPushButton:hover {{ background-color: {t['button_hover']}; border: 1px solid {t['accent']}; color: {t['button_hover_text']}; }}
        QPushButton:pressed {{ background-color: {t['button_pressed']}; color: {t['button_pressed_text']}; }}
        QPushButton:disabled {{ background-color: {t['button_disabled_bg']}; color: {t['button_disabled_text']}; border: 1px solid {t['panel_border']}; }}
        QPushButton#runButton {{ background-color: {t['run_btn_bg']}; color: {t['run_btn_color']}; border: {t['run_btn_border']}; font-weight: bold; }}
        QPushButton#runButton:hover {{ background-color: {t['run_btn_hover_bg']}; color: {t['run_btn_hover_color']}; border: {t['run_btn_hover_border']}; }}
        QPushButton#runButton:pressed {{ background-color: {t['run_btn_pressed_bg']}; }}
        QPushButton#iconButton {{ background-color: transparent; border: none; color: {t['icon_color']}; font-size: 24px; border-radius: 10px; padding: 0; }}
        QPushButton#iconButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
        QPushButton#iconButton[danger='true'] {{ color: {t['danger']}; }}
        QPushButton#iconButton[danger='true']:hover {{ background-color: {t['danger_hover']}; color: {t['danger']}; }}
        QToolButton {{ background-color: transparent; border: none; border-radius: 4px; color: {t['icon_color']}; padding: 4px; }}
        QToolButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
        QToolButton:pressed {{ background-color: {t['accent']}; color: {t['selection_text']}; }}
        QComboBox, QLineEdit {{ background-color: {t['field_bg']}; color: {t['text']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 4px 6px; }}
        QComboBox::drop-down {{ border: none; }}
        QComboBox#openSourceSelector {{
            background-color: {t['field_alt_bg']}; color: {t['text']};
            border: 1px solid {t['border']}; border-radius: 8px;
            padding: 8px 25px 8px 9px; font-size: 11px; font-weight: bold;
        }}
        QComboBox#openSourceSelector:hover, QComboBox#openSourceSelector:on {{
            border: 1px solid {t['accent']};
        }}
        QComboBox#openSourceSelector::drop-down {{ width: 23px; border: none; }}
        QComboBox#openSourceSelector QAbstractItemView {{
            background-color: {t['field_alt_bg']}; color: {t['text']};
            border: 1px solid {t['border']}; border-radius: 4px; outline: none;
            selection-background-color: {t['selection_bg']};
            selection-color: {t['selection_text']};
        }}
        QComboBox#openSourceSelector QAbstractItemView::item {{
            min-height: 34px; padding: 5px 8px;
        }}
        QComboBox#openSourceSelector QAbstractItemView::item:hover,
        QComboBox#openSourceSelector QAbstractItemView::item:selected,
        QComboBox#openSourceSelector QAbstractItemView::item:selected:hover {{
            background-color: {t['selection_bg']}; color: {t['selection_text']};
        }}
        QMenu {{
            background-color: {t['field_alt_bg']}; color: {t['text']};
            border: 1px solid {t['border']}; padding: 3px;
        }}
        QMenu::item {{ padding: 7px 14px; }}
        QMenu::item:selected {{ background-color: {t['selection_bg']}; color: {t['selection_text']}; }}

        QComboBox QAbstractItemView, QListWidget, QListView, QTreeView, QTableView, QTableWidget {{
            background-color: {t['field_alt_bg']};
            color: {t['text']};
            border: 1px solid {t['border']};
            outline: none;
            selection-background-color: {t['selection_bg']};
            selection-color: {t['selection_text']};
            border-radius: 6px;
        }}
        QListWidget::item:hover, QListView::item:hover, QTreeView::item:hover, QTableView::item:hover, QTableWidget::item:hover {{ background-color: {t['button_hover']}; color: {t['button_hover_text']}; }}
        QListWidget::item:selected, QListView::item:selected, QTreeView::item:selected, QTableView::item:selected, QTableWidget::item:selected,
        QListWidget::item:selected:hover, QListView::item:selected:hover, QTreeView::item:selected:hover, QTableView::item:selected:hover, QTableWidget::item:selected:hover {{
            background-color: {t['selection_bg']}; color: {t['selection_text']};
        }}
        QHeaderView::section {{ background-color: {t['button_bg']}; color: {header_text}; border: none; border-right: 1px solid {t['border']}; border-bottom: 1px solid {t['border']}; padding: 4px; }}
        QScrollBar:vertical {{ background: {t['field_alt_bg']}; width: 12px; margin: 2px; border: 1px solid {t['border']}; border-radius: 6px; }}
        QScrollBar::handle:vertical {{ background: {t['scrollbar_handle']}; min-height: 24px; border-radius: 6px; }}
        QScrollBar::handle:vertical:hover {{ background: {t['scrollbar_handle_hover']}; }}
        QScrollBar:horizontal {{ background: {t['field_alt_bg']}; height: 12px; margin: 2px; border: 1px solid {t['border']}; border-radius: 6px; }}
        QScrollBar::handle:horizontal {{ background: {t['scrollbar_handle']}; min-width: 24px; border-radius: 6px; }}
        QScrollBar::handle:horizontal:hover {{ background: {t['scrollbar_handle_hover']}; }}
        QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; border: none; }}
        QProgressBar {{ background-color: {t['field_bg']}; border: 1px solid {t['border']}; border-radius: 6px; text-align: center; color: {t['text']}; }}
        QProgressBar::chunk {{ background-color: {t['accent']}; border-radius: 5px; }}
        QSlider::groove:horizontal {{ height: 6px; background: {t['field_bg']}; border-radius: 3px; }}
        QSlider::handle:horizontal {{ background: {t['accent']}; width: 16px; margin: -5px 0; border-radius: 8px; }}
        QSlider::sub-page:horizontal {{ background: {t['button_hover']}; border-radius: 3px; }}
        QSlider::add-page:horizontal {{ background: {t['field_bg']}; border-radius: 3px; }}
        """

    @staticmethod
    def apply(app):
        app.setStyleSheet(ThemeSelectorLogic.get_stylesheet())
