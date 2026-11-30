**Treball F** — Fenòmens Col·lectius i Transicions de Fase

# TREBALL F:

## Algoritme de Metropolis per al model d'Ising 2D amb camp nul

En aquest treball emprarem els codis `IsingSeq` i `IsingLoop` (veure Secció P3.3.3) per a estudiar la transició de fase del model d'Ising en una retícula quadrada 2D amb camp nul, emprant l'algoritme de Metropolis. Els objectius són: (*i*) familiaritzar-se amb el model d'Ising 2D i amb l'algoritme de Metropolis com a mètode Monte-Carlo de cadenes de Markov (MC-MC); (*ii*) caracteritzar la termalització i l'auto-correlació de les seqüències de configuracions i determinar els paràmetres de simulació que garanteixen mesures estacionàries i independents; (*iii*) extreure mesures termodinàmiques (energia, magnetització, capacitat calorífica i susceptibilitat) en funció de la temperatura per a diferents mides; (*iv*) extreure la temperatura crítica i els exponents crítics en el límit termodinàmic emprant mètodes d'escalat de mida finita, i comparar-los amb la solució d'Onsager.

## Exercici 1: Inspecció de l'espai de fases

Emprem el codi `IsingSeq` per a generar seqüències de configuracions del model d'Ising en una retícula 2D amb MC-MC i inspeccionar el seu comportament.

- **1.1:** Genereu seqüències de configuracions fins a un màxim de 20000 passes MC. Preneu $L = 64$ i cinc temperatures: una molt inferior, una inferior, una igual, una superior i una molt superior a la temperatura crítica. Representeu l'evolució en funció del nombre de passes MC de $e = \mathcal{E}/N$ i $m = \mathcal{M}/N$. Compareu la seqüència d'estats amb el que esperem qualitativament a les distribucions d'equilibri.

- **1.2:** Fixeu-vos en els primers 1000-3000 passes MC en la seqüència per $T \ll T_c$. Observeu alguna inconsistència persistent amb els valors esperats de $m$ i $e$ per un interval prolongat de temps? Si no és així, repetiu la simulació amb llavors diferents fins que la observeu. Representeu les configuracions en aquells intervals de temps inconsistents. Descriviu el fenomen i raoneu el rol de les condicions periòdiques de contorn en aquest fenomen.

## Exercici 2: Termalització i mitjanes termodinàmiques

- **2.1:** Observant els resultats de 1.1, un cop assolida la distribució estacionària d'estats, les mesures en passes Monte-Carlo (MC) consecutives són independents? Ex-

**Treball F** — Fenòmens Col·lectius i Transicions de Fase

pliqueu per a quins casos esperes que les passes MC consecitives estiguin més correlacionades i perquè.

- **2.2:** Repetiu el procediment de **1.1** per a 3 mides significativament diferents (potències de 2) amb `MCTOT`=20000. Recordant els arguments de termalització a la P2 i basant-vos en els resultats, acoteu la selecció de passes MC que garanteixin independència i estacionarietat. (Si no feu el **2.2**b, no cal raonar una dependència explícita, tan sols donar els valors).

- **2.2**b **OPCIONAL:** Feu el mateix per a diverses temperatures al voltant del punt crític. Calculeu la funció d'autocorrelació d'una seqüència estacionària $\{A_i\}_{i=1}^n$ (amb $A = e$ o $A = m$ i $t$ en passes MC, un cop descartada la termalització) en funció del retard $k$,

$$acf(k) = \frac{1}{\sigma_A^2}\,\frac{1}{n-k}\sum_{t=1}^{n-k}\left(A_t - \langle A\rangle\right)\left(A_{t+k} - \langle A\rangle\right), \qquad k = 0, 1, 2, \ldots\,,$$

on $\langle A\rangle$ i $\sigma_A^2$ són la mitjana i la variància de tota la seqüència (de manera que $acf(0) = 1$), i representeu-la. Mostreu la dependència del temps característic de correlació $\langle\tau\rangle$, definit com el primer retard $k$ per al qual $acf(k) < 1/e$, en funció de $N = L \times L$ i $t$. Relacioneu-ho amb el fenomen de *'critical slowing-down'*.

