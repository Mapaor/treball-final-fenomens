# Graficar una configuracio del model d'Ising des de resultsSeq.
# Executa gnuplot des del directori PP3:
#   gnuplot graficarSeq.gnuplot

# index 8 correspon a la novena matriu
MATRIU = 8
FITXER = "C:\\Users\\PC\\Documents\\PractiquesFenomens\\P3\\PP3\\resultsSeq\\SIM-L64-TEMP2.269_map.conf"

set title sprintf("Configuracio %d — %s", MATRIU, FITXER)
set xlabel "x"
set ylabel "y"
unset key
set size ratio -1
set xrange [-0.5:63.5]
set yrange [-0.5:63.5]
set cbrange [-1:1]
set cblabel "Espin"
set palette defined (-1 "blue", 0 "white", 1 "red")
set view map

plot FITXER index MATRIU matrix with image
