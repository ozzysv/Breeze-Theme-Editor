#!/usr/bin/env python3
"""Breeze Theme Editor — offline desktop palette editor, Python 3 / Tkinter."""
import argparse
import configparser
import copy
from samples import GROUPS, EXAMPLE
from preview import Preview, NO_CAL, NO_BAT, ROLES
import os
from pathlib import Path
import re
import tempfile
import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, messagebox, simpledialog


from localization import LANGUAGES, translate, preference_path, load_language, save_language

VERSION = '0.3.1'
HEADER = '# Breeze themes v1'
# Firmware schema: Breeze 0.9.0-0066.
FIELDS = [
 ('Інтерфейс','background','Фон екрана','#0C131D'),
 ('Інтерфейс','menu_background','Фон меню','#0D131B'),
 ('Інтерфейс','header','Панель заголовка','#1C2633'),
 ('Інтерфейс','button','Звичайна кнопка','#1C2B3A'),
 ('Інтерфейс','button_action','Кнопка дії / Back','#245C89'),
 ('Інтерфейс','button_selected','Фокус кнопки','#26587C'),
 ('Інтерфейс','border','Рамки кнопок','#354658'),
 ('Інтерфейс','accent','Акцент / фокус','#7BC6FF'),
 ('Інтерфейс','text','Основний текст','#F0F5F9'),
 ('Інтерфейс','text_secondary','Допоміжний текст','#9FB4C7'),
 ('Інтерфейс','active','Активний елемент','#64DCA3'),
 ('Інтерфейс','rule','Роздільники','#435769'),
 ('Графіки','graph_background','Фон графіка','#101B25'),
 ('Графіки','graph_grid','Сітка графіка','#435769'),
 ('Графіки','trace_1','Перша крива','#F8D348'),
 ('Графіки','trace_2','Друга крива','#00D9FF'),
 ('Графіки','trace_memory','Memory Trace','#D36BEF'),
 ('Графіки','marker_manual','Ручний маркер','#F8D348'),
 ('Графіки','marker_auto','Автоматичний маркер','#F0F5F9'),
 ('Графіки','band_fill','Заливка діапазону','#28483D'),
 ('Графіки','band_text','Назва діапазону','#7CE4A6'),
 ('Графіки','limit_line','Лінія SWR Limit','#6B9B8E'),
 ('Графіки','advice_background','Фон підказки','#333021'),
 ('Графіки','overlay_opacity','Затемнення інформації, %','70'),
 ('Діапазони','band_selected_bg','Вибраний — фон','#20583C'),
 ('Діапазони','band_selected_text','Вибраний — текст','#A6F5C4'),
 ('Діапазони','band_unselected_bg','Невибраний — фон','#303840'),
 ('Діапазони','band_unselected_text','Невибраний — текст','#E0E5EA'),
 ('Діапазони','scan_background','Рядок сканування','#204B70'),
 ('Діапазони','selection','Вибраний рядок Multi Band','#FFFF00'),
 ('Індикація','cal_next_bg','Наступний крок — фон','#504518'),
 ('Індикація','cal_next_text','Наступний крок — текст','#FFE477'),
 ('Індикація','cal_ok','CAL OK','#00FF00'),
 ('Індикація','cal_int','CAL INT','#FFFF00'),
 ('Індикація','cal_pwr','CAL PWR','#FFA500'),
 ('Індикація','cal_off','CAL OFF','#FF0000'),
 ('Індикація','swr_good','КСХ: добрий','#00FF00'),
 ('Індикація','swr_mid','КСХ: середній','#FFFF00'),
 ('Індикація','swr_bad','КСХ: поганий','#FF2020'),
 ('Індикація','swr_segments','Заповнений сегмент КСХ','#00FF00'),
 ('Індикація','battery_good','Батарея: нормальна','#7CE4A6'),
 ('Індикація','battery_low','Батарея: низький заряд','#FF3C37'),
]
DEFAULT = {k:v for _,k,_,v in FIELDS}
LABELS = {k:l for _,k,l,_ in FIELDS}
# Complete, editable palettes, not a firmware binary or a final tested colour standard.
OVERRIDES = {
 'Night': dict(cal_next_bg='#39220F',cal_next_text='#FFD074',background='#000000',menu_background='#000000',header='#160404',button='#260B0B',button_action='#481712',button_selected='#60251D',border='#60251D',accent='#FF6A55',text='#FF9A85',text_secondary='#B65C4D',active='#8CB99B',rule='#3D1815',graph_background='#100404',graph_grid='#3D1815',trace_1='#FF6347',trace_2='#E8A76B',trace_memory='#C06C98',marker_manual='#FF6347',marker_auto='#FF9A85',band_fill='#29130D',band_text='#D3987A',limit_line='#A36147',advice_background='#32160D',band_selected_bg='#163322',band_selected_text='#8CB99B',band_unselected_bg='#292526',band_unselected_text='#B4A6A3',scan_background='#481712',selection='#FF9A85',cal_ok='#7DBB82',cal_int='#D9AD51',cal_pwr='#E38A42',cal_off='#EA4940',swr_good='#7DBB82',swr_mid='#D9AD51',swr_bad='#EA4940',swr_segments='#7DBB82',battery_good='#7DBB82',battery_low='#EA4940'),
 'Day': dict(cal_next_bg='#FFE394',cal_next_text='#513600',background='#FFFFFF',menu_background='#FFFFFF',header='#E7EBF0',button='#E7EBF0',button_action='#D4E1F7',button_selected='#BDCEE9',border='#8595A5',accent='#1446B8',text='#17212B',text_secondary='#526171',active='#087C32',rule='#AAB6C2',graph_background='#F7F9FC',graph_grid='#C7CED8',trace_1='#153EB0',trace_2='#007F80',trace_memory='#A024A8',marker_manual='#153EB0',marker_auto='#17212B',band_fill='#D9EDE0',band_text='#14603C',limit_line='#467B5B',advice_background='#F4E4BB',band_selected_bg='#C4E8D0',band_selected_text='#164A2B',band_unselected_bg='#E3E5E8',band_unselected_text='#36414B',scan_background='#C9DDF5',selection='#1446B8',cal_ok='#087C32',cal_int='#946B00',cal_pwr='#B85000',cal_off='#B40000',swr_good='#087C32',swr_mid='#946B00',swr_bad='#B40000',swr_segments='#087C32',battery_good='#087C32',battery_low='#B40000'),
 'Phosphor': dict(cal_next_bg='#394414',cal_next_text='#ECFF70',background='#020A04',menu_background='#020A04',header='#0A1F0F',button='#0A1F0F',button_action='#123A20',button_selected='#164B2C',border='#1F5A30',accent='#33FF66',text='#B8FFC8',text_secondary='#58C874',active='#33FF66',rule='#194A27',graph_background='#041109',graph_grid='#194A27',trace_1='#33FF66',trace_2='#C5FF66',trace_memory='#69BCA2',marker_manual='#33FF66',marker_auto='#B8FFC8',band_fill='#10341D',band_text='#83E8A2',limit_line='#418E60',advice_background='#233A13',band_selected_bg='#164B2C',band_selected_text='#B8FFC8',band_unselected_bg='#252B28',band_unselected_text='#C1CAC4',scan_background='#123A20',selection='#C5FF66',cal_ok='#33FF66',cal_int='#DFFF55',cal_pwr='#FFAA44',cal_off='#FF4545',swr_good='#33FF66',swr_mid='#DFFF55',swr_bad='#FF4545',swr_segments='#33FF66',battery_good='#58E884',battery_low='#FF4545'),
 'Amber': dict(cal_next_bg='#55330C',cal_next_text='#FFCF62',background='#080B10',menu_background='#080B10',header='#141A24',button='#141A24',button_action='#3D3020',button_selected='#5B4224',border='#56606C',accent='#FF9E1B',text='#E8E8E8',text_secondary='#A0A8B4',active='#A4E8B5',rule='#303A45',graph_background='#0C1017',graph_grid='#303A45',trace_1='#FF9E1B',trace_2='#4DA3FF',trace_memory='#D36BEF',marker_manual='#FF9E1B',marker_auto='#E8E8E8',band_fill='#27362A',band_text='#A4E8B5',limit_line='#739B7F',advice_background='#3D3020',band_selected_bg='#214631',band_selected_text='#A4E8B5',band_unselected_bg='#30343B',band_unselected_text='#E0E2E5',scan_background='#3D3020',selection='#FFB347'),
}