- **2.3:** Utilitzeu els resultats de **2.2** per a calcular les mesures mitjanes d'energia $(\langle e\rangle(T)$ eq. P3.5), mòdul de magnetització mitjana $(\langle|m|\rangle(T)$ eq. P3.6), capacitat calorífica $(c(T)$ eq. P3.7) i susceptibilitat magnètica $(\chi(T)$ eq. P3.8).

- **2.4:** Quina (o quines) propietat(s) fonamental(s) pel bon funcionament dels mètodes MC-MC (secció P3.3.3) es fa difícil de complir a T baixa en un temps d'execució finit i raonablement curt? Per què passa? AJUDA: el codi `IsingLoop` resol aquest problema generant un nombre gran de CM amb configuracions inicials diferents.

- **2.5:** El programa `IsingSeq` retorna els temps d'execució a l'arxiu `logIsingSeq.out`. Anoteu-los per a les diverses mides i caracteritzeu la seva dependència en funció del nombre de passes `MCTOT` i de la mida `L`.

## Exercici 3: Ajust de la temperatura crítica

El codi `IsingLoop` calcula mitjanes termodinàmiques fent un escombrat de temperatures (de `TMin` a `TMax` amb un pas de `DT`) segons un criteri de termalització donat pel nombre de passes MC inicial `MCINI` i un nombre de passes entre mesures de `MCD`. Heu d'emplenar el document `IsingLoop.nml` amb aquestes variables per a cada simulació.

- **3.1:** A partir dels resultats de **2.1** i **2.2** determineu els paràmetres que us calen per a estudiar el punt crític a mides fins a $L = 64$ (o $L = 92$ com a molt) i feu-los servir per a obtenir dependències de les mitjanes en funció de temperatura emprant el codi `IsingLoop` amb el namelist `IsingLoop.nml`.

**Treball F** — Fenòmens Col·lectius i Transicions de Fase

- **3.2:** Mostreu en quatre figures (i) l'energia mitjana $(\langle e\rangle(T)$ eq. P3.5), (ii) mòdul de magnetització mitjana $(\langle|m|\rangle(T)$ eq. P3.6), (iii) capacitat calorífica $(c(T)$ eq. P3.7) i (iv) susceptibilitat $(\chi(T)$ eq. P3.8) en funció de la temperatura per a mides $(L)$ diferents.

- **3.3:** Calculeu també la capacitat calorífica com a derivada $d\langle e\rangle/dT$ i extraieu-ne $T_c(L)$ en aquest cas. Compareu ambdues mesures de capacitat calorífica.

- **3.4:** Feu un ajust polinòmic (e.g., parabòlic) de les corbes $\chi(T)$ i $c(T)$ al voltant de $T_c$ per donar valors de la temperatura pseudocrítica $T_{c,L}(L)$ en ambdues mesures. Ompliu una taula amb els valors $T_{c,L}(L)$ i l'alçada dels pics.

- **3.5:** Ajusteu simultàniament la temperatura crítica termodinàmica $T_c$ i l'exponent $\nu$ a partir de la dependència $T_{c,L}(L) - T_c \propto L^{-1/\nu}$, per a les mesures de $T_{c,L}(L)$ de la capacitat calorífica i de la susceptibilitat magnètica. Doneu els valors amb les seves incerteses i compareu-los amb la solució d'Onsager. **AJUDA:** podeu fer un ajust no lineal de tres paràmetres, o bé escombrar valors de $T_c$ i escollir el que fa més lineal la relació entre $\log|T_{c,L}(L) - T_c|$ i $\log L$.

