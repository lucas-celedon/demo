"""Arma los sitios: reemplaza {{svg:...}} y {{fuentes:...}} en fuente/*.html y escribe <sitio>/index.html.
Uso: python3 fuente/construir.py <carpeta node_modules/@fontsource>"""
import base64, math, pathlib, random, re, sys
AQUI = pathlib.Path(__file__).parent
FUENTES = pathlib.Path(sys.argv[1])
f = lambda n: f"{n:.1f}".rstrip("0").rstrip(".")

def fuente(spec):
    out = []
    for s in spec.split(","):
        pkg, peso, *est = s.strip().split(":")
        est = est[0] if est else "normal"
        b = base64.b64encode((FUENTES / pkg / "files" / f"{pkg}-latin-{peso}-{est}.woff2").read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{pkg}';font-weight:{peso};font-style:{est};font-display:swap;src:url(data:font/woff2;base64,{b}) format('woff2')}}")
    return "<style>" + "".join(out) + "</style>"

# ---------- Piscis: constelación vista desde el hemisferio sur (norte abajo, este a la derecha)
E = dict(g=(23.286,3.28),k=(23.449,1.26),l=(23.701,1.78),i=(23.666,5.63),t=(23.466,6.38),b=(23.338,5.38),
 w=(23.988,6.86),d=(24.811,7.59),e=(25.049,7.89),z=(25.229,7.58),m=(25.503,6.14),n=(25.690,5.49),x=(25.893,3.19),
 a=(26.034,2.76),o=(25.757,9.16),h=(25.525,15.35),r=(25.437,19.17),f=(25.229,24.58),u=(25.324,27.26),v=(25.194,30.09))
def piscis():
    R = random.Random(7)
    P = {k: (90+(ra-23.286)*15*17.5, 70+dec*17) for k, (ra, dec) in E.items()}
    s = ['<svg class="cielo" viewBox="0 0 900 640" role="img" aria-label="La constelación de Piscis como se ve desde el sur: dos peces unidos por un cordón">']
    s.append('<g fill="currentColor">' + "".join(f'<circle cx="{f(R.uniform(0,900))}" cy="{f(R.uniform(0,640))}" r="{f(R.uniform(.5,1.5))}" opacity="{f(R.uniform(.2,.7))}"/>' for _ in range(170)) + '</g>')
    pez = "M0 0C38-46 118-52 172-6C190-22 206-32 226-36C214-12 214 12 226 36C206 32 190 22 172 6C118 52 38 46 0 0Z"
    s.append(f'<g class="pez agua" transform="translate(290 178) rotate(188) scale(1.12)"><path d="{pez}"/></g>')
    s.append(f'<g class="pez fuego" transform="translate(560 622) rotate(-70) scale(1.12)"><path d="{pez}"/></g>')
    def lin(ks, c): return f'<polyline class="{c}" points="' + " ".join(f"{f(P[k][0])},{f(P[k][1])}" for k in ks) + '"/>'
    s += [lin("gklitbg","hilo"), lin("iwdezmnxa","hilo"), lin("aohrfuvf","hilo brasa")]
    for k,(x,y) in P.items():
        c = "nudo" if k=="a" else "brasa" if k in "ohrfuv" else ""
        s.append(f'<circle class="astro {c}" cx="{f(x)}" cy="{f(y)}" r="{9 if k=="a" else 5.5 if k in "hgw" else 4}"/>')
    return "".join(s)+"</svg>"

# ---------- Ku: treinta anillos de un tronco
def anillos():
    R = random.Random(30); ph=[R.uniform(0,6.28) for _ in range(5)]
    s=['<svg class="tronco" viewBox="-500 -500 1000 1000" role="img" aria-label="Corte de un tronco con treinta anillos">']
    def aro(r, k):
        pts=[]
        for j in range(72):
            t=j/72*math.tau
            q=r*(1+.05*math.sin(2*t+ph[0])+.035*math.sin(3*t+ph[1]+k*.03)+.018*math.sin(5*t+ph[2]+k*.06)+.008*math.sin(9*t+ph[3]+k*.2))
            pts.append((q*math.cos(t)-r*.03, q*math.sin(t)))
        n=len(pts); d=f"M{f((pts[-1][0]+pts[0][0])/2)} {f((pts[-1][1]+pts[0][1])/2)}"
        for j in range(n):
            a,b=pts[j],pts[(j+1)%n]; d+=f"Q{f(a[0])} {f(a[1])} {f((a[0]+b[0])/2)} {f((a[1]+b[1])/2)}"
        return d+"Z"
    s.append(f'<path class="corteza" d="{aro(468,31)}"/><path class="albura" d="{aro(440,30)}"/><path class="duramen" d="{aro(330,22)}"/>')
    r=8
    for k in range(1,31):
        r+= R.uniform(9,18) if k<30 else 8
        s.append(f'<path class="anillo" style="stroke-width:{f(R.uniform(1.2,4.6))}" d="{aro(min(r,436),k)}"/>')
    for a,l in ((.5,300),(2.3,380),(4.4,250)):
        x,y=math.cos(a),math.sin(a); s.append(f'<path class="grieta" d="M{f(x*30)} {f(y*30)}L{f(x*l-y*5)} {f(y*l+x*5)}L{f(x*l*.6+y*5)} {f(y*l*.6-x*5)}Z"/>')
    return "".join(s)+"</svg>"

# ---------- Yoan: moscas dibujadas fibra por fibra
def mosca(tipo, pal=None, den=1.0):
    R = random.Random({"seca":3,"ninfa":11,"streamer":5}[tipo]); o=[]; pal=pal or {}
    N=lambda n: range(max(4,int(n*den)))
    G=1 if den==1 else 1.7  # fibras más gruesas cuando hay menos
    def fib(x,y,x2,y2,c,w,op=.9,cv=0):
        mx,my=(x+x2)/2,(y+y2)/2; dx,dy=x2-x,y2-y
        o.append(f'<path d="M{f(x)} {f(y)}Q{f(mx-dy*cv)} {f(my+dx*cv)} {f(x2)} {f(y2)}" stroke="{c}" stroke-width="{f(w*G)}" opacity="{f(op)}"/>')
    def cuerpo(x1,x2,h1,h2,cols,n):
        for _ in N(n):
            t=R.random(); x=x1+(x2-x1)*t; h=h1+(h2-h1)*t; y=140+R.uniform(-h,h)
            fib(x,y,x+R.uniform(-13,5),y+R.uniform(-4,4),R.choice(cols),R.uniform(1.4,3),.95,.2)
    anz='<path d="M428 140H170C104 140 100 232 168 232C194 232 206 214 209 196M209 196L198 209M428 140a9 9 0 1 1 18 0a9 9 0 1 1-18 0" fill="none" stroke="#39424a" stroke-width="5" stroke-linecap="round"/>'
    if tipo=="seca":
        for _ in N(26): fib(176,138,R.uniform(62,86),R.uniform(104,150),R.choice(["#8a5a2b","#a9743c","#6b421d"]),1.5,.9,.05)
        cuerpo(176,335,7,14,pal.get("cuerpo",["#7d7a4e","#96905c","#5f5c38"]),420)
        for k in range(8): x=192+k*18; fib(x,140-9-k*.6,x+7,140+9+k*.6,"#d9b45b",2,1,.1)
        for s in (0,1):
            for _ in N(46): fib(350,132,R.uniform(318,372)+s*26,R.uniform(18,46),R.choice(pal.get("ala",["#c9c3b4","#a39c8c","#7c766a"])),1.7,.75,.06)
        for _ in N(190):
            a=R.uniform(0,math.tau); r=R.uniform(58,88); x=362+R.uniform(-20,22)
            fib(x,140,x+math.cos(a)*r*.34,140+math.sin(a)*r,R.choice(pal.get("collar",["#a55a24","#c47434","#7b3d14"])),1.2,.8,.04)
    elif tipo=="ninfa":
        for _ in N(14): fib(176,140,R.uniform(98,122),R.uniform(118,160),"#5a3a1e",1.8,.95,.08)
        cuerpo(176,300,7,17,pal.get("cuerpo",["#5d4326","#7a5a34","#3f2c18"]),460)
        for k in range(8): x=190+k*14; fib(x,140-8-k*1.1,x+7,140+8+k*1.1,"#c98f4a",2.6,1,.12)
        cuerpo(296,392,24,24,pal.get("torax",["#4a3a2a","#66503a","#2f241a"]),520)
        for _ in N(34): x=R.uniform(312,380); fib(x,150,x-R.uniform(18,46),R.uniform(184,212),R.choice(["#7a5a34","#4d371f"]),1.6,.85,-.12)
        o.append('<path d="M292 118Q340 92 392 118L386 128Q340 110 298 128Z" fill="#2a2119" stroke="none"/>')
        if not pal.get("sin_bola"): o.append('<circle cx="408" cy="140" r="24" fill="#c7903a" stroke="none"/><path d="M394 130a18 18 0 0 1 17-10" stroke="#f5d999" stroke-width="5"/>')
    else:
        cuerpo(176,396,12,16,pal.get("cuerpo",["#4f6b3c","#6f8d4d","#36502b"]),560)
        for k in range(12): x=188+k*17; fib(x,128,x+8,153,"#d8dde0",2.4,1,.1)
        for _ in N(240):
            x=R.uniform(372,398); fib(x,128,R.uniform(20,200),R.uniform(66,152),R.choice(pal.get("ala",["#1f2d1a","#334a28","#4c6a36","#6f8d4d"])),R.uniform(1.1,2.4),.7,R.uniform(.02,.16))
        for _ in N(26): fib(390,126,R.uniform(10,110),R.uniform(84,140),R.choice(["#e8eef0","#e3a13c"]),1.3,.9,R.uniform(.03,.14))
        for _ in N(70): fib(388,150,R.uniform(300,360),R.uniform(178,214),R.choice(pal.get("barba",["#c2472a","#a13417"])),1.5,.75,-.1)
        o.append('<path d="M392 116L430 131V149L392 164Q386 140 392 116Z" fill="#8f9aa1" stroke="none"/><path d="M396 124L426 135" stroke="#e8eef0" stroke-width="4"/>')
    return f'<svg class="mosca" viewBox="0 0 470 250" aria-hidden="true">{anz}<g fill="none" stroke-linecap="round">{"".join(o)}</g></svg>'

# ---------- Corralón: casa en corte, axonométrica
def casa():
    def p(x,y,z): return f"{f(400+(x-y)*.866)},{f(430+(x+y)*.5-z)}"
    def pol(pts,c,extra=""): return f'<polygon class="{c}" points="{" ".join(p(*q) for q in pts)}"{extra}/>'
    def caja(x,y,z,a,b,h,c): return pol([(x,y,z+h),(x+a,y,z+h),(x+a,y+b,z+h),(x,y+b,z+h)],c+" t")+pol([(x,y+b,z),(x+a,y+b,z),(x+a,y+b,z+h),(x,y+b,z+h)],c+" i")+pol([(x+a,y,z),(x+a,y+b,z),(x+a,y+b,z+h),(x+a,y,z+h)],c+" d")
    W,D,H=320,240,150; g={}
    g["gruesa"]=caja(-20,-20,-34,W+40,D+40,34,"hor")
    lad=""
    for fila in range(10):
        z=fila*15; x=0
        for j in range(9):
            a=0 if j==0 else j*40-(20 if fila%2 else 0); b=min(W,(j+1)*40-(20 if fila%2 else 0))
            if a<W and b>a: lad+=pol([(a,0,z),(b,0,z),(b,0,z+15),(a,0,z+15)],"lad")
    g["tradicional"]=lad+pol([(0,0,H),(W,0,H),(W,-12,H),(0,-12,H)],"lad t")
    st=pol([(0,0,0),(0,D,0),(0,D,H),(0,0,H)],"yeso")
    for k in range(7):
        y=k*40; st+=f'<polyline class="perfil" points="{p(0,min(y,D),0)} {p(0,min(y,D),H)}"/>'
    st+=f'<polyline class="perfil" points="{p(0,0,H)} {p(0,D,H)}"/><polyline class="perfil" points="{p(0,0,2)} {p(0,D,2)}"/>'
    g["seco"]=st
    piso="".join(pol([(i*40,j*40,0),(i*40+40,j*40,0),(i*40+40,j*40+40,0),(i*40,j*40+40,0)],"pisoA" if (i+j)%2 else "pisoB") for i in range(8) for j in range(6))
    g["terminacion"]=piso+caja(210,20,0,56,40,34,"ban")+caja(216,26,34,44,28,2,"agua")
    c=lambda pts,k: f'<polyline class="{k}" points="{" ".join(p(*q) for q in pts)}"/>'
    g["instalaciones"]=c([(290,2,0),(290,2,110),(238,2,110),(238,2,62)],"cano az")+c([(302,2,0),(302,2,128),(120,2,128),(120,2,70)],"cano ro")+c([(4,200,0),(4,200,96),(4,110,96)],"cano am")+caja(100,2,52,42,14,56,"cal")
    rej=c([(20,D+12,0),(20,D+12,84)],"hie")+c([(150,D+12,0),(150,D+12,84)],"hie")+c([(20,D+12,84),(150,D+12,84)],"hie")+c([(20,D+12,12),(150,D+12,12)],"hie")
    rej+="".join(c([(20+k*13,D+12,12),(20+k*13,D+12,96)],"hie f") for k in range(1,10))
    g["hierro"]=rej
    te=""
    for k in range(16):
        a=k*22-16; te+=pol([(a,-20,H+150),(a+22,-20,H+150),(a+22,150,H+82),(a,150,H+82)],"chA" if k%2 else "chB")
    g["techo"]=te
    orden=["gruesa","terminacion","tradicional","seco","instalaciones","hierro","techo"]
    return '<svg class="casa" viewBox="95 5 720 780" aria-hidden="true">'+"".join(f'<g data-r="{k}">{g[k]}</g>' for k in orden)+"</svg>"

SVG={"piscis":piscis,"anillos":anillos,"casa":casa,"seca":lambda:mosca("seca"),"ninfa":lambda:mosca("ninfa"),"streamer":lambda:mosca("streamer")}
CAJA={"adams":("seca",dict(cuerpo=["#7f858a","#9aa0a4","#5f656a"],ala=["#d8d5cc","#8d8a84","#4d4a46"],collar=["#8a4a22","#55595c","#b9b6ae"])),
"caddis":("seca",dict(cuerpo=["#6d7a3c","#8a964f","#4f5a2a"],ala=["#cdb792","#a88f68","#8a734f"],collar=["#b39a73","#8f7750","#d1bd98"])),
"stimulator":("seca",dict(cuerpo=["#e08a24","#f0a53c","#c06c12"],ala=["#e6cf9d","#c9ab71","#a88a52"],collar=["#8a3f16","#b55a22","#5f2a0e"])),
"pheasant":("ninfa",dict(cuerpo=["#8a4a24","#a9622f","#5f2f14"],torax=["#3f5a4a","#54705c","#2a3f34"])),
"pupa":("ninfa",dict(cuerpo=["#6f8f3a","#8cab4c","#4f6a26"],torax=["#4a3a2a","#66503a","#2f241a"])),
"soft":("ninfa",dict(cuerpo=["#c8641e","#de7f30","#9c4810"],torax=["#a89572","#c4b28e","#7d6b4c"],sin_bola=1)),
"woolly":("streamer",dict(cuerpo=["#2b2b30","#3f3f47","#17171a"],ala=["#101013","#232329","#3a3a44","#1a1a1f"],barba=["#2b2b30","#17171a"])),
"zonker":("streamer",dict(cuerpo=["#b9c3c8","#dfe6e9","#8e9aa0"],ala=["#8f7a5a","#b7a27e","#d9cbb0","#6d5a3e"],barba=["#c2472a","#a13417"])),
"matuka":("streamer",dict(cuerpo=["#a08a2c","#bfa63c","#7c6a1c"],ala=["#4f5a22","#6d7a30","#8a8f3e","#39421a"],barba=["#8a4a22","#5f2f14"]))}
for _k,(_t,_p) in CAJA.items(): SVG[_k]=lambda t=_t,p=_p: mosca(t,p,.35)
for src in sorted(AQUI.glob("*.html")):
    t=src.read_text()
    t=re.sub(r"\{\{svg:(\w+)\}\}",lambda m:SVG[m[1]](),t)
    t=re.sub(r"\{\{fuentes:([^}]+)\}\}",lambda m:fuente(m[1]),t)
    assert "{{" not in t, src
    d=AQUI.parent/src.stem; d.mkdir(exist_ok=True); (d/"index.html").write_text(t); print(src.stem, len(t)//1024,"KB")
