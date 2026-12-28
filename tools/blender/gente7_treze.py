"""O corpo do 13 (rodada 10): quem toca o interfone e já não está vivo."""
from gente7_guarita import *
from gente7_guarita import _quadros, _mao5, _grito, _de_pe, _sm, _un, _olhos_ocos
from gente5b import _de_pe as _pe10

FIGURAS = "voce_morto"
PELE_CORPO = ("pele_corpo13", (0.535, 0.520, 0.515), 0.62, 0.40)


def voce_morto():
    """O mesmo homem da cadeira, a mesma farda, morto há dias, de pé na porta da guarita sem ninguém que o segure: os joelhos dobrados, os braços moles, e a cabeça caída
    para trás, no meio das costas, de modo que o rosto fica de ponta-cabeça para quem está atrás dele. Sem ferida e sem sangue. v0 a cabeça reta; v1 tombada para um lado."""
    g = vazio(nome="voce_morto"); H = Corpo(HOMEM, 1.76); _pe10(H, 0.18, 0.05, 0.02); H.gira("spine05", (0, 1, 0), -11); H.gira("spine03", (0, 1, 0), -8); H.gira("spine03", (1, 0, 0), 5)
    for l, k in (("L", 1), ("R", -1)): o = H.joint("upperarm01." + l); H.braco(l, o + np.array([-0.05, 0.16 * k, -0.56]), (-0.9, 0.2 * k, -0.2)); H.dedos(l, 0.42)
    T_.traje(H, "male_casualsuit05", g, **{**UNI, "suja": 0.75}); sapatos(H, g)

    def poe(h, t):
        for o, a in (("neck01", -40), ("neck02", -46), ("head", -42)): h.gira(o, (0, 1, 0), a)
        h.gira("neck02", (0, 0, 1), 20 * t); _grito(h, 21, 1.25); arregala(h, 1.2)
    _quadros(g, H, 2, poe, pele_mat(*PELE_CORPO), "male_casualsuit05", lambda h, v: cabelo_curto(h, (0.03, 0.025, 0.02), v), lambda h, v: _olhos_ocos(h, v, 0.35)); return g
