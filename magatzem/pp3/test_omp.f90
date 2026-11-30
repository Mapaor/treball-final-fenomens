program test_omp
  use omp_lib
  implicit none
  !$omp parallel
    print *, "Hola des d'un thread"
  !$omp end parallel
end program

! Compilar amb:
! gfortran -O3 -fopenmp test_omp.f90 -o test_omp.exe
! Executar amb:
! $env:OMP_NUM_THREADS = "4"
! \test_omp.exe

! O3 vol dir molta optimització (més temps de compilació, menys d'execució)
