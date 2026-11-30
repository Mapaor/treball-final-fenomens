# Ajustos de pics i escalament de mida finita amb gnuplot.
# Executa des de PP3 amb: gnuplot graficarFSS.gnu
# Canvia els noms DATA si les sortides tenen un altre MCTOT.

N = 6
array L[N]
array DATA[N]
array CValid[N]
array ChiValid[N]
array TcC[N]
array CMax[N]
array TcChi[N]
array ChiMax[N]
array CCenter[N]
array CWindow[N]
array CA[N]
array CB[N]
array CC[N]
array ChiCenter[N]
array ChiWindow[N]
array ChiA[N]
array ChiB[N]
array ChiC[N]
array MAtTc[N]

L[1] = 32
DATA[1] = "resultsLoop/SIM-L32-MCTOT20000.res"
L[2] = 48
DATA[2] = "resultsLoop/SIM-L48-MCTOT20000.res"
L[3] = 64
DATA[3] = "resultsLoop/SIM-L64-MCTOT20000.res"
L[4] = 92
DATA[4] = "resultsLoop/SIM-L92-MCTOT20000.res"
L[5] = 128
DATA[5] = "resultsLoop/SIM-L128-MCTOT20000.res"
L[6] = 256
DATA[6] = "resultsLoop/SIM-L256-MCTOT210000.res"

set fit quiet
set fit errorvariables

# Localitza els pics i ajusta paràboles al voltant del màxim mostrejat.
do for [i=1:N] {
    FILE = DATA[i]
    stats FILE using ($5/($1*$2*$2)) nooutput
    C_SAMPLE_MAX = STATS_max
    C_INDEX = STATS_index_max
    NROWS = STATS_records
    stats FILE using 2 every ::C_INDEX::C_INDEX nooutput
    CCenter[i] = STATS_min
    stats FILE using 2 nooutput
    DT = (STATS_max-STATS_min)/(STATS_records-1)
    HALF_STEPS = (L[i] <= 92 ? 2 : 5)
    CWindow[i] = HALF_STEPS*DT

    if (C_INDEX == 0 || C_INDEX == NROWS-1) {
        CValid[i] = 0
        TcC[i] = CCenter[i]
        CMax[i] = C_SAMPLE_MAX
        print sprintf("AVIS: el pic c* de L=%d és a la vora de l'escombrat; no s'ajusta", L[i])
    } else {
        CValid[i] = 1
        aC = -C_SAMPLE_MAX/(DT*DT)
        bC = 0.1
        cC = C_SAMPLE_MAX
        cfit(x) = aC*(x-CCenter[i])**2 + bC*(x-CCenter[i]) + cC
        fit [CCenter[i]-CWindow[i]:CCenter[i]+CWindow[i]] cfit(x) FILE using 2:($5/($1*$2*$2)) via aC,bC,cC
        TcC[i] = CCenter[i] - bC/(2*aC)
        CMax[i] = cfit(TcC[i])
        if (aC >= 0 || TcC[i] < CCenter[i]-CWindow[i] || TcC[i] > CCenter[i]+CWindow[i]) {
            CValid[i] = 0
            TcC[i] = CCenter[i]
            CMax[i] = C_SAMPLE_MAX
            print sprintf("AVIS: l'ajust c* de L=%d no té un màxim local vàlid", L[i])
        } else {
            CA[i] = aC
            CB[i] = bC
            CC[i] = cC
        }
    }

    stats FILE using ($7/($1*$2)) nooutput
    CHI_SAMPLE_MAX = STATS_max
    CHI_INDEX = STATS_index_max
    NROWS = STATS_records
    stats FILE using 2 every ::CHI_INDEX::CHI_INDEX nooutput
    ChiCenter[i] = STATS_min
    ChiWindow[i] = HALF_STEPS*DT

    if (CHI_INDEX == 0 || CHI_INDEX == NROWS-1) {
        ChiValid[i] = 0
        TcChi[i] = ChiCenter[i]
        ChiMax[i] = CHI_SAMPLE_MAX
        print sprintf("AVIS: el pic chi* de L=%d és a la vora de l'escombrat; cal ampliar T", L[i])
    } else {
        ChiValid[i] = 1
        aChi = -CHI_SAMPLE_MAX/(DT*DT)
        bChi = 0.1
        cChi = CHI_SAMPLE_MAX
        chifit(x) = aChi*(x-ChiCenter[i])**2 + bChi*(x-ChiCenter[i]) + cChi
        fit [ChiCenter[i]-ChiWindow[i]:ChiCenter[i]+ChiWindow[i]] chifit(x) FILE using 2:($7/($1*$2)) via aChi,bChi,cChi
        TcChi[i] = ChiCenter[i] - bChi/(2*aChi)
        ChiMax[i] = chifit(TcChi[i])
        if (aChi >= 0 || TcChi[i] < ChiCenter[i]-ChiWindow[i] || TcChi[i] > ChiCenter[i]+ChiWindow[i]) {
            ChiValid[i] = 0
            TcChi[i] = ChiCenter[i]
            ChiMax[i] = CHI_SAMPLE_MAX
            print sprintf("AVIS: l'ajust chi* de L=%d no té un màxim local vàlid", L[i])
        } else {
            ChiA[i] = aChi
            ChiB[i] = bChi
            ChiC[i] = cChi
        }
    }

    print sprintf("L=%d: Tc(c*)=%.7f, c*_max=%.6g; Tc(chi*)=%.7f, chi*_max=%.6g", L[i], TcC[i], CMax[i], TcChi[i], ChiMax[i])
}

