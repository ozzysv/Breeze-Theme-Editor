"""Non-GUI regressions. Run python test_samples.py from the editor folder."""
from pathlib import Path
import tempfile
from breeze_theme_editor import (DEFAULT, EXAMPLE, FIELDS, GROUPS, Preview,
                                 load_ini, save_ini, new_model, ThemeError)
from localization import CATALOG

def main():
    active,themes,settings=new_model()
    assert len(themes)==5 and len(DEFAULT)==42 and set(DEFAULT)==set(EXAMPLE)
    for lang,d in CATALOG.items():
        assert all(k in d for k in GROUPS),lang
        for group,key,label,_ in FIELDS:
            assert group in d and (label in d or label.startswith('CAL ')),label
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/'themes.ini'
        save_ini(path,active,themes,settings)
        assert load_ini(path)==new_model()
        path.write_text('# Breeze themes v1\n[settings]\nactive=Old\n[Old]\ntext=#aabbcc\n',encoding='utf-8')
        a,t,s=load_ini(path)
        assert a=='Old' and t[a]['text']=='#AABBCC'
        save_ini(path,a,t,s)
        assert load_ini(path)[1][a]['cal_next_bg']==DEFAULT['cal_next_bg']
        path.write_bytes(b'X'*65537)
        try:load_ini(path)
        except ThemeError:pass
        else:raise AssertionError('size')
    names=[name for variants in GROUPS.values() for _,name in variants]
    assert len(names)==len(set(names))
    for theme in themes.values():
        for name in names:
            image=Preview(name,theme)
            assert len(image.data)==480*320*3
    for key,name in EXAMPLE.items():
        opts=dict(cal=key[4:].upper() if key in ['cal_pwr','cal_ok','cal_off','cal_int'] else 'Auto',low=key=='battery_low',bands={0})
        base=Preview(name,DEFAULT,**opts)
        value='0' if key=='overlay_opacity' else '#39005F'
        changed=Preview(name,DEFAULT|{key:value},**opts)
        assert changed.data!=base.data,(name,key)
    assert Preview('plot-q',DEFAULT).roles(40,100)
    assert Preview('bands',DEFAULT,bands={0}).roles(19,54)[0]=='band_selected_bg'
    assert Preview('cable-calibration-mid',DEFAULT).roles(20,122)[0]=='cal_next_bg'
    print(f'PASS: {len(themes)} themes, {len(GROUPS)} layouts, {len(names)} states, {len(DEFAULT)} live parameters.')
if __name__=='__main__':main()
