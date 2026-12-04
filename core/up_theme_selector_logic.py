from core.up_settings_logic import SettingsLogic


DARK_THEME = {
    'name': 'dark',
    'bg_main': '#101319',
    'bg_panel': '#1B2029',
    'bg_panel_alt': '#141923',
    'panel_bg': '#1B2029',
    'narrow_bg': '#101319',
    'border': '#384454',
    'panel_border': '#384454',
    'narrow_border': '#384454',
    'text': '#E3E9F0',
    'text_muted': '#A6B3C4',
    'button_bg': '#303D50',
    'button_hover': '#42546D',
    'button_pressed': '#536983',
    'button_disabled_bg': '#242D39',
    'button_disabled_text': '#A6B3C4',
    'button_text': '#B6CDEE',
    'button_hover_text': '#DCEAFF',
    'button_pressed_text': '#FFFFFF',
    'icon_color': '#8A9BB1',
    'hover': 'rgba(143, 175, 224, 0.18)',
    'title': '#E3E9F0',
    'danger': '#E38C91',
    'danger_hover': 'rgba(227, 140, 145, 0.18)',
    'field_bg': '#141923',
    'field_alt_bg': '#242D39',
    'corner_bg': '#141923',
    'selection_bg': '#8FAFE0',
    'selection_text': '#142032',
    'accent': '#8FAFE0',
    'accent_hover': '#B1C9EC',
    'accent_pressed': '#536983',
    'scrollbar_handle': '#384454',
    'scrollbar_handle_hover': '#8FAFE0',
    'run_btn_bg': '#303D50',
    'run_btn_color': '#B6CDEE',
    'run_btn_border': '1px solid #384454',
    'run_btn_hover_bg': '#42546D',
    'run_btn_hover_color': '#DCEAFF',
    'run_btn_hover_border': '1px solid #8FAFE0',
    'run_btn_pressed_bg': '#536983',
}

LIGHT_THEME = {
    'name': 'light',
    'bg_main': '#E8E3D9',
    'bg_panel': '#FBF8F1',
    'bg_panel_alt': '#F2EEE5',
    'panel_bg': '#FBF8F1',
    'narrow_bg': '#E8E3D9',
    'border': '#C7BBA8',
    'panel_border': '#C7BBA8',
    'narrow_border': '#C7BBA8',
    'text': '#342E27',
    'text_muted': '#706357',
    'button_bg': '#B17D45',
    'button_hover': '#C49157',
    'button_pressed': '#B07B48',
    'button_disabled_bg': '#FFFFFF',
    'button_disabled_text': '#706357',
    'button_text': '#21190F',
    'button_hover_text': '#21190F',
    'button_pressed_text': '#10151A',
    'icon_color': '#726554',
    'hover': 'rgba(174, 120, 65, 0.18)',
    'title': '#342E27',
    'danger': '#A63839',
    'danger_hover': 'rgba(166, 56, 57, 0.18)',
    'field_bg': '#F2EEE5',
    'field_alt_bg': '#FFFFFF',
    'corner_bg': '#F2EEE5',
    'selection_bg': '#AE7841',
    'selection_text': '#241A10',
    'accent': '#AE7841',
    'accent_hover': '#C58E51',
    'accent_pressed': '#B07B48',
    'scrollbar_handle': '#C7BBA8',
    'scrollbar_handle_hover': '#AE7841',
    'run_btn_bg': '#B17D45',
    'run_btn_color': '#21190F',
    'run_btn_border': '1px solid #C7BBA8',
    'run_btn_hover_bg': '#C49157',
    'run_btn_hover_color': '#21190F',
    'run_btn_hover_border': '1px solid #AE7841',
    'run_btn_pressed_bg': '#B07B48',
}

CREATIVE_THEME = {
    'name': 'creative',
    'bg_main': '#211522',
    'bg_panel': '#302033',
    'bg_panel_alt': '#281B2B',
    'panel_bg': '#302033',
    'narrow_bg': '#211522',
    'border': '#64465F',
    'panel_border': '#64465F',
    'narrow_border': '#64465F',
    'text': '#F5E9F1',
    'text_muted': '#C7AFC5',
    'button_bg': '#E3A06C',
    'button_hover': '#F2B78B',
    'button_pressed': '#C88659',
    'button_disabled_bg': '#3C2940',
    'button_disabled_text': '#C7AFC5',
    'button_text': '#2F1723',
    'button_hover_text': '#2F1723',
    'button_pressed_text': '#2F1723',
    'icon_color': '#C1A0BD',
    'hover': 'rgba(217, 140, 176, 0.18)',
    'title': '#F5E9F1',
    'danger': '#F18B90',
    'danger_hover': 'rgba(241, 139, 144, 0.18)',
    'field_bg': '#281B2B',
    'field_alt_bg': '#3C2940',
    'corner_bg': '#281B2B',
    'selection_bg': '#D98CB0',
    'selection_text': '#2D1427',
    'accent': '#D98CB0',
    'accent_hover': '#E7ACCA',
    'accent_pressed': '#C88659',
    'scrollbar_handle': '#64465F',
    'scrollbar_handle_hover': '#D98CB0',
    'run_btn_bg': '#E3A06C',
    'run_btn_color': '#2F1723',
    'run_btn_border': '1px solid #64465F',
    'run_btn_hover_bg': '#F2B78B',
    'run_btn_hover_color': '#2F1723',
    'run_btn_hover_border': '1px solid #D98CB0',
    'run_btn_pressed_bg': '#C88659',
}