# Fit T_c(L)=T_c(infinity)+a/L separately for both observables.
C_PEAK_FILE = "resultsLoop/FSS_c_peaks.dat"
CHI_PEAK_FILE = "resultsLoop/FSS_chi_peaks.dat"
set print C_PEAK_FILE
print "# L Tc_c cmax"
do for [i=1:N] {
    if (CValid[i]) { print L[i], TcC[i], CMax[i] }
}
set print
set print CHI_PEAK_FILE
print "# L Tc_chi chimax"
do for [i=1:N] {
    if (ChiValid[i]) { print L[i], TcChi[i], ChiMax[i] }
}
set print

tc_c(x) = tc_c_inf + tc_c_slope*x
tc_chi(x) = tc_chi_inf + tc_chi_slope*x
tc_c_inf = 2.27
tc_c_slope = 0.1
tc_chi_inf = 2.27
tc_chi_slope = 0.1
fit tc_c(x) C_PEAK_FILE using (1.0/$1):2 via tc_c_inf,tc_c_slope
fit tc_chi(x) CHI_PEAK_FILE using (1.0/$1):2 via tc_chi_inf,tc_chi_slope
TcInf = 0.5*(tc_c_inf+tc_chi_inf)
print sprintf("Tc extrapolat des de c*:   %.8f", tc_c_inf)
print sprintf("Tc extrapolat des de chi*: %.8f", tc_chi_inf)
print sprintf("Diferencia entre estimacions: %.8f", abs(tc_c_inf-tc_chi_inf))
print sprintf("Tc combinat utilitzat per m(Tc): %.8f", TcInf)

# Interpola m(T) prop de Tc i obté m(Tc) per a cada mida.
do for [i=1:N] {
    FILE = DATA[i]
    stats FILE using 2 nooutput
    DT = (STATS_max-STATS_min)/(STATS_records-1)
    m0 = 0.5
    m1 = 0.1
    mfit(x) = m0 + m1*(x-TcInf)
    fit [TcInf-2*DT:TcInf+2*DT] mfit(x) FILE using 2:($6/$1) via m0,m1
    MAtTc[i] = mfit(TcInf)
}

# chi_max ~ L^(gamma/nu); m(Tc) ~ L^(-beta/nu).
log_chi(x) = log_chi_amp + gamma_over_nu*x
log_chi_amp = -5.0
gamma_over_nu = 1.75
fit log_chi(x) CHI_PEAK_FILE using (log($1)):(log($3)) via log_chi_amp,gamma_over_nu

set print "resultsLoop/FSS_peaks.dat"
print "# L Tc_c cmax Tc_chi chimax m_at_Tc c_valid chi_valid"
do for [i=1:N] {
    print L[i], TcC[i], CMax[i], TcChi[i], ChiMax[i], MAtTc[i], CValid[i], ChiValid[i]
}
set print

