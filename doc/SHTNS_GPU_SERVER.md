# Sphere2D GPU: kurulum ve doğrulama

## Sunucuda derleme

Bu yol NVIDIA GPU, sürücü ve CUDA Toolkit gerektirir. Önce sunucuna uygun
MULE platformunu `source ./activate.sh PLATFORM_ADI` ile yükle. GCC/Clang
host derleyicisi de kullanılabilir; SHTns CUDA desteği, SWEET'in GPU
seçeneğinden ayrı olarak kurulmalıdır. CUDA ile uyumlu host derleyici sürümü seç.

```bash
# Kaynak ağacının kökünde, MULE ortamı etkinleştirildikten sonra:
export CUDA_PATH=/usr/local/cuda  # Sunucudaki gerçek Toolkit yolu
export PATH="$CUDA_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$CUDA_PATH/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

cd local_software
SWEET_SPHERE2D_GPU=enable ./install_shtns.sh FORCE
cd ..

scons --program=programs/PDE_SWESphere2D \
  --sphere2d-gpu=enable --threading=off \
  --rexi-thread-parallel-sum=disable --parallel-sdc-par-model=off
```

SHTns 3.6 kurulumu `libshtns_cuda.a` ve `libshtns_cuda_omp.a` üretir.
SWEET tek-thread GPU yolunda ilk arşivi, ayrıca cufft/nvrtc/cudart/cuda
kütüphanelerini bağlar. Eksik Toolkit veya arşiv açıklayıcı hata üretir.
Driver stub dizinini LD_LIBRARY_PATH içine koyma. GPU erişimi için kümede
ayrılan bir GPU düğümünde çalıştır; derleme düğümünde GPU bulunması şart değildir.

CPU derlemesi `--sphere2d-gpu=disable` kullanır. GPU binary adında `_spgpu`
bulunur; CPU ve GPU çıktıları birbirinin üzerine yazılmaz. SCons kaynak dosya
listesi güncellendiğinden mevcut binary yerine yeniden derlenen çıktıyı kullan.

## Dönüşüm seçimi

- GPU derlemesinde parametresiz DataSpectral dönüşümleri GPU kullanır.
- Açık `false`, GPU derlemesinde de CPU dönüşümünü seçer.
- Açık `true`, CPU derlemesinde hata verir; sessiz CPU geçişi yapılmaz.
- Operators dönüşümleri derleme seçimine göre CPU veya GPU kullanır.
- GPU planı theta/latitude-contiguous grid ile kurulur; nlat 4'ün katı olmalıdır.
- Tek SHTns GPU planına eşzamanlı dönüşüm yaptırılmaz. Bu nedenle thread,
  paralel REXI toplamı ve paralel SDC dönüşüm seçenekleri GPU modunda reddedilir.
- Hesaplamanın geri kalanı CPU'dadır. Her GPU dönüşümünde geçici bellek,
  H2D/D2H kopyaları ve senkronizasyon kullanılır; hızlanma ayrıca ölçülmelidir.

## Doğruluk kontrolleri

```bash
python3 tests/test_sphere2d_gpu_options.py

# CPU regression binary:
scons --program=tests/core_sphere2d_backend \
  --sphere2d-gpu=disable --threading=off --parallel-sdc-par-model=off

# GPU regression binary (GPU düğümünde çalıştır):
scons --program=tests/core_sphere2d_backend \
  --sphere2d-gpu=enable --threading=off \
  --rexi-thread-parallel-sum=disable --parallel-sdc-par-model=off
```

Üretilen `build/tests/core_sphere2d_backend_COMP...` binary'lerini çalıştır.
Başarılı sonuç `PASS:` ile başlar. Test, açık CPU ve varsayılan backend
sonuçlarını, kompleks grid dönüşümünü, truncation ve skaler/vektör round-trip
sonuçlarını karşılaştırır. GPU testinde varsayılan yol gerçek cu_* dönüşümüdür.

Kısa simülasyon için yeniden derlenen `_spgpu` binary'sini ayrı bir çalışma
klasöründen şu parametrelerle çalıştır:

```bash
/path/to/PDE_SWESphere2D_COMP..._spgpu... \
  --benchmark-name=galewsky '--timestepping-method=ERK(ln,order=2)' \
  -M=32 --dt=30 -t=60 -o=60 --instability-checks=1
```

Önce doğruluk testi, ardından kısa simülasyon ve CPU/GPU hata karşılaştırması
geçmelidir. Gerçek GPU performansı bu kontrollerden ayrı ölçülür.

## Yerel doğrulamanın sınırı

Düzeltmeler Apple Silicon üzerinde gerçek CPU SHTns ile ve sahte CUDA runtime
ile sınanır. Mock kontrolü device pointer akışını, CPU/GPU seçimini ve bellek
temizliğini inceler; gerçek CUDA derlemesi, CUDA ABI uyumu, GPU sayısal doğruluğu
veya hızlanması için kanıt değildir. NVIDIA sunucusunda yukarıdaki testler gerekir.

MULE modül yükleyicisinin mevcut sürümü Python 3.15'te kaldırılan load_module
API'sini kullanıyor; bu değişiklik kapsamında Python 3.14 ile kontrol edildi.