def new_model():
    return 'Breeze', {'Breeze':DEFAULT.copy(), **{n:DEFAULT|p for n,p in OVERRIDES.items()}}, {}

class ThemeError(ValueError):
    def __init__(self, message, **values):
        self.key, self.values = message, values
        super().__init__(translate('uk', message, **values))


def validate(key,value):
    value=str(value).strip()
    if key=='overlay_opacity':
        if not re.fullmatch(r'[0-9]{1,3}',value) or not 0<=int(value)<=100: raise ThemeError('Затемнення: ціле число від 0 до 100.')
        return str(int(value))
    if not re.fullmatch(r'#[0-9A-Fa-f]{6}',value): raise ThemeError('{key}: потрібний формат #RRGGBB.', key=key)
    return value.upper()

def valid_name(name):
    return bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _-]{0,22}',name)) and name.lower()!='settings' and name.upper()!='DEFAULT'

def load_ini(path):
    data=Path(path).read_bytes()
    if len(data)>65536 or b'\0' in data or any(len(row)>127 for row in data.split(b'\n')):
        raise ThemeError('Перевищено обмеження H4')
    raw=data.decode('utf-8-sig')
    if raw.splitlines()[:1]!=[HEADER]: raise ThemeError('Очікується перший рядок {header}. Несумісний файл не змінено.', header=HEADER)
    cfg=configparser.ConfigParser(interpolation=None,inline_comment_prefixes=None,strict=True, delimiters=('=',))
    cfg.optionxform=str
    cfg.read_string(raw)
    if cfg.defaults(): raise ThemeError('Секція DEFAULT не підтримується.')
    section=next((k for k in cfg.sections() if k.lower()=='settings'),None)
    if not section: raise ThemeError('Відсутня секція [settings].')
    settings={('active' if k.lower()=='active' else k):v for k,v in cfg[section].items()}
    active=settings.pop('active','Breeze')
    themes={}
    for name in cfg.sections():
        if name==section: continue
        if not valid_name(name): raise ThemeError('Некоректна назва теми: {name}', name=name)
        if name.casefold() in [n.casefold() for n in themes]: raise ThemeError('Назви тем мають бути унікальні.')
        themes[name]={}
        for key,value in cfg[name].items():
            k=key.lower() if key.lower() in DEFAULT else key
            themes[name][k]=validate(k,value) if k in DEFAULT else value
    if not themes: raise ThemeError('У файлі немає тем.')
    active=next((k for k in themes if k.lower()==active.lower()),active)
    if active not in themes:
        if 'Breeze' not in themes: themes['Breeze']=DEFAULT.copy()
        active='Breeze'
    return active,themes,settings