log_m(x) = log_m_amp + m_slope*x
log_m_amp = -0.1
m_slope = -0.125
fit log_m(x) "resultsLoop/FSS_peaks.dat" using (log($1)):(log($6)) via log_m_amp,m_slope
beta_over_nu = -m_slope

print sprintf("gamma/nu = %.6f", gamma_over_nu)
print sprintf("beta/nu  = %.6f", beta_over_nu)
print "Mides valides per als pics c*:"
do for [i=1:N] { if (CValid[i]) { print L[i] } }
print "Mides valides per als pics chi* i gamma/nu:"
do for [i=1:N] { if (ChiValid[i]) { print L[i] } }
print "Mides incloses per a m(Tc): 32, 48, 64, 92, 128, 256"

# Gràfics dels ajustos dels pics, amb els màxims de vora marcats sense ajust.
set terminal pngcairo size 1500,900 enhanced
set output "resultsLoop/FSS_c_peaks.png"
set multiplot layout 2,3 title "Pics de c*(T) i ajustos parabòlics"
do for [i=1:N] {
    FILE = DATA[i]
    set title sprintf("L=%d; Tc=%.5f", L[i], TcC[i])
    set xlabel "T*"
    set ylabel "c*"
    set grid
    if (CValid[i]) {
        aC = CA[i]
        bC = CB[i]
        cC = CC[i]
        CENTER = CCenter[i]
        cfit_plot(x) = aC*(x-CENTER)**2+bC*(x-CENTER)+cC
        plot [CENTER-CWindow[i]:CENTER+CWindow[i]] FILE using 2:($5/($1*$2*$2)) with points pointtype 7 title "c*(T)", cfit_plot(x) with lines linewidth 2 title "Paràbola"
    } else {
        plot FILE using 2:($5/($1*$2*$2)) with points pointtype 7 title "c*(T)"
    }
}
unset multiplot
unset output

set output "resultsLoop/FSS_chi_peaks.png"
set multiplot layout 2,3 title "Pics de chi*(T) i ajustos parabòlics"
do for [i=1:N] {
    FILE = DATA[i]
    set xlabel "T*"
    set ylabel "chi*"
    set grid
    if (ChiValid[i]) {
        aChi = ChiA[i]
        bChi = ChiB[i]
        cChi = ChiC[i]
        CENTER = ChiCenter[i]
        chifit_plot(x) = aChi*(x-CENTER)**2+bChi*(x-CENTER)+cChi
        set title sprintf("L=%d; Tc=%.5f", L[i], TcChi[i])
        plot [CENTER-ChiWindow[i]:CENTER+ChiWindow[i]] FILE using 2:($7/($1*$2)) with points pointtype 7 title "chi*(T)", chifit_plot(x) with lines linewidth 2 title "Paràbola"
    } else {
        set title sprintf("L=%d; pic fora d'interval", L[i])
        plot FILE using 2:($7/($1*$2)) with points pointtype 7 title "chi*(T)"
    }
}
unset multiplot
unset output

# Extrapolació de Tc i regressions log-log dels exponents.
set output "resultsLoop/FSS_critical_exponents.png"
set multiplot layout 1,3 title "Estimació del punt crític i exponents crítics"
set xlabel "1/L"
set ylabel "T pic"
set title "T_c(L), nu=1"
set grid
plot [0:1.0/L[1]] C_PEAK_FILE using (1.0/$1):2 with points pointtype 7 title "Pics c*", CHI_PEAK_FILE using (1.0/$1):2 with points pointtype 5 title "Pics chi*", tc_c(x) with lines title "Ajust c*", tc_chi(x) with lines title "Ajust chi*"

set logscale xy
set xlabel "L"
set ylabel "chi*_max"
set title sprintf("gamma/nu = %.3f", gamma_over_nu)
set grid
plot CHI_PEAK_FILE using 1:3 with points pointtype 7 title "chi*_max", exp(log_chi_amp)*x**gamma_over_nu with lines title "L^(gamma/nu)"

set xlabel "L"
set ylabel "|m|(Tc)"
set title sprintf("beta/nu = %.3f", beta_over_nu)
set grid
plot "resultsLoop/FSS_peaks.dat" using 1:6 with points pointtype 7 title "|m|(Tc)", exp(log_m_amp)*x**m_slope with lines title "L^(-beta/nu)"
unset logscale
unset multiplot
unset output
