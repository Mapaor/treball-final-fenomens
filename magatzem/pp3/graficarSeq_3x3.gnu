# Crea un grafic estatic 3x3 amb nou configuracions de cada fitxer.
# Executa gnuplot des del directori PP3:
#   gnuplot graficarSeq_3x3.gnu

# Llegeix els fitxers .conf i compta els blocs (matrius) de cadascun.
METADATA = system("python -c \"import glob; fs=sorted(glob.glob('resultsSeq/*_map.conf')); n=lambda p: 1+sum(1 for x in open(p) if not x.strip())//2; print(' '.join('%s %d' % (p,n(p)) for p in fs))\"")

set terminal pngcairo size 1200,900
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

# Tria nou matrius repartides uniformement entre la primera i l'ultima.
do for [f=1:int(words(METADATA)/2)] {
    FITXER = word(METADATA, 2*f-1)
    N_MATRIUS = int(word(METADATA, 2*f))
    ULTIMA_MATRIU = N_MATRIUS - 1
    SORTIDA = sprintf("%s_3x3.png", FITXER)
    set output SORTIDA
    set multiplot layout 3,3 rowsfirst

    do for [p=0:8] {
        i = (p * ULTIMA_MATRIU + 4) / 8
        set title sprintf("Matriu %d", i)
        plot FITXER index i matrix with image
    }

    unset multiplot
    unset output
}
