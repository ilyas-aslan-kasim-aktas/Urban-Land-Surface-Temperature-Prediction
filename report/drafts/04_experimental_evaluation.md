# Experimental Evaluation — Türkçe taslak

> Bu dosyayı istediğiniz gibi değiştirin. Bitince haber verin; son halini İngilizceye çevirip `main.tex` içindeki **Experimental Evaluation** bölümüne yerleştireceğim.
> Hedef uzunluk: ~2.5 sayfa (tablolar ve grafik dahil; tablolar zaten yaklaşık 1 sayfa tutuyor, yani metin ~1.5 sayfa).
> Tablo ve şekil numaraları LaTeX'te otomatik verilecek; burada adlarıyla anıyorum (Tablo "data", "main", "2021", "uhi"; Şekil "box").

## 1. Veri setleri (Datasets)

- Tüm veriler Landsat 8 Collection 2 Level-2 ürünlerinden Google Earth Engine (Gorelick ve ark., 2017) ile hazırlanmıştır. İki veri setinin özeti Tablo "data"da verilmiştir.
- **Ana veri seti:** 2024 ve 2025 yazlarından 6 sahne (21 Haziran, 31 Temmuz, 16 Ağustos 2024; 24 Haziran, 10 Temmuz, 11 Ağustos 2025). İki şehir aynı Landsat yörüngesinde olduğu için sahneler aynı günlerde çekilmiştir. Geçerli piksel oranı %95'in altında olan hücre-tarih kayıtları çıkarılmıştır. Filtrelemeden sonra Ankara'da 496 hücre (2.953 kayıt), Konya'da 499 hücre (2.961 kayıt) kalmıştır.
- **2021 veri seti:** Her şehir için bir kış (5 Şubat 2021, iki şehirde aynı gün) ve bir yaz sahnesi (Ankara 31 Temmuz, Konya 29 Haziran 2021 — farklı günler). Ankara'da 11.765, Konya'da 17.063 piksel bulunmaktadır.

## 2. Değerlendirme yöntemi (Evaluation protocol)

- **Metrikler:** RMSE, MAE ve R². RMSE ve MAE °C cinsindendir.
- **Şehir içi ve şehirler arası karşılaştırma:** Her iki şehir aynı rastgele tohum (seed) ile bölünür ve her şehir için bir model eğitilir. Ardından her şehrin test setinde hem o şehrin kendi modeli (şehir içi) hem de diğer şehrin modeli (şehirler arası) değerlendirilir. Böylece iki model **aynı test örnekleri** üzerinde karşılaştırılır ve aradaki fark yalnızca modelin hangi şehirde eğitildiğinden kaynaklanır. Deney iki yönde yapılır.
- **Tekrarlı bölme:** Sonuçların tek bir rastgele bölmeye bağlı olmadığını göstermek için deney ana veri setinde 30, 2021 veri setinde 10 farklı seed ile tekrarlanır.
- **İstatistiksel test:** Test setindeki her grid hücresi için iki modelin ortalama kare hatası hesaplanır ve şehirler arası modelin daha kötü olup olmadığı tek yönlü eşleştirilmiş Wilcoxon işaretli sıralar testi (Wilcoxon, 1945) ile sınanır. Aynı hücrenin farklı tarihleri birbirinden bağımsız olmadığı için test hücre düzeyinde yapılır.
- **2021 veri seti için ek analizler:** Sonuçlar mevsim bazında ve urban/rural pikseller için ayrı ayrı raporlanır. Ayrıca modellerin test şehrindeki urban − rural ortalama sıcaklık farkını ne kadar doğru tahmin ettiği incelenir.

## 3. Ön sonuçlar (Preliminary results)

### 3.1 Ana veri seti

- Tablo "main" ve Şekil "box", 30 farklı bölmenin sonuçlarını göstermektedir.
- Şehir içi RMSE Ankara'da 2.03 ± 0.10 °C, Konya'da 2.16 ± 0.12 °C'dir. Model diğer şehre uygulandığında RMSE Ankara test setinde 2.53 °C'ye, Konya test setinde 2.48 °C'ye yükselmektedir.
- Ortalama artış Ankara'da +0.50 °C, Konya'da +0.32 °C'dir ve **30 bölmenin tamamında** şehirler arası model daha kötü sonuç vermiştir.
- Etki asimetriktir: Konya'da eğitilen model Ankara'ya daha zayıf aktarılmaktadır. Hücre bazında Wilcoxon testi Ankara test setinde anlamlıdır (p < 0.001), Konya test setinde ise anlamlı değildir (p = 0.20); yani Ankara modelinin Konya'daki düşüşü daha küçüktür ve hücreler arasında daha az tutarlıdır.

### 3.2 2021 veri seti: çekim tarihinin etkisi