**NOTA:** Comenceu les simulacions amb mides petites i assegureu-vos que trobeu els pics de susceptibilitat que espereu en el punt crític. Tingueu en compte que el pic s'estreny a mesura que el sistema creix (podeu evitar simulacions a $T$ allunyades a mides grans). Empreu els eixos proporcionats per a $L = 128$ i $L = 256$ que trobareu al CV per a ampliar el rang de $L$.

# Exercici 4: Escalat de mida finita i ajust d'exponents crítics

- **4.1:** Ajusteu l'exponent $\gamma$ a partir de la susceptibilitat, emprant el valor de $\nu$ ajustat a **3.5**. Tenint cura de la propagació d'errors comproveu que $T_c$ i $\gamma$ són compatibles amb els valors tabulats per una retícula quadrada 2D (solució d'Onsager [11]).

- **4.2:** Ajusteu el valor de l'exponent $\beta$, emprant el valor de $\nu$ ajustat a **3.5**. Expliqueu el procediment i compareu el resultat amb la solució d'Onsager.

- **4.3:** Comproveu visualment els ajustos emprant el col·lapse de les corbes de susceptibilitat i mòdul de magnetització en funció de la temperatura escalades segons els exponents crítics.

# Què cal entregar?

Cal que entregueu un arxiu comprimit amb els scripts que heu fet servir per a l'ànàlisi de dades i els arxius de sortida de dades del codi `IsingLoop`. Separadament, cal entregar en un arxiu .pdf una memòria ben redactada que contingui, almenys els següents continguts ben contextualitzats fent-hi les observacions que cregueu necessàries:

**Treball F** — Fenòmens Col·lectius i Transicions de Fase

- L'evolució de $e$ i $m$ en funció de les passes MC per a les cinc temperatures de l'exercici **1.1**, i la comparació qualitativa amb les distribucions d'equilibri esperades. Les configuracions amb que discutiu l'exercici **1.2** i la descripció del fenomen i del paper de les condicions periòdiques de contorn.

- La resposta a les preguntes de l'exercici **2.1** i el raonament de l'exercici **2.4**.

- Els paràmetres (`TMin`, `TMax`, `DT`, `MCINI`, `MCD` i mides $L$) de l'exercici **3.1**.

- Les mesures de $\langle e\rangle(T)$, $\langle|m|\rangle(T)$, $c(T)$ i $\chi(T)$ de l'exercici **2.3**. La caracterització del temps d'execució l'exercici **2.5**.

- Les quatre figures de l'exercici **3.2** per a diferents $L$. La comparació de les dues mesures de capacitat calorífica de l'exercici **3.3**.

- Els ajustos de $\chi(T)$ i $c(T)$ de l'exercici **3.4** i la taula de $T_{c,L}(L)$ i alçades dels pics.

- L'ajust simultani de $T_c$ i $\nu$ de l'exercici **3.5** amb els seus valors i incerteses, explicant el procediment d'ajust, i la comparació amb la solució d'Onsager.

- L'ajust de $\gamma$ (**4.1**) i de $\beta$ (**4.2**) amb valors i incerteses (explicant-hi la propagació d'errors i el procediment seguit) i la comparació amb la solució d'Onsager.

- Les corbes de susceptibilitat i mòdul de magnetització de l'exercici **4.3** sense escalar i les corresponents funcions d'escala (col·lapse).

- A cada resultat que mostreu, indiqueu quins scripts o codis heu fet servir (no passa res si feu servir el mateix codi per a resoldre més d'un exercici, poseu comentaris al codi per indicar-ho).

- Afegiu una breu explicació de la distribució de feina i la contribució de cada membre de l'equip i quines eines heu fet servir, com, i per a què, incloent-hi assistents i a..

## Què cal defensar oralment?

Comenceu amb una breu introducció al model d'Ising 2D i a l'algoritme de Metropolis com a mètode MC-MC, indicant les propietats que en garanteixen el bon funcionament. Feu una síntesi dels resultats presentats a la memòria, incloent-hi la termalització, la determinació de $T_c$ i els exponents crítics. Expliqueu els reptes que heu trobat. Expliqueu la contribució de cada membre de l'equip.
