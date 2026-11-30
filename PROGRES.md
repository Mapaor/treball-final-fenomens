## Coses  acordades
- SEED: 7
- Temperatures: 1.8, 2.0, 2.2692, 3.0, 3.5
- Gràfics en matplotlib

## Gestionar entorn virtual

python -m venv .venv

.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

Per comprovar: python -c "import sys; print(sys.executable)"

# PROGRES

## 1.1
- [X] L=64 T=1.8
- [X] L=64 T=2.0
- [X] L=64 T=2.2692
- [X] L=64 T=3.0
- [X] L=64 T=3.5

## 1.2
*Fixeu-vos en els primers 1000-3000 passes MC en la seqüència per $T \ll T_c$. Observeu alguna inconsistència persistent amb els valors esperats de $m$ i $e$ per un interval prolongat de temps? Si no és així, repetiu la simulació amb llavors diferents fins que la observeu. Representeu les configuracions en aquells intervals de temps inconsistents. Descriviu el fenomen i raoneu el rol de les condicions periòdiques de contorn en aquest fenomen.*