def save_ini(path,active,themes,settings):
    if active not in themes: raise ThemeError('Активна тема відсутня.')
    cfg=configparser.ConfigParser(interpolation=None); cfg.optionxform=str
    cfg['settings']={'active':active,**settings}
    for name,values in themes.items():
        if not valid_name(name): raise ThemeError('Некоректна назва теми.')
        cfg[name]={k:validate(k,v) if k in DEFAULT else v for k,v in (DEFAULT|values).items()}
    path=Path(path); tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',newline='\n',dir=path.parent,prefix='.themes-',suffix='.tmp',delete=False) as f:
            tmp=Path(f.name); f.write(HEADER+'\n\n'); cfg.write(f,space_around_delimiters=False); f.flush(); os.fsync(f.fileno())
        load_ini(tmp); os.replace(tmp,path)
    finally:
        if tmp is not None and tmp.exists(): tmp.unlink()

def rgb565(c):
    r,g,b=(int(c[i:i+2],16) for i in (1,3,5)); r>>=3;g>>=2;b>>=3
    return f'#{(r<<3|r>>2):02X}{(g<<2|g>>4):02X}{(b<<3|b>>2):02X}'

SCREENS=[(name,'0.9.0-0066') for name in GROUPS]
assert [k for k in DEFAULT if k!='overlay_opacity']==ROLES

