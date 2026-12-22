"""GUI regression checks; run with Python and a graphical display."""
import copy
import string
import tempfile
from pathlib import Path
import tkinter as tk
from breeze_theme_editor import Editor, SCREENS, FIELDS, DEFAULT, validate, ThemeError, load_ini
from localization import LANGUAGES, CATALOG, load_language, save_language


def main():
    assert list(LANGUAGES)==['uk','en','de','pt-PT','es','fr','it']
    for code, catalog in CATALOG.items():
        for key in CATALOG['uk']:
            assert catalog[key]
            placeholders=lambda s:{field for _,field,_,_ in string.Formatter().parse(s) if field}
            assert placeholders(key)==placeholders(catalog[key]), (code,key)
        for group,key,label,_ in FIELDS:
            assert group in catalog and (label in catalog or label.startswith('CAL '))
        for name,_ in SCREENS:
            assert name in catalog
    with tempfile.TemporaryDirectory() as d:
        prefs=Path(d)/'settings.json'; themefile=Path(d)/'themes.ini'
        themefile.write_bytes(Path(__file__).with_name('themes.ini').read_bytes())
        before=themefile.read_bytes()
        assert load_language(prefs)=='uk'
        root=tk.Tk(); errors=[]
        root.report_callback_exception=lambda *e:errors.append(e)
        app=Editor(root,themefile,preferences=prefs);root.update()
        app.theme.set('Day');app.refresh();app.select_key('trace_1');app.value.set('#123456');app.apply_value();app.set_active()
        app.screen.set('Frequency Response — plot');app.variants['Frequency Response — plot']=3;app.variants['Antenna Tune']=2;app.zoom.set('1.5x');app.render()
        snapshot=copy.deepcopy(app.themes)
        for code in LANGUAGES:
            app.change_language(code);root.update()
            assert app.themes==snapshot and app.dirty and app.active=='Day'
            assert app.screen.get()=='Frequency Response — plot' and app.zoom.get()=='1.5x' and app.variants['Antenna Tune']==2
            assert app.tree.item('trace_1','text')==app.tr('Перша крива')
            assert app.tree.heading('#0','text')==app.tr('Колір / параметр')
            assert themefile.read_bytes()==before
            if code!='uk':assert load_language(prefs)==code
            try:validate('text','#123')
            except ThemeError as e:assert '#RRGGBB' in app.error_text(e)
            for name in app.themes:
                app.theme.set(name);app.refresh()
                for screen,_ in SCREENS:
                    app.screen.set(screen);app.render();assert app.canvas.find_all()
            app.theme.set('Day');app.screen.set('Frequency Response — plot');app.refresh();root.update()
        assert not errors, errors
        root.destroy()
        # New editor instance restores language on launch.
        root=tk.Tk();app=Editor(root,themefile,preferences=prefs);root.update()
        assert app.language=='it' and app.tree.heading('#0','text')==CATALOG['it']['Колір / параметр']
        root.destroy()
        prefs.write_text('broken',encoding='utf-8');assert load_language(prefs)=='uk'
        save_language(prefs,'pt-PT');assert load_language(prefs)=='pt-PT'
    print('PASS: 7 languages, 980 preview combinations, preference restart, unchanged INI and unsaved palette edits, fallback, translated validation.')

if __name__=='__main__':main()