- Tablo "2021", mevsim bazında sonuçları göstermektedir.
- **Kışın** (iki şehirde aynı gün çekilmiş) şehirler arası düşüş çok küçüktür: yaklaşık +0.05 °C.
- **Yazın** (farklı günlerde çekilmiş) düşüş yaklaşık **+0.9 °C**'dir ve Ankara'da şehirler arası R² negatife (−0.30) düşmektedir; yani model ortalamayı tahmin etmekten bile kötü sonuç vermektedir.
- Yazdaki hatanın büyük kısmı sabit bir kaymadan (bias) gelmektedir: Konya modeli Ankara'yı ortalama 2.6 °C daha serin, Ankara modeli Konya'yı 2.6 °C daha sıcak tahmin etmektedir. Bu kayma çıkarıldığında şehirler arası RMSE şehir içi düzeye inmektedir (Ankara: 4.13 → yaklaşık 3.25, şehir içi 3.24; Konya: 4.49 → yaklaşık 3.66, şehir içi 3.66).
- Bu sonuç, mekânsal desenin (hangi bölgenin daha sıcak olduğu) şehirler arasında iyi aktarıldığını, ancak sahneye özgü sıcaklık seviyesinin aktarılamadığını göstermektedir. Ana veri setinde düşüşün küçük görünmesinin nedeni de iki şehrin sahnelerinin aynı günlerde çekilmiş olmasıdır.
- Not: 2021 verisinde iki mevsim birlikte değerlendirildiğinde R² yaklaşık 0.96 çıkmaktadır, ancak bu değer neredeyse tamamen yaz–kış farkından kaynaklanır. Bu yüzden mevsim içi metrikleri raporluyoruz. Mevsim içinde R² yazın 0.20–0.42, kışın 0.12–0.13 civarındadır; piksel düzeyindeki veri grid ortalamalarına göre daha gürültülüdür.

### 3.3 Şehirleşmenin sıcaklık üzerindeki etkisi

- Tablo "uhi", test setinde gözlenen ve modellerin tahmin ettiği urban − rural sıcaklık farkını göstermektedir.
- **Konya'da** yazın şehir kırsaldan 1.67 °C daha sıcaktır ve iki model de bu farkı doğru tahmin etmektedir (+1.76 ve +1.69 °C).
- **Ankara'da** ise şehir kırsaldan 3.06 °C daha **serindir**, ancak iki model de küçük bir pozitif fark tahmin etmektedir (+0.23 ve +0.28 °C). Ankara'da kırsal alanların NDVI'ı daha yüksek olmasına rağmen daha sıcaktır; bu fark NDVI, NDBI ve albedo ile açıklanamamaktadır.
- Bu sonuç, şehirleşmenin sıcaklık üzerindeki etkisinin şehre özgü olduğunu ve şehirler arası genellemeyi sınırlayan yapısal bir faktör olduğunu göstermektedir.

## 4. Tartışma ve sonraki adımlar (Discussion and next steps)

- **Özet:** Ridge modelleri şehir içinde makul sonuçlar vermektedir ve başka bir şehre uygulandığında performans her durumda düşmektedir. Bu sonuç hipotezimizin ikinci kısmını desteklemektedir. Düşüşün büyüklüğü büyük ölçüde çekim tarihine bağlıdır.
- **Sınırlamalar:** (i) Yalnızca iki şehir incelenmiştir. (ii) Veri hâlâ hücre bazında rastgele bölünmektedir; komşu hücreler eğitim ve test setlerine ayrı düşebileceği için şehir içi sonuçlar biraz iyimser olabilir. (iii) Bu aşamada yalnızca doğrusal bir model kullanılmıştır.
- **Sonraki adımlar:** (i) Ortalama sıcaklık baseline'ı ve Random Forest eklenerek hipotezin ilk kısmı test edilecek. (ii) Mekânsal blok bölme (spatial block split) ile şehir içi sonuçların ne kadar iyimser olduğu ölçülecek. (iii) Sahneye özgü seviye kaymasını düzeltmek için hedef şehirden az sayıda ölçümle kalibrasyon denenecek. (iv) Rakım gibi ek değişkenlerin etkisi incelenecek.

## Notlar (çeviriye dahil edilmeyecek)

- Tüm sayılar `report/tables/` içindeki tablolarla ve notebook sonuçlarıyla aynıdır (ana veri 30 seed, 2021 verisi 10 seed; bias, R² ve urban−rural değerleri seed 42).
- **Kayma çıkarılınca RMSE** değerleri (≈3.25 ve ≈3.66) notebook'ta ayrı bir hücre olarak yok; RMSE² = bias² + (hata std)² ilişkisinden hesaplandı. İsterseniz notebook'a bu hesabı da ekleyebilirim ya da bu cümleyi çıkarabilirsiniz.
- Ana veri setinde "tarih tek başına R² ≈ 0.58 açıklıyor" bulgusu notebook'ta olmadığı için bu taslağa koymadım. Raporda kullanmak isterseniz önce notebook'a ekleyelim.
- Alpha eğrisi grafiği (figures/alpha_curve_ankara.pdf) yer kalırsa eklenebilir; şu an `main.tex` içinde yorum satırı olarak duruyor.
- Bu bölümden sonra geriye sadece **Abstract** kalıyor (4–6 cümle). Onu en son yazmak daha kolay.