class Editor:
    def __init__(self,root,path=None,preferences=None):
        self.root=root; self.preferences=Path(preferences) if preferences is not None else preference_path(); self.language=load_language(self.preferences); self.active,self.themes,self.settings=new_model(); self.path=None; self.dirty=False
        root.title('Breeze Theme Editor')
        root.minsize(960,640)
        root.geometry(f'{min(1350,root.winfo_screenwidth()-32)}x{min(840,root.winfo_screenheight()-90)}')
        self.theme=tk.StringVar(value='Breeze');self.screen=tk.StringVar(value=SCREENS[0][0]);self.status=tk.StringVar();self.active_label=tk.StringVar();self.key=tk.StringVar();self.value=tk.StringVar();self.selected_key=None;self.quant=tk.BooleanVar(value=True)
        self.cal=tk.StringVar(value='Auto');self.low=tk.BooleanVar();self.variants={'Antenna Tune':1,'Calibration steps':1};self.bandset={3,5,6};self.editmode=tk.StringVar(value='Colors');self.filter=tk.StringVar();self.zoom=tk.StringVar(value='Fit')
        self.build();self.refresh();root.protocol('WM_DELETE_WINDOW',self.close)
        for seq,fn in [('<Control-o>',self.open),('<Control-s>',self.save),('<Control-Shift-S>',self.save_as),('<Control-n>',self.new)]:root.bind(seq,lambda e,f=fn:f())
        if path:self.open_path(path)
    def tr(self,message,**values):
        return translate(self.language,message,**values)
    def error_text(self,error):
        return self.tr(error.key,**error.values) if isinstance(error,ThemeError) else str(error)
    def localized_combo(self,parent,var,values,width,side='left',fill=False):
        w=ttk.Combobox(parent,values=[self.tr(v) for v in values],state='readonly',width=width)
        w.current(values.index(var.get()))
        w.pack(side=side,padx=(3,6),fill='x' if fill else 'none',expand=fill)
        def changed(event):
            var.set(values[w.current()]);self.render()
        w.bind('<<ComboboxSelected>>',changed)
        # Also update displayed values when code sets an internal state.
        token=var.trace_add('write',lambda *_:w.current(values.index(var.get())) if var.get() in values else None)
        w.bind('<Destroy>',lambda e:var.trace_remove('write',token))
        return w
    def change_language(self,code):
        if code==self.language:return
        try:save_language(self.preferences,code)
        except OSError as e:
            messagebox.showwarning(self.tr('Помилка збереження мови'),str(e),parent=self.root)
        # Rebuild widgets only; retain palette edits, path, active theme and preview state.
        self.language=code
        if self.pending:self.root.after_cancel(self.pending)
        self.filter.trace_remove('write',self.filter_trace)
        pending=self.value.get()
        for widget in self.root.winfo_children():widget.destroy()
        self.build();self.refresh()
        if self.selected_key:self.value.set(pending)
    def build(self):
        root=self.root
        bar=ttk.Frame(root,padding=(10,8));bar.pack(fill='x')
        ttk.Label(bar,text='Breeze Theme Editor',font=('Segoe UI',17,'bold')).pack(side='left',padx=(0,18))
        for text,fn in [(self.tr('Новий'),self.new),(self.tr('Відкрити…'),self.open),(self.tr('Зберегти'),self.save),(self.tr('Зберегти як…'),self.save_as)]:ttk.Button(bar,text=text,command=fn).pack(side='left',padx=3)
        language_bar=ttk.Frame(root,padding=(10,0,10,6));language_bar.pack(fill='x')
        ttk.Label(language_bar,text=self.tr('Мова')+' / Language').pack(side='left',padx=(0,6))
        lang=ttk.Combobox(language_bar,values=list(LANGUAGES.values()),state='readonly',width=22)
        lang.current(list(LANGUAGES).index(self.language));lang.pack(side='left')
        lang.bind('<<ComboboxSelected>>',lambda e:self.change_language(list(LANGUAGES)[lang.current()]))
        ttk.Label(language_bar,textvariable=self.active_label).pack(side='right')
        body=ttk.Panedwindow(root,orient='horizontal');body.pack(fill='both',expand=True,padx=10,pady=(0,5))
        left=ttk.Frame(body,padding=(4,4));right=ttk.Frame(body,padding=(8,4));body.add(left,weight=0);body.add(right,weight=1)
        tr=ttk.Frame(left);tr.pack(fill='x');ttk.Label(tr,text=self.tr('Редагована тема')).pack(side='left');self.theme_combo=ttk.Combobox(tr,textvariable=self.theme,state='readonly',width=19);self.theme_combo.pack(side='right',fill='x',expand=True,padx=(8,0));self.theme_combo.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        row=ttk.Frame(left);row.pack(fill='x',pady=6)
        for text,fn in [(self.tr('Копія'),self.duplicate),(self.tr('Назва'),self.rename),(self.tr('Видалити'),self.delete_theme)]:ttk.Button(row,text=text,command=fn,width=0).pack(side='left',padx=2)
        ttk.Button(left,text=self.tr('Зробити активною на SD'),command=self.set_active).pack(fill='x',pady=(0,8))
        sr=ttk.Frame(left);sr.pack(fill='x');ttk.Label(sr,text=self.tr('Пошук')).pack(side='left');ttk.Entry(sr,textvariable=self.filter).pack(side='left',fill='x',expand=True,padx=(8,0));self.filter_trace=self.filter.trace_add('write',lambda *_:self.populate())
        treeframe=ttk.Frame(left);treeframe.pack(fill='both',expand=True,pady=6)
        self.tree=ttk.Treeview(treeframe,columns=('value',),show='tree headings',selectmode='browse',height=6);self.tree.heading('#0',text=self.tr('Колір / параметр'));self.tree.heading('value',text=self.tr('Значення'));self.tree.column('#0',width=243,minwidth=170);self.tree.column('value',width=86,minwidth=65,anchor='center');scroll=ttk.Scrollbar(treeframe,orient='vertical',command=self.tree.yview);self.tree.configure(yscrollcommand=scroll.set);self.tree.pack(side='left',fill='both',expand=True);scroll.pack(side='right',fill='y');self.tree.bind('<<TreeviewSelect>>',self.tree_select);self.tree.bind('<Double-1>',lambda e:self.pick())
        edit=ttk.LabelFrame(left,text=self.tr('Редагування параметра'),padding=8);edit.pack(fill='x');ttk.Label(edit,textvariable=self.key,wraplength=310).pack(anchor='w');r=ttk.Frame(edit);r.pack(fill='x',pady=5);self.swatch=tk.Label(r,width=4,relief='solid',bd=1);self.swatch.pack(side='left');self.swatch.bind('<Button-1>',lambda e:self.pick());ent=ttk.Entry(r,textvariable=self.value,width=14);ent.pack(side='left',padx=6);ent.bind('<Return>',lambda e:self.apply_value());ttk.Button(r,text='OK',width=5,command=self.apply_value).pack(side='left');ttk.Button(r,text=self.tr('Палітра…'),command=self.pick).pack(side='left',padx=4);ttk.Button(edit,text=self.tr('Скинути параметр до Breeze Default'),command=self.reset_field).pack(fill='x');ttk.Button(edit,text=self.tr('Відновити всю тему до початкової'),command=self.reset_theme).pack(fill='x',pady=(5,0))
        ttk.Button(edit,text=self.tr('Показати на екрані'),command=self.show_example).pack(fill='x',pady=(4,0))
        top=ttk.Frame(right);top.pack(fill='x');ttk.Label(top,text=self.tr('Екран H4')).pack(side='left')
        ttk.Button(top,text='‹',width=3,command=lambda:self.step_screen(-1)).pack(side='left',padx=(8,0))
        self.localized_combo(top,self.screen,list(GROUPS),27,fill=True)
        ttk.Button(top,text='›',width=3,command=lambda:self.step_screen(1)).pack(side='left')
        ttk.Checkbutton(top,text='RGB565',variable=self.quant,command=self.render).pack(side='left',padx=6)
        self.localized_combo(top,self.zoom,['Fit','1x','1.5x','2x'],9,side='right')
        self.desc=ttk.Label(right);self.desc.pack(anchor='w',pady=(5,2));self.canvas=tk.Canvas(right,bg='#30353C',highlightthickness=0);self.canvas.pack(fill='both',expand=True,pady=(2,6));self.canvas.bind('<Button-1>',self.canvas_click);self.canvas.bind('<Double-1>',self.canvas_double);self.canvas.bind('<Button-3>',self.canvas_menu)
        opts=ttk.LabelFrame(right,text=self.tr('Стан екрана (демонстраційні дані)'),padding=6);opts.pack(fill='x');r=ttk.Frame(opts);r.pack(fill='x');
        self.variant=ttk.Combobox(r,state='readonly',width=20)
        self.variant.pack(side='left',padx=(0,12))
        self.variant.bind('<<ComboboxSelected>>',self.choose_variant)
        ttk.Label(r,text='CAL').pack(side='left')
        self.calbox=self.localized_combo(r,self.cal,['Auto','OK','INT','PWR','OFF'],7)
        self.battery=ttk.Checkbutton(r,text=self.tr('Батарея 8%'),variable=self.low,command=self.render)
        self.battery.pack(side='left',padx=5)
        self.bandswitch=ttk.Checkbutton(r,text=self.tr('Перемикати Bands'),variable=self.editmode,onvalue='Bands',offvalue='Colors')
        self.bandswitch.pack(side='left')
        row=ttk.Frame(opts);row.pack(fill='x',pady=(6,0))
        ttk.Label(row,text=self.tr('Подвійний клік — палітра; ПКМ — ролі')).pack(side='left')
        self.hover=tk.StringVar()
        ttk.Label(row,textvariable=self.hover).pack(side='right')
        self.canvas.bind('<Motion>',self.hover_role)
        self.canvas.bind('<Leave>',lambda _:self.hover.set(''))
        self.canvas.bind('<Configure>',self.schedule_render)
        self.pending=None
        ttk.Label(root,textvariable=self.status,relief='sunken',anchor='w',padding=(8,4)).pack(fill='x',side='bottom')
    def mark(self):self.dirty=True;self.update_status()
    def update_status(self):
        self.active_label.set(self.tr('Активна: {name}',name=self.active)); self.status.set(('● '+self.tr('Незбережені зміни')+'   |   ' if self.dirty else '')+(str(self.path) if self.path else self.tr('Новий themes.ini'))+'   |   '+self.tr('Тем: {count}',count=len(self.themes)));self.root.title('Breeze Theme Editor '+VERSION+(' *' if self.dirty else ''))
    def palette(self):return DEFAULT|self.themes[self.theme.get()]
    def refresh(self):
        self.theme_combo['values']=list(self.themes)
        self.populate()
        if self.selected_key:self.show_field(self.selected_key)
        self.render()
        self.update_status()
    def populate(self):
        if not hasattr(self,'tree'):return
        self.tree.delete(*self.tree.get_children());p=self.palette();q=self.filter.get().casefold();groups=set()
        self.chips={}
        for group,key,label,_ in FIELDS:
            if q and q not in (group+' '+self.tr(group)+' '+key+' '+label+' '+self.tr(label)+' '+p[key]).casefold():continue
            if group not in groups:self.tree.insert('','end',iid='group:'+group,text=self.tr(group),open=True);groups.add(group)
            chip=tk.PhotoImage(master=self.tree,width=14,height=14)
            chip.put(p[key] if key!='overlay_opacity' else '#808080',to=(0,0,14,14))
            self.chips[key]=chip
            self.tree.insert('group:'+group,'end',iid=key,image=chip,text=self.tr(label),values=(p[key],))
        if self.selected_key and self.tree.exists(self.selected_key):self.tree.selection_set(self.selected_key);self.tree.see(self.selected_key);self.show_field(self.selected_key)
    def show_field(self,k):
        self.selected_key=k;v=self.palette()[k];self.key.set(self.tr(LABELS[k])+'  ['+k+']');self.value.set(v);self.swatch.configure(bg=v if k!='overlay_opacity' else '#808080')
    def tree_select(self,e=None):
        s=self.tree.selection()
        if s and s[0] in DEFAULT:self.show_field(s[0])
    def select_key(self,k):
        if k not in DEFAULT:return
        if not self.tree.exists(k):self.filter.set('')
        self.tree.selection_set(k);self.tree.see(k);self.show_field(k)
    def apply_value(self):
        if not self.selected_key:return
        try:v=validate(self.selected_key,self.value.get())
        except ValueError as e:messagebox.showerror(self.tr('Некоректне значення'),self.error_text(e));return
        self.themes[self.theme.get()][self.selected_key]=v;self.mark();self.populate();self.render()
    def pick(self):
        if not self.selected_key:return
        if self.selected_key=='overlay_opacity':
            v=simpledialog.askinteger(self.tr('Затемнення'),'0–100 %',initialvalue=int(self.palette()[self.selected_key]),minvalue=0,maxvalue=100,parent=self.root)
            if v is not None:self.value.set(str(v));self.apply_value()
            return
        _,v=colorchooser.askcolor(self.palette()[self.selected_key],title=self.tr(LABELS[self.selected_key]),parent=self.root)
        if v:self.value.set(v.upper());self.apply_value()
    def reset_field(self):
        if self.selected_key:self.value.set(DEFAULT[self.selected_key]);self.apply_value()
    def reset_theme(self):
        name=self.theme.get()
        if messagebox.askyesno(self.tr('Відновити'),self.tr('Відновити кольори {name}?',name=name)):
            self.themes[name].update(DEFAULT|OVERRIDES.get(name,{}));self.mark();self.refresh()
    def show_example(self):
        key=self.selected_key
        if key not in EXAMPLE:return
        target=EXAMPLE[key]
        for screen,variants in GROUPS.items():
            for i,(_,name) in enumerate(variants):
                if name!=target:continue
                if key.startswith('cal_') and key[4:].upper() in ('OK','INT','PWR','OFF'):
                    self.cal.set(key[4:].upper())
                if key.startswith('battery_'):self.low.set(key=='battery_low')
                if name=='bands':
                    if key.startswith('band_unselected'):self.bandset.discard(0)
                    else:self.bandset.add(0)
                self.variants[screen]=i
                self.screen.set(screen)
                self.render()
                return
    def schedule_render(self,event):
        if self.pending:self.root.after_cancel(self.pending)
        self.pending=self.root.after(65,self.render)
    def step_screen(self,delta):
        names=list(GROUPS)
        self.screen.set(names[(names.index(self.screen.get())+delta)%len(names)])
        self.render()
    def choose_variant(self,event):
        i=self.variant.current()
        if i>=0:
            self.variants[self.screen.get()]=i
            self.render()
    def render(self):
        if not hasattr(self,'canvas'):return
        if self.pending:
            self.root.after_cancel(self.pending)
            self.pending=None
        screen=self.screen.get()
        options=GROUPS[screen]
        idx=self.variants.get(screen,0)
        name=options[idx][1]
        self.variant.configure(values=[self.tr(label) if label else '—' for label,_ in options],
                               state='readonly' if len(options)>1 else 'disabled')
        self.variant.current(idx)
        self.calbox.configure(state='disabled' if name in NO_CAL else 'readonly')
        self.battery.configure(state='disabled' if name in NO_BAT else 'normal')
        self.bandswitch.configure(state='normal' if name=='bands' else 'disabled')
        self.hover.set('')
        self.desc.configure(text=f'Breeze 0.9.0-0066    ·    NanoVNA-H4    ·    480 × 320    ·    {list(GROUPS).index(screen)+1} / {len(GROUPS)}')
        self.preview=Preview(name,self.palette(),self.quant.get(),self.cal.get(),self.low.get(),self.bandset)
        self.preview.draw(self.canvas,self.zoom.get())
    def canvas_roles(self,e):
        if not hasattr(self,'preview'):return []
        return self.preview.roles(*self.preview.point(e.x,e.y))
    def hover_role(self,e):
        roles=self.canvas_roles(e)
        self.hover.set((roles[0]+'   '+self.palette()[roles[0]]) if roles else '')
    def toggling(self):
        return self.editmode.get()=='Bands' and self.screen.get()=='Select bands'
    def canvas_click(self,e):
        if self.toggling():
            x,y=self.preview.point(e.x,e.y)
            col,dx=divmod(x-7,157);row,dy=divmod(y-41,70)
            if 0<=col<3 and 0<=row<4 and dx<152 and dy<64:
                if row<3:self.bandset.symmetric_difference_update({row*3+col})
                elif col==2:self.bandset.clear()
                self.render()
            return
        keys=self.canvas_roles(e)
        if keys:self.select_key(keys[0])
    def canvas_double(self,e):
        if self.toggling():return
        keys=self.canvas_roles(e)
        if keys:self.select_key(keys[0]);self.pick()
    def canvas_menu(self,e):
        keys=self.canvas_roles(e);m=tk.Menu(self.root,tearoff=False)
        for k in keys:m.add_command(label=self.tr(LABELS[k])+' — '+self.palette()[k],command=lambda k=k:self.select_key(k))
        if keys:m.tk_popup(e.x_root,e.y_root)
    def set_active(self):
        if self.active!=self.theme.get():self.active=self.theme.get();self.mark()
    def ask_name(self,title,initial=''):
        name=simpledialog.askstring(title,self.tr('Назва (1–23 латинські літери, цифри, пробіл, _ або -):'),initialvalue=initial,parent=self.root)
        if name is None:return None
        name=name.strip()
        if not valid_name(name) or name.casefold() in [n.casefold() for n in self.themes]:messagebox.showerror(self.tr('Назва'),self.tr('Некоректна або вже існує.'));return None
        return name
    def duplicate(self):
        n=self.ask_name(self.tr('Копіювати тему'),self.theme.get()+' copy')
        if n:self.themes[n]=copy.deepcopy(self.palette()|self.themes[self.theme.get()]);self.theme.set(n);self.mark();self.refresh()
    def rename(self):
        old=self.theme.get();n=self.ask_name(self.tr('Перейменувати тему'),old)
        if n:
            self.themes={n if k==old else k:v for k,v in self.themes.items()};self.theme.set(n)
            if self.active==old:self.active=n
            self.mark();self.refresh()
    def delete_theme(self):
        if len(self.themes)<=1:messagebox.showinfo(self.tr('Теми'),self.tr('Потрібна хоча б одна тема.'));return
        name=self.theme.get()
        if messagebox.askyesno(self.tr('Видалити'),self.tr('Видалити тему {name}?',name=name)):
            del self.themes[name];fallback='Breeze' if 'Breeze' in self.themes else next(iter(self.themes));self.theme.set(fallback)
            if self.active==name:self.active=fallback
            self.mark();self.refresh()
    def confirm(self):
        if not self.dirty:return True
        answer=messagebox.askyesnocancel(self.tr('Незбережені зміни'),self.tr('Зберегти зміни?'))
        return False if answer is None else self.save() if answer else True
    def new(self):
        if not self.confirm():return
        self.active,self.themes,self.settings=new_model();self.theme.set('Breeze');self.path=None;self.dirty=False;self.refresh()
    def open(self):
        if not self.confirm():return
        p=filedialog.askopenfilename(title=self.tr('Відкрити…'),parent=self.root,filetypes=[('INI','*.ini'),(self.tr('Усі файли'),'*.*')]);
        if p:self.open_path(p)
    def open_path(self,p):
        try:active,themes,settings=load_ini(p)
        except (OSError,ValueError,configparser.Error) as e:messagebox.showerror(self.tr('Помилка читання'),self.error_text(e));return False
        self.active,self.themes,self.settings=active,themes,settings;self.path=Path(p);self.dirty=False;self.theme.set(active);self.refresh();return True
    def save(self):
        if not self.path:return self.save_as()
        try:save_ini(self.path,self.active,self.themes,self.settings)
        except (OSError,ValueError,configparser.Error) as e:messagebox.showerror(self.tr('Помилка запису'),self.error_text(e));return False
        self.dirty=False;self.update_status();return True
    def save_as(self):
        p=filedialog.asksaveasfilename(title=self.tr('Зберегти як…'),parent=self.root,initialfile='themes.ini',defaultextension='.ini',filetypes=[('INI','*.ini')]);
        if not p:return False
        old=self.path;self.path=Path(p)
        if self.save():return True
        self.path=old;return False
    def close(self):
        if self.confirm():self.root.destroy()