RELAX_THEME = {
    'name': 'relax',
    'bg_main': '#D8E0D3',
    'bg_panel': '#F0F3E9',
    'bg_panel_alt': '#E4EBDD',
    'panel_bg': '#F0F3E9',
    'narrow_bg': '#D8E0D3',
    'border': '#A5B49C',
    'panel_border': '#A5B49C',
    'narrow_border': '#A5B49C',
    'text': '#2B4035',
    'text_muted': '#566B58',
    'button_bg': '#9DBA92',
    'button_hover': '#B0C7A5',
    'button_pressed': '#88A67D',
    'button_disabled_bg': '#F9FAF5',
    'button_disabled_text': '#566B58',
    'button_text': '#20382A',
    'button_hover_text': '#20382A',
    'button_pressed_text': '#20382A',
    'icon_color': '#526C56',
    'hover': 'rgba(140, 174, 132, 0.18)',
    'title': '#2B4035',
    'danger': '#A3473A',
    'danger_hover': 'rgba(163, 71, 58, 0.18)',
    'field_bg': '#E4EBDD',
    'field_alt_bg': '#F9FAF5',
    'corner_bg': '#E4EBDD',
    'selection_bg': '#8CAE84',
    'selection_text': '#20382A',
    'accent': '#8CAE84',
    'accent_hover': '#B5C9AB',
    'accent_pressed': '#88A67D',
    'scrollbar_handle': '#A5B49C',
    'scrollbar_handle_hover': '#8CAE84',
    'run_btn_bg': '#9DBA92',
    'run_btn_color': '#20382A',
    'run_btn_border': '1px solid #A5B49C',
    'run_btn_hover_bg': '#B0C7A5',
    'run_btn_hover_color': '#20382A',
    'run_btn_hover_border': '1px solid #8CAE84',
    'run_btn_pressed_bg': '#88A67D',
}

ARCTIC_THEME = {
    'name': 'arctic',
    'bg_main': '#0D1928',
    'bg_panel': '#182A3D',
    'bg_panel_alt': '#122133',
    'panel_bg': '#182A3D',
    'narrow_bg': '#0D1928',
    'border': '#3D5872',
    'panel_border': '#3D5872',
    'narrow_border': '#3D5872',
    'text': '#E2F2FF',
    'text_muted': '#A6C3D9',
    'button_bg': '#79B5DD',
    'button_hover': '#A0D4F1',
    'button_pressed': '#5D9FC8',
    'button_disabled_bg': '#20364D',
    'button_disabled_text': '#A6C3D9',
    'button_text': '#102639',
    'button_hover_text': '#102639',
    'button_pressed_text': '#102639',
    'icon_color': '#9FBFD6',
    'hover': 'rgba(134, 198, 239, 0.18)',
    'title': '#E2F2FF',
    'danger': '#F097A4',
    'danger_hover': 'rgba(240, 151, 164, 0.18)',
    'field_bg': '#122133',
    'field_alt_bg': '#20364D',
    'corner_bg': '#122133',
    'selection_bg': '#86C6EF',
    'selection_text': '#102639',
    'accent': '#86C6EF',
    'accent_hover': '#B3DEFA',
    'accent_pressed': '#5D9FC8',
    'scrollbar_handle': '#3D5872',
    'scrollbar_handle_hover': '#86C6EF',
    'run_btn_bg': '#79B5DD',
    'run_btn_color': '#102639',
    'run_btn_border': '1px solid #3D5872',
    'run_btn_hover_bg': '#A0D4F1',
    'run_btn_hover_color': '#102639',
    'run_btn_hover_border': '1px solid #86C6EF',
    'run_btn_pressed_bg': '#5D9FC8',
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
    'button_hover': 'palette(highlight)',
    'button_pressed': 'palette(highlight)',
    'button_disabled_bg': 'palette(window)',
    'button_disabled_text': 'palette(mid)',
    'button_text': 'palette(button-text)',
    'button_hover_text': 'palette(highlighted-text)',
    'button_pressed_text': 'palette(highlighted-text)',
    'icon_color': 'palette(text)',
    'hover': 'palette(midlight)',
    'title': 'palette(text)',
    'danger': '#035C3E',
    'danger_hover': 'rgba(3, 92, 62, 0.16)',
    'field_bg': 'palette(base)',
    'field_alt_bg': 'palette(base)',
    'corner_bg': 'palette(base)',
    'selection_bg': 'palette(highlight)',
    'selection_text': 'palette(highlighted-text)',
    'accent': 'palette(highlight)',
    'accent_hover': 'palette(highlight)',
    'accent_pressed': 'palette(highlight)',
    'scrollbar_handle': 'palette(mid)',
    'scrollbar_handle_hover': 'palette(highlight)',
    'run_btn_bg': 'palette(button)',
    'run_btn_color': 'palette(button-text)',
    'run_btn_border': '1px solid palette(mid)',
    'run_btn_hover_bg': 'palette(highlight)',
    'run_btn_hover_color': 'palette(highlighted-text)',
    'run_btn_hover_border': '1px solid palette(highlight)',
    'run_btn_pressed_bg': 'palette(highlight)',
}


