"""Red GFS afinada (fase de tuning, notebook 07e) para inferencia solo con numpy.

Réplica de `redes.RedGFS.forward`: el notebook exporta la matriz W ya construida
(signo ⊙ softplus(θ) ⊙ máscara), la capa de entrada, el sesgo y las dos lecturas.
Así `recomendar(..., fase2="gfs")` no necesita PyTorch, igual que DeepFMNumpy.
"""

import json
from pathlib import Path

import numpy as np

PENDIENTE = 0.1  # igual que redes.PENDIENTE


def _leaky(x):
    return np.where(x > 0, x, PENDIENTE * x)


class GFSNumpy:
    def __init__(self, ruta_npz):
        z = np.load(ruta_npz)
        self.W, self.sesgo = z["W"], z["sesgo"]
        self.w_ent, self.b_ent = z["w_entrada"], z["b_entrada"]
        self.idx_entrada, self.idx_ttmn, self.idx_dlmn = z["idx_entrada"], z["idx_ttmn"], z["idx_dlmn"]
        self.w_ttmn, self.b_ttmn = z["w_ttmn"], z["b_ttmn"]
        self.w_dlmn, self.b_dlmn = z["w_dlmn"], z["b_dlmn"]
        self.pasos = int(z["pasos"])

    def predecir(self, X):
        """→ (probabilidad de real, armonía 0–7), como `redes.predecir`."""
        X = np.asarray(X, dtype=np.float32)
        u = np.zeros((len(X), self.W.shape[0]), dtype=np.float32)
        u[:, self.idx_entrada] = X @ self.w_ent.T + self.b_ent
        h = _leaky(u)
        for _ in range(self.pasos):
            h = _leaky(h @ self.W.T + self.sesgo + u)
        logit = h[:, self.idx_ttmn] @ self.w_ttmn.T[:, 0] + self.b_ttmn[0]
        armonia = h[:, self.idx_dlmn] @ self.w_dlmn.T[:, 0] + self.b_dlmn[0]
        return 1 / (1 + np.exp(-logit)), armonia * 7


def exportar(modelo, ruta_npz):
    """Guarda en numpy una `RedGFS` entrenada (se llama desde el notebook 07e)."""
    g = lambda t: t.detach().cpu().numpy()
    np.savez_compressed(
        ruta_npz, W=g(modelo.matriz()), sesgo=g(modelo.sesgo), w_entrada=g(modelo.entrada.weight),
        b_entrada=g(modelo.entrada.bias), idx_entrada=g(modelo.idx_entrada), idx_ttmn=g(modelo.idx_ttmn),
        idx_dlmn=g(modelo.idx_dlmn), w_ttmn=g(modelo.ttmn.weight), b_ttmn=g(modelo.ttmn.bias),
        w_dlmn=g(modelo.dlmn.weight), b_dlmn=g(modelo.dlmn.bias), pasos=np.array(modelo.pasos))


def cargar_meta(root):
    """α y β elegidos en validación para DeepFM + GFS afinada (los escribe el notebook 07e)."""
    return json.loads((Path(root) / "models" / "gfs_afinada_meta.json").read_text())