def self_test():
    active,themes,settings=new_model();assert len(themes)==5 and len(DEFAULT)==42
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'themes.ini';themes['Day']['unknown_future']='value # retained';settings['future_setting']='abc';save_ini(p,'Day',themes,settings);a,t,s=load_ini(p);assert a=='Day' and t==themes and s==settings
        assert rgb565('#FFFFFF')=='#FFFFFF' and rgb565('#000000')=='#000000'
        try:validate('text','#123');raise AssertionError('invalid color accepted')
        except ValueError:pass
        try:validate('overlay_opacity',101);raise AssertionError('invalid opacity accepted')
        except ValueError:pass
    root=tk.Tk();app=Editor(root);root.update_idletasks()
    for name in app.themes:
        app.theme.set(name)
        for screen,_ in SCREENS:
            app.screen.set(screen);app.render();assert app.canvas.find_all()
    app.screen.set('Frequency Response — plot');app.render();app.select_key('trace_1');app.value.set('#123456');app.apply_value();assert app.palette()['trace_1']=='#123456'
    app.set_active();assert app.active==app.theme.get();root.destroy();print('PASS: INI round trip, validation, 5 themes × 28 screens, editing / active theme.')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('file',nargs='?');ap.add_argument('--self-test',action='store_true');ap.add_argument('--export-defaults',metavar='FILE');args=ap.parse_args()
    if args.export_defaults:save_ini(args.export_defaults,*new_model())
    elif args.self_test:self_test()
    else:
        root=tk.Tk();Editor(root,args.file);root.mainloop()