EMERALD_THEME = {
    'name': 'emerald',
    'bg_main': '#0B1211',
    'bg_panel': '#152320',
    'bg_panel_alt': '#101C19',
    'panel_bg': '#152320',
    'narrow_bg': '#0B1211',
    'border': '#355248',
    'panel_border': '#355248',
    'narrow_border': '#355248',
    'text': '#D4EAE3',
    'text_muted': '#9BBDB1',
    'button_bg': '#49BE9E',
    'button_hover': '#72D4B8',
    'button_pressed': '#36A78B',
    'button_disabled_bg': '#20332E',
    'button_disabled_text': '#9BBDB1',
    'button_text': '#09251E',
    'button_hover_text': '#09251E',
    'button_pressed_text': '#09251E',
    'icon_color': '#A0BEB4',
    'hover': 'rgba(80, 201, 166, 0.18)',
    'title': '#D4EAE3',
    'danger': '#F58D96',
    'danger_hover': 'rgba(245, 141, 150, 0.18)',
    'field_bg': '#101C19',
    'field_alt_bg': '#20332E',
    'corner_bg': '#101C19',
    'selection_bg': '#50C9A6',
    'selection_text': '#09251E',
    'accent': '#50C9A6',
    'accent_hover': '#80DEC3',
    'accent_pressed': '#36A78B',
    'scrollbar_handle': '#355248',
    'scrollbar_handle_hover': '#50C9A6',
    'run_btn_bg': '#49BE9E',
    'run_btn_color': '#09251E',
    'run_btn_border': '1px solid #355248',
    'run_btn_hover_bg': '#72D4B8',
    'run_btn_hover_color': '#09251E',
    'run_btn_hover_border': '1px solid #50C9A6',
    'run_btn_pressed_bg': '#36A78B',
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
        header_text = t['button_text']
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
        QPushButton#runButton:pressed {{ background-color: {t['run_btn_pressed_bg']}; color: {t['button_pressed_text']}; }}
        QPushButton#runButton[batchState="running"] {{ background-color: #923A45; color: #FFFFFF; border: 1px solid #D76D7B; }}
        QPushButton#runButton[batchState="running"]:hover {{ background-color: #AA4653; color: #FFFFFF; border: 1px solid #F7A4AE; }}
        QPushButton#runButton[batchState="running"]:pressed {{ background-color: #73313B; color: #FFFFFF; }}
        QPushButton#runButton[batchState="stopping"]:disabled {{ background-color: #5B4C35; color: #FFE0AF; border: 1px solid #A88A55; }}
        QPushButton#iconButton {{ background-color: transparent; border: none; color: {t['icon_color']}; font-size: 24px; border-radius: 10px; padding: 0; }}
        QPushButton#iconButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
        QPushButton#iconButton[danger='true'] {{ color: {t['danger']}; }}
        QPushButton#iconButton[danger='true']:hover {{ background-color: {t['danger_hover']}; color: {t['danger']}; }}
        QToolButton {{ background-color: transparent; border: none; border-radius: 4px; color: {t['icon_color']}; padding: 4px; }}
        QToolButton:hover {{ background-color: {t['hover']}; color: {t['title']}; }}
        QToolButton:pressed {{ background-color: {t['selection_bg']}; color: {t['selection_text']}; }}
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
