"""Linked full views and labeled enlargements of credited photographs.

Both renderers locate one normalized rectangle in the full frame. The second
view is a viewport on the same image, preserving aspect ratio and the master.
"""
from html import escape


def _geometry(figure, size):
    detail = figure['detail']
    left, top, right, bottom = detail['crop']
    if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise ValueError('Invalid locator bounds for ' + str(figure['path']))
    if not detail['label'].strip() or not detail['alt'].strip():
        raise ValueError('A study detail needs a label and a visual description')
    w, h = right - left, bottom - top
    # The source measurement is a fraction of the full image width.
    scale = detail.get('scale')
    if scale and not (0 < scale['fraction'] < w and scale['label'].strip()):
        raise ValueError('A detail scale must fit within its viewport')
    return left, top, w, h, size[1] / size[0]


def detail_html(figure, cls, size, body):
    d = figure['detail']
    x, y, w, h, aspect = _geometry(figure, size)
    src = escape(figure['web_path'])
    box = f'left:{x:.6%};top:{y:.6%};width:{w:.6%};height:{h:.6%}'
    zoom = f'left:{-x/w:.6%};top:{-y/h:.6%};width:{1/w:.6%}'
    ruler = ''
    if scale := d.get('scale'):
        ruler = (f'<span class="field-ruler" style="width:{scale["fraction"]/w:.6%}">'
                 f'<span>{escape(scale["label"])}</span></span>')
    prompt = f'<div class="field-prompt">{escape(d["prompt"])}</div>' if d.get('prompt') else ''
    return f'''<figure class="{cls} field-plate">
{prompt}
<div class="field-images">
<a class="figure-enlarge" href="{src}" title="Open the full photograph">
<img src="{src}" alt="{escape(figure["alt"])}" loading="lazy">
<span aria-hidden="true" style="{box}"></span></a>
<div class="field-detail">
<div class="field-label"><strong>Detail · {escape(d["label"])}</strong>{ruler}</div>
<div class="field-viewport" style="aspect-ratio:{w/(aspect*h):.6f}">
<img src="{src}" alt="{escape(d["alt"])}" loading="lazy" style="{zoom}"></div></div>
</div>
<figcaption>{body(figure["caption"])}</figcaption>
<a class="diagram-link" href="{src}">Enlarge image</a></figure>'''


def detail_tex(figure, path, width, size, tx):
    d = figure['detail']
    x, y, w, h, aspect = _geometry(figure, size)
    # Each panel has equal full and detail widths. Paired plates share one
    # line, while a single plate uses the line for its two adjacent views.
    paired = figure.get('paired_print')
    panel = 184 if paired else 251
    full_h = panel * aspect
    zx, zy = (0, full_h) if paired else (panel + 12, 0)
    strip = 16
    bottom = zy + strip + full_h * h / w
    label_y = zy + strip / 2
    overall_width = zx + panel
    ruler = ''
    if scale := d.get('scale'):
        length = panel * scale['fraction'] / w
        x2 = overall_width - 6
        x1 = x2 - length
        ruler = rf'''
\draw[white,line width=.9pt] ({x1},{label_y-3}) -- ({x1},{label_y+3})
  ({x1},{label_y}) -- ({x2},{label_y}) ({x2},{label_y-3}) -- ({x2},{label_y+3});
\node[fill=Ink] at ({(x1+x2)/2},{label_y}) {{{tx(scale["label"])}}};'''
    if paired:
        start = r'\begin{minipage}[t]{' + width + r'}\vspace{0pt}'
    else:
        start = r'\begin{minipage}{\linewidth}'
    if d.get('prompt'):
        start += r'{\raggedright\sffamily\small\bfseries ' + tx(d['prompt']) + r'\par\smallskip}'
    return start + rf'''\centering
\begin{{tikzpicture}}[x=1pt,y=-1pt,outer sep=0pt]
\path[use as bounding box] (0,0) rectangle ({overall_width},{max(bottom,full_h)});
\begin{{pgfinterruptboundingbox}}
\node[inner sep=0pt,anchor=north west] at (0,0) {{\includegraphics[width={panel}pt]{{{path.as_posix()}}}}};
\draw[Navy,line width=.8pt,double=white,double distance=1pt] ({x*panel},{y*full_h}) rectangle ({(x+w)*panel},{(y+h)*full_h});
\begin{{scope}}
\clip ({zx},{zy+strip}) rectangle ({overall_width},{bottom});
\node[inner sep=0pt,anchor=north west] at ({zx-x*panel/w},{zy+strip-y*full_h/w})
  {{\includegraphics[width={panel/w}pt]{{{path.as_posix()}}}}};
\end{{scope}}
\begin{{scope}}[every node/.style={{font=\sffamily\fontsize{{9}}{{11}}\selectfont\bfseries,text=white}}]
\fill[Ink] ({zx},{zy}) rectangle ({overall_width},{zy+strip});
\node[anchor=west] at ({zx+3},{label_y}) {{Detail · {tx(d["label"])}}};
{ruler}
\end{{scope}}
\end{{pgfinterruptboundingbox}}
\end{{tikzpicture}}\par
\raggedright\captiontext{{{tx(figure["caption"])}}}
\end{{minipage}}
'''
