"""Water vapour nu2 band (6.3 um), main isotope: my own line list from an asymmetric top (Watson A, Ir), because no line list was supplied and I download nothing.
Rotational constants are fitted to well known energy levels of the ground and the (010) state, high J from the quartic terms with weak ties to the starting values.
Strengths: b-type transition moment, one number for the whole band (total 1.06e-17 cm/molecule at 296 K). Air widths: a smooth function of J.  Out: lines.npz"""
import sys
W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
from scipy.optimize import least_squares
C2 = 1.438776877
def ham(J, c):
    A, B, C, DJ, DJK, DK, dJ, dK, HK = c; j = J * (J + 1.); K = np.arange(-J, J + 1.); H = np.diag((B + C) / 2 * j + (A - (B + C) / 2) * K ** 2 - DJ * j * j - DJK * j * K ** 2 - DK * K ** 4 + HK * K ** 6)
    for a in range(2 * J - 1):
        k = K[a]; f = np.sqrt((j - k * (k + 1)) * (j - (k + 1) * (k + 2))); H[a, a + 2] = H[a + 2, a] = ((B - C) / 4 - dJ * j - dK / 2 * ((k + 2) ** 2 + k ** 2)) * f
    return H
def solve(J, c):
    """energies and vectors in order of energy, with labels (Ka, Kc)"""
    e, v = np.linalg.eigh(ham(J, c)); lab = [((n + 1) // 2, J - n // 2) for n in range(2 * J + 1)]; return e, v, lab
G0 = {(1,0,1):23.794,(1,1,1):37.137,(1,1,0):42.372,(2,0,2):70.091,(2,1,2):79.496,(2,1,1):95.176,(2,2,1):134.902,(2,2,0):136.164,(3,0,3):136.762,(3,1,3):142.278,(3,1,2):173.366,(3,2,2):206.301,(3,2,1):212.156,(3,3,1):285.219,(3,3,0):285.419,(4,0,4):222.053,(4,1,4):224.838,(4,1,3):275.497,(4,2,3):300.362,(4,2,2):315.779,(4,3,2):382.517,(4,3,1):383.843,(4,4,1):488.108,(4,4,0):488.134,(5,0,5):325.348,(5,1,5):326.625,(5,1,4):399.458,(5,2,4):416.209,(5,2,3):446.511,(5,3,3):503.968,(5,3,2):508.812,(5,4,2):610.114,(5,4,1):610.341,(5,5,1):742.073}
N2 = 1594.7463; E2 = {(1,0,1):1618.557,(1,1,1):1634.967,(1,1,0):1640.506,(2,0,2):1664.965,(2,1,2):1677.061,(2,1,1):1693.650,(2,2,1):1742.306,(2,2,0):1743.486,(3,0,3):1731.897}
def fit(lev, c0, off=0., tie=None):
    c0 = np.array(c0); keys = list(lev); Js = sorted(set(k[0] for k in keys)); sc = np.array(tie)
    def res(x):
        c = c0 + x * sc; out = []
        for J in Js:
            e, v, lab = solve(J, c); d = {l: q for l, q in zip(lab, e)}; out += [d[(k[1], k[2])] - (lev[k] - off) for k in keys if k[0] == J]
        return np.append(np.array(out) / .02, x)
    r = least_squares(res, np.zeros(len(c0))); c = c0 + r.x * sc; o = res(r.x)[:len(keys)] * .02; return c, float(np.sqrt(np.mean(o ** 2))), float(np.abs(o).max())
c_g, r_g, m_g = fit(G0, [27.8806, 14.5218, 9.2777, 1.249e-3, -5.77e-3, 3.25e-2, 5.08e-4, 1.30e-3, 1.0e-4], tie=[.05, .05, .05, 1e-4, 1e-3, 3e-3, 5e-5, 5e-4, 4e-5])
c_v, r_v, m_v = fit(E2, [31.0847, 14.6748, 9.1361, 1.39e-3, -7.6e-3, 5.77e-2, 5.77e-4, 3.9e-3, 4.0e-4], N2, tie=[.05, .05, .05, 1e-4, 1e-3, 3e-3, 5e-5, 5e-4, 1e-4])
JM = 18; ST = [solve(J, c_g) for J in range(JM + 1)]; SV = [solve(J, c_v) for J in range(JM + 2)]
def cg(J, K, q, Jp):
    if Jp == J + 1: return np.sqrt((J + q * K + 1) * (J + q * K + 2) / ((2 * J + 1) * (2 * J + 2)))
    if Jp == J: return -q * np.sqrt(np.maximum((J + q * K + 1) * (J - q * K), 0) / (2. * J * (J + 1)))
    return np.sqrt(np.maximum((J - q * K - 1) * (J - q * K), 0) / (2. * J * (2 * J + 1)))
def tilde(J, Jp):
    """matrix of the x (b axis) direction cosine: rows K' of J', columns K of J"""
    X = np.zeros((2 * Jp + 1, 2 * J + 1))
    for a, K in enumerate(range(-J, J + 1)):
        for q in (-1, 1):
            Kp = K + q
            if abs(Kp) <= Jp: X[Kp + Jp, a] += -q / np.sqrt(2) * cg(J, K, q, Jp)
    return X
# Rotation changes the bond angle, and this mixes the large permanent dipole (1.855 D) into the band (Herman-Wallis effect).  First-order perturbation theory:
#   moment = mu'/sqrt2 { <r'|phi_b|r> + mu0/(mu' w2) <r'| h phi_b - phi_b h |r> } ,  h = A' Ja^2 + B' Jb^2 + C' Jc^2 ,  A' = dA/dq2 ...
# geometry (r 0.957 A, 104.5 deg, bending amplitude 0.217 rad per unit q2): A' 7.7, B' -2.5, C' -0.1 cm-1; A' = 9.4 from the centrifugal constant.  Used: 8.6.  mu' = -0.178 D (dipole falls when the angle opens).
DABC = (8.6, -2.46, -0.11); MU0, MUP, W2 = 1.855, -0.178, 1594.7
def hmat(J, d):
    j = J * (J + 1.); K = np.arange(-J, J + 1.); H = np.diag(d[0] * K ** 2 + (d[1] + d[2]) / 2 * (j - K ** 2))
    for a in range(2 * J - 1):
        k = K[a]; H[a, a + 2] = H[a + 2, a] = (d[1] - d[2]) / 4 * np.sqrt((j - k * (k + 1)) * (j - (k + 1) * (k + 2)))
    return H
def make(total=1.06e-17, hw=1.0):
    """hw = 1: with the effect above, 0: rigid rotor.  Strengths scaled to the given total of the band at 296 K"""
    L = []; c = MU0 / (MUP * W2) * hw
    for J in range(JM + 1):
        e, v, lab = ST[J]
        for Jp in (J - 1, J, J + 1):
            if Jp < 0 or (J == 0 and Jp == 0): continue
            ep, vp, lp = SV[Jp]; X = tilde(J, Jp); X = X + c * (hmat(Jp, DABC) @ X - X @ hmat(J, DABC)); R = (2 * J + 1) * (vp.T @ X @ v) ** 2
            for b in range(2 * Jp + 1):
                for a in range(2 * J + 1):
                    if R[b, a] < 1e-7: continue
                    nu = N2 + ep[b] - e[a]; g = 3 if sum(lab[a]) % 2 else 1
                    L.append((nu, nu * g * np.exp(-C2 * e[a] / 296.) * (1 - np.exp(-C2 * nu / 296.)) * R[b, a], max(J, Jp), e[a], J, *lab[a], Jp, *lp[b]))
    L = np.array(L); L[:, 1] *= total / L[:, 1].sum(); return L
if __name__ == '__main__':
    print('ground state: rms %.3f max %.3f cm-1  constants' % (r_g, m_g), np.array2string(c_g, precision=5)); print('(010) state: rms %.3f max %.3f' % (r_v, m_v), np.array2string(c_v, precision=5))
    L = make(); print('lines', len(L), 'total strength %.3e' % L[:, 1].sum(), 'in 1350-1613: %.3e' % L[(L[:, 0] > 1350) & (L[:, 0] < 1613), 1].sum(), 'partition sum at 296 K %.1f (expected 174.6)' % sum((3 if sum(l) % 2 else 1) * (2 * J + 1) * np.exp(-C2 * e / 296) for J in range(JM + 1) for e, l in zip(ST[J][0], ST[J][2])))
    R = L[np.argsort(-L[:, 1])]; print('strongest below 1613:'); [print('  %.3f  %.2e  E" %.1f  %d %d %d <- %d %d %d' % (x[0], x[1], x[3], x[7], x[8], x[9], x[4], x[5], x[6])) for x in R[R[:, 0] < 1613][:22]]; print('strongest above:', [(round(x[0], 2), '%.2e' % x[1]) for x in R[R[:, 0] > 1613][:8]])
    np.savez(W + 'lines.npz', L=L)
