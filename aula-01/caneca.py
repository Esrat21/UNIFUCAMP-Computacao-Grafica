"""Caneca da Aula 01: malha de triângulos, rasterização com z-buffer e traçado de raios.
Só usa NumPy. É o código que gerou as figuras dos slides."""
import numpy as np

def normaliza(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ---------- malha ----------
def malha(n=48, m=14, aneis=1):
    """Devolve vértices, triângulos e a peça de cada triângulo (0 fora, 1 dentro, 2 alça)."""
    perfil = [(0,0),(.86,0),(.95,.05),(1,.14),(1,2.12),(.985,2.18),(.95,2.2),(.915,2.18),(.9,2.12),(.9,.2),(.8,.12),(0,.12)]
    lat = [(1, .14+1.98*i/aneis) for i in range(aneis+1)]; den = [(.9, 2.12-1.92*i/aneis) for i in range(aneis+1)]
    perfil = perfil[:3]+lat+perfil[5:8]+den+perfil[10:]; corte = 4+aneis+1
    V, T, P = [], [], []
    k = len(perfil)
    for r, y in perfil:
        for i in range(n):
            a = 2*np.pi*i/n
            V.append((r*np.cos(a), y, r*np.sin(a)))
    for j in range(k-1):
        for i in range(n):
            a, b = j*n+i, j*n+(i+1) % n
            c, d = a+n, b+n
            p = 0 if j < corte else 1
            if perfil[j][0] > 0: T.append((a, c, b)); P.append(p)
            if perfil[j+1][0] > 0: T.append((b, c, d)); P.append(p)
    base = len(V); arco = max(6, n//3)
    for i in range(arco+1):
        t = -np.pi*.60 + 1.2*np.pi*i/arco
        cx, cy = 1.0+.62*np.cos(t)*.98, 1.12+.66*np.sin(t)
        for j in range(m):
            s = 2*np.pi*j/m
            V.append((cx+.13*np.cos(s)*np.cos(t), cy+.13*np.cos(s)*np.sin(t), .17*np.sin(s)))
    for i in range(arco):
        for j in range(m):
            a, b = base+i*m+j, base+i*m+(j+1) % m
            T += [(a, a+m, b), (b, a+m, b+m)]; P += [2, 2]
    return np.array(V, float), np.array(T), np.array(P)

# ---------- câmera ----------
class Camera:
    def __init__(s, olho, alvo, w, h, zoom=2.0, desl=(0, 0)):
        s.o = np.array(olho, float); f = normaliza(np.array(alvo, float)-s.o)
        r = normaliza(np.cross(f, (0, 1, 0))); u = np.cross(r, f)
        s.R = np.stack([r, u, f]); s.w, s.h, s.zoom, s.desl = w, h, zoom, desl
    def projeta(s, P):
        q = (P-s.o) @ s.R.T
        e = s.zoom*s.h/2
        return np.stack([s.w/2+s.desl[0]*s.w+e*q[:, 0]/q[:, 2], s.h/2+s.desl[1]*s.h-e*q[:, 1]/q[:, 2], q[:, 2]], 1)
    def raios(s, ox=.5, oy=.5):
        x = (np.arange(s.w)+ox-s.w/2-s.desl[0]*s.w)/(s.zoom*s.h/2)
        y = -(np.arange(s.h)+oy-s.h/2-s.desl[1]*s.h)/(s.zoom*s.h/2)
        X, Y = np.meshgrid(x, y)
        return normaliza(X[..., None]*s.R[0]+Y[..., None]*s.R[1]+s.R[2])

VERM, CREME = np.array([.80, .16, .10]), np.array([.96, .94, .90])
LUZ = normaliza(np.array([-.55, 1.0, .75]))

def rasteriza(cam, V, T, P, modo="phong", fundo=1.0):
    """z-buffer. modo: 'cor', 'plano', 'difusa', 'phong', 'profundidade', 'id'."""
    S = cam.projeta(V); W, H = cam.w, cam.h
    z = np.full((H, W), np.inf); img = np.full((H, W, 3), fundo, float)
    nf = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    N = np.zeros_like(V)
    for i in range(3): np.add.at(N, T[:, i], nf)
    N = normaliza(N); nf = normaliza(nf)
    for t, (a, b, c) in enumerate(T):
        p = S[[a, b, c]]
        x0, x1 = max(int(p[:, 0].min()), 0), min(int(p[:, 0].max())+1, W-1)
        y0, y1 = max(int(p[:, 1].min()), 0), min(int(p[:, 1].max())+1, H-1)
        if x0 > x1 or y0 > y1: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
        d = (p[1, 1]-p[2, 1])*(p[0, 0]-p[2, 0])+(p[2, 0]-p[1, 0])*(p[0, 1]-p[2, 1])
        if abs(d) < 1e-9: continue
        l0 = ((p[1, 1]-p[2, 1])*(X-p[2, 0])+(p[2, 0]-p[1, 0])*(Y-p[2, 1]))/d
        l1 = ((p[2, 1]-p[0, 1])*(X-p[2, 0])+(p[0, 0]-p[2, 0])*(Y-p[2, 1]))/d
        l2 = 1-l0-l1
        dentro = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        zz = 1/(l0/p[0, 2]+l1/p[1, 2]+l2/p[2, 2])
        M = dentro & (zz < z[y0:y1+1, x0:x1+1])
        if not M.any(): continue
        cor = CREME if P[t] == 1 else VERM
        v = normaliza(cam.o-V[[a, b, c]].mean(0))
        if modo in ("cor", "profundidade"): c3 = np.broadcast_to(cor, (M.sum(), 3))
        elif modo == "id": c3 = np.broadcast_to(np.random.default_rng(t).uniform(.25, .95, 3), (M.sum(), 3))
        else:
            if modo == "plano": n = np.broadcast_to(nf[t], (M.sum(), 3))
            else: n = normaliza(l0[M][:, None]*N[a]+l1[M][:, None]*N[b]+l2[M][:, None]*N[c])
            n = np.where((n @ v)[:, None] < 0, -n, n)
            dif = np.clip(n @ LUZ, 0, 1)[:, None]
            c3 = cor*(.28+.80*dif)
            if modo == "phong":
                c3 = c3+.55*np.clip(n @ normaliza(LUZ+v), 0, 1)[:, None]**60
        z[y0:y1+1, x0:x1+1][M] = zz[M]; img[y0:y1+1, x0:x1+1][M] = c3
    if modo == "profundidade":
        f = np.isfinite(z); g = np.zeros_like(z); g[f] = 1-.85*(z[f]-z[f].min())/np.ptp(z[f]); img = np.repeat(g[..., None], 3, 2)
    return np.clip(img, 0, 1), z

# ---------- traçado de raios (campo de distância) ----------
def sdf(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    r = np.hypot(x, z)
    def cil(R, y0, y1, a): 
        dx, dy = np.abs(r)-R+a, np.abs(y-(y0+y1)/2)-(y1-y0)/2+a
        return np.minimum(np.maximum(dx, dy), 0)+np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))-a
    fora, dentro = cil(1, 0, 2.2, .07), cil(.90, .14, 3.2, .05)
    corpo = np.maximum(fora, -dentro)
    tx, ty = x-1.0, (y-1.12)/1.06
    tor = np.hypot(np.hypot(tx, ty)-.62, z*.78)-.13
    alca = np.maximum(tor, .93-r)
    k = .10; h = np.clip(.5+.5*(corpo-alca)/k, 0, 1)
    solido = np.maximum(corpo*(1-h)+alca*h-k*h*(1-h), -dentro)
    cafe = np.maximum(r-.905, np.abs(y-1.0)-.75)
    return solido, cafe, r

def cena(p): a, c, _ = sdf(p); return np.minimum(a, c)

def marcha(o, d, tmax=30, passos=140):
    t = np.zeros(d.shape[:-1]); vivo = np.ones_like(t, bool); acerto = np.zeros_like(vivo)
    for _ in range(passos):
        if not vivo.any(): break
        q = cena(o[vivo]+t[vivo][:, None]*d[vivo]) if o.ndim > 1 else cena(o+t[vivo][:, None]*d[vivo])
        i = np.flatnonzero(vivo); t.flat[i] += q*.85
        ok = q < 6e-4; acerto.flat[i[ok]] = True; vivo.flat[i[ok]] = False
        vivo.flat[i[t.flat[i] > tmax]] = False
    return t, acerto

def grad(p, e=1e-3):
    g = [cena(p+np.eye(3)[i]*e)-cena(p-np.eye(3)[i]*e) for i in range(3)]
    return normaliza(np.stack(g, -1))

def sombra(p, n, area=1):
    s = np.zeros(len(p)); base = LUZ
    rng = np.random.default_rng(1)
    for i in range(area):
        L = normaliza(base+(rng.normal(size=(len(p), 3))*.045 if area > 1 else 0))
        _, h = marcha(p+n*4e-3, np.broadcast_to(L, p.shape).copy(), 8, 60); s += h
    return 1-s/area

def oclusao(p, n):
    o = 0
    for i, h in enumerate((.06, .16, .34, .6)): o = o+(h-np.minimum(cena(p+n*h), h))/2**i
    return np.clip(1-1.1*o, .25, 1)

def ceu(d): 
    f = np.clip(d[..., 1:2]*.5+.5, 0, 1); return (1-f)*np.array([.97, .97, .96])+f*np.array([.80, .86, .92])

def colore(o, d, efeitos, prof=0, area=8):
    n0 = d.shape[0]; cor = ceu(d).copy()
    oo = np.broadcast_to(o, d.shape).copy()
    t, ac = marcha(oo, d)
    tp = np.where(d[:, 1] < -1e-6, -oo[:, 1]/np.where(d[:, 1] < -1e-6, d[:, 1], -1), np.inf)
    mesa = (tp > 1e-3) & (tp < 60) & (~ac | (tp < t)); obj = ac & ~mesa
    if obj.any():
        p = oo[obj]+t[obj][:, None]*d[obj]; n = grad(p); a, c, r = sdf(p)
        cf = c < a; dentro = (r < .945) & (p[:, 1] > .1)
        alb = np.where(dentro[:, None], CREME, VERM); alb = np.where(cf[:, None], np.array([.16, .075, .035]), alb)
        s = sombra(p, n, area) if efeitos else 1.
        ao = oclusao(p, n) if efeitos else 1.
        dif = np.clip(n @ LUZ, 0, 1)*s
        c3 = alb*((.34*(.6+.4*n[:, 1])*ao)[:, None] if efeitos else .28)+alb*(.82*dif)[:, None]
        c3 = c3+(.5*np.clip(np.sum(n*normaliza(LUZ-d[obj]), 1), 0, 1)**90*s)[:, None]
        if efeitos and prof < 2:
            rf = d[obj]-2*np.sum(d[obj]*n, 1, keepdims=True)*n
            fr = (.05+.6*(1-np.clip(-np.sum(d[obj]*n, 1), 0, 1))**4)[:, None]
            c3 = c3*(1-fr)+fr*colore(p+n*5e-3, rf, True, prof+1, 1)
        cor[obj] = c3
    if mesa.any():
        p = oo[mesa]+tp[mesa][:, None]*d[mesa]; n = np.broadcast_to((0., 1., 0.), p.shape).copy()
        qx, qz = p[:, 0]/1.25+.5, p[:, 2]/1.25+.5
        jx, jz = np.abs(qx-np.round(qx)), np.abs(qz-np.round(qz))
        larg = .012
        junta = (jx < larg) | (jz < larg)
        alb = np.where(junta[:, None], np.array([.70, .69, .67]), np.array([.90, .89, .87]))
        s = sombra(p, n, area) if efeitos else 1.
        ao = oclusao(p, n) if efeitos else 1.
        c3 = alb*((.40*ao)[:, None] if efeitos else .40)+alb*(.62*LUZ[1]*np.asarray(s)*np.ones(len(p)))[:, None]*1.12
        if efeitos and prof < 2:
            rf = d[mesa]*np.array([1, -1, 1]); fr = (.10+.5*(1-np.clip(-d[mesa][:, 1], 0, 1))**4)[:, None]
            c3 = c3*(1-fr)+fr*colore(p+n*5e-3, rf, True, prof+1, 1)
        nevoa = np.exp(-np.maximum(tp[mesa]-9, 0)*.09)[:, None]
        cor[mesa] = c3*nevoa+ceu(d[mesa])*(1-nevoa)
    return cor

def traca(cam, efeitos=True, aa=2):
    acc = 0
    for i in range(aa):
        for j in range(aa):
            d = cam.raios((i+.5)/aa, (j+.5)/aa).reshape(-1, 3)
            acc = acc+np.concatenate([colore(cam.o, q, efeitos) for q in np.array_split(d, 12)])
    return np.clip(acc/aa**2, 0, 1).reshape(cam.h, cam.w, 3)

if __name__ == "__main__":
    # Gera duas imagens pequenas da caneca. Precisa de numpy e pillow. Leva poucos segundos.
    from PIL import Image
    camera = Camera((-1.6, 3.1, 5.6), (.15, 1.05, 0), 550, 480, 2.95)
    rapida, _ = rasteriza(camera, *malha())
    Image.fromarray((rapida*255).astype("uint8")).save("caneca_rasterizada.png")
    raios = traca(camera, efeitos=True, aa=1)
    Image.fromarray((raios*255).astype("uint8")).save("caneca_raios.png")
    print("Pronto: caneca_rasterizada.png e caneca_raios.png")
