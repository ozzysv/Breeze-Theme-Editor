"""One menu entry per layout. Variants select states, not additional screens."""
GROUPS = {
 'Measurements': [('','measurements')],
 'Antenna SWR — menu':[('','profile-swr')],
 'Antenna Tune':[('Good','tune-good'),('Mid','tune'),('Bad','tune-bad')],
 'Multi Band SWR':[('','multi')],
 'Band range':[('','range')],
 'Select bands':[('','bands')],
 'Antenna analysis':[('R / X','rx'),('SWR / X','swr-x'),('Z / Phase','z-phase'),('Smith','smith')],
 'Frequency Response — menu':[('','profile-response')],
 'Frequency Response — plot':[('S21 LogMag','fr3'),('S21 + S11 SWR','fr0'),('S21 + S11 LogMag','fr1'),('S21 + S21 Phase','fr2'),('Memory','memplot'),('BPF','filter'),('LPF','lpf'),('HPF','hpf'),('BSF','bsf')],
 'Scale':[('','scale')],
 'Memory Trace':[('ON','mem'),('OFF','mem-off'),('Empty','mem-empty')],
 'Cable tools':[('','tools')],
 'Cable Analysis':[('Length','cable-analysis'),('VF','cable-vf'),('Details','cable-details')],
 'Cable Loss':[('S11','cable-loss-short'),('S21','cable-loss-s21')],
 'Cable TDR':[('','tdr')],
 'LC Meter':[('L','lc-srf'),('C','lc-pf'),('OPEN','lc-open'),('SHORT','lc-short'),('Reset','lc-reset')],
 'LC Meter · Q(f)':[('Auto','plot-q'),('Full','plot-q-full')],
 'LC Meter · |Z|(f)':[('Auto','plot-z'),('Full','plot-z-full')],
 'Calibration':[('','calibration-source')],
 'Calibration steps':[('Open','cable-calibration-start'),('Load','cable-calibration-mid'),('Done','cable-calibration-ready')],
 'Load calibration':[('','load-calibration')],
 'Settings':[('','settings')],
 'Sweep':[('','global-sweep')],
 'Theme':[('','theme')],
 'Frequency keypad':[('','keyboard')],
 'Reset':[('','reset')],
 'USB connected':[('Serial / CDC','usb'),('Mass Storage','msc')],
 'About':[('','about')],
}
EXTRAS=['bands-all','h-ok','h-int','h-off','h-pwr','h-low']

# The example button takes the user to a screen where this role is visible.
EXAMPLE={}
for _name,_keys in {
 'measurements':'menu_background header button button_selected accent text text_secondary battery_good battery_low',
 'keyboard':'border button_action',
 'plot-z':'marker_manual marker_auto background',
 'multi':'selection scan_background swr_segments rule',
 'fr3':'band_text band_fill graph_grid graph_background',
 'tune-good':'swr_good limit_line advice_background trace_1',
 'tune':'swr_mid','tune-bad':'swr_bad','fr1':'trace_2','memplot':'trace_memory',
 'filter':'overlay_opacity','lc-srf':'active cal_ok cal_int cal_pwr cal_off',
 'bands':'band_selected_bg band_selected_text band_unselected_bg band_unselected_text',
 'cable-calibration-mid':'cal_next_bg cal_next_text'
}.items():
    for _k in _keys.split():EXAMPLE[_k]=_name
