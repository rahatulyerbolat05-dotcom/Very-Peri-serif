import sys,os,subprocess,html
S='work/'
def page(rows,out,width=1860,scale=1):
    fonts={};css='';b=''
    for path,text,size,label in rows:
        if path not in fonts:
            fonts[path]=f'F{len(fonts)}';css+=f'@font-face{{font-family:{fonts[path]};src:url(file://{path}?{os.path.getmtime(path)})}}'
        b+=f'<div class=r><div class=n>{html.escape(label)}</div><div style="font-family:{fonts[path]};font-size:{size}px;line-height:1.22">{text}</div></div>'
    h=out[:-4]+'.html';open(h,'w').write(f'<!doctype html><meta charset=utf-8><style>{css}body{{margin:0;padding:10px 24px;width:{width-48}px;background:#fff;color:#111}}.n{{font:13px sans-serif;color:#777}}</style>{b}')
    r=subprocess.run(['node',S+'vp/shot.cjs',h,out,str(scale)],capture_output=True,text=True);print((r.stdout+r.stderr)[-200:].strip())
