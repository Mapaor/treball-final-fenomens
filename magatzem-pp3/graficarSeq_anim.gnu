# Crea un GIF animat amb l'evolucio de les configuracions d'Ising.
# Executa gnuplot des del directori PP3:
#   gnuplot graficarSeq_anim.gnu

# Llegeix els fitxers .conf i compta els blocs (matrius) de cadascun.
METADATA = system("python -c \"import glob; fs=sorted(glob.glob('resultsSeq/*_map.conf')); n=lambda p: 1+sum(1 for x in open(p) if not x.strip())//2; print(' '.join('%s %d' % (p,n(p)) for p in fs))\"")
PRIMERA_MATRIU = 0
# Cedeix temps de CPU entre fotogrames; augmenta-ho si cal reduir la carrega.
PAUSA_FOTOGRAMES = 0.05


set xlabel "x"
set ylabel "y"
unset key
set size ratio -1
set autoscale x
set autoscale y
set cbrange [-1:1]
set cblabel "Espin"
set palette defined (-1 "blue", 0 "white", 1 "red")
set view map

do for [f=1:int(words(METADATA)/2)] {
    FITXER = word(METADATA, 2*f-1)
    ULTIMA_MATRIU = int(word(METADATA, 2*f)) - 1
    SORTIDA = sprintf("%s.gif", FITXER)
    # Reinicialitza el terminal animat per a cada fitxer d'entrada.
    set terminal gif animate delay 10 loop 0 size 640,640
    set output SORTIDA

    do for [i=PRIMERA_MATRIU:ULTIMA_MATRIU] {
        set title sprintf("%s — matriu %d", FITXER, i)
        plot FITXER index i matrix with image
        pause PAUSA_FOTOGRAMES
    }

    unset output
}
