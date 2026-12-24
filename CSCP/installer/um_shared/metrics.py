"""um.vision desktop metric contract v1. Runtime-safe. No GUI or art imports."""
WIDTH, HEIGHT, PAD, GAP, ART_SCALE = 616, 514, 32, 12, 3
FIELD = (PAD,164,418,42)
PATH_BOX = (45,174,392,22)
BROWSE = (462,164,122,42)
BADGE = (360,132,224,22)
STATUS = (PAD,358,552,64)
BRAND = (PAD,446,119,46)
PRIMARY = (410,446,174,46)
SECONDARY = (269,446,129,46)
HEADER_EDGE, FOOTER_EDGE = (115,98), (445,428)
INK, MUTED, BORDER, WHITE = '#141922', '#576171', '#c8cfd8', '#ffffff'
RED, BLUE, FOOTER, BLACK = '#e41c22', '#36a3ca', '#f7f7f7', '#000000'
TONES = {'info':('#f2f5fa','#426186'),'check':('#f2f6f6','#12795b'),
         'error':('#fff1f2','#bd1929'),'warning':('#fff6e8','#a85805')}
STATES = ('idle','hot','down','off','focus')
FACE, TITLE_FACE = 'Exo 2', 'Russo One'
BOLD, REGULAR = 650,400
STATUS_HEADING = (47,10,408,22,15)
STATUS_DETAIL = (47,32,408,22,14)
TITLE = (32,42,32)
SUBTITLE = (33,76,15)
FIELD_LABEL = (32,143,16)
SLANT = 8


def fit_scale(dpi, available_w, available_h):
    """Match the RF client even if the desktop is smaller than the desired size."""
    return min(dpi / 96, max(1, available_w)/WIDTH, max(1, available_h)/HEIGHT)
