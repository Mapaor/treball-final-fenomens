# Grafica l'energia i la magnetitzacio en funcio dels passos MC.
# Executa gnuplot des del directori PP3:
#   gnuplot graficarSeq_EM.gnu

# Canvia aquests valors per seleccionar la simulacio.
L = 128
TEMP = 2.269

FITXER = sprintf("resultsSeq/SIM-L%d-TEMP%.3f_EM.seq", L, TEMP)
SORTIDA = sprintf("resultsSeq/SIM-L%d-TEMP%.3f_EM.png", L, TEMP)

set terminal pngcairo size 1200,800 enhanced
set output SORTIDA
set multiplot layout 2,1 title sprintf("Evolucio temporal — L=%d, T=%.3f", L, TEMP)

set xlabel "Passos Monte Carlo"
set grid
set key top right
set title "Energia total"
set ylabel "E"
plot FITXER using 1:2 with lines linewidth 1 title "E"

set xlabel "Passos Monte Carlo"
set title "Magnetitzacio total"
set ylabel "M"
plot FITXER using 1:3 with lines linewidth 1 title "M"

unset multiplot
unset output
