# Methodology — Türkçe taslak

> Bu dosyayı istediğiniz gibi değiştirin. Bitince haber verin; son halini İngilizceye çevirip `main.tex` içindeki **Methodology** bölümüne yerleştireceğim.
> Hedef uzunluk: ~1 sayfa (bir sütun ya da biraz fazlası). Değerlendirme protokolü (aynı test seti, 30 seed, Wilcoxon) **Experimental Evaluation** bölümünde anlatılacak, burada değil.

## 1. Yaklaşımın türü

- Bu projede yeni bir makine öğrenmesi yöntemi geliştirmiyoruz. Mevcut ve yaygın kullanılan regresyon yöntemlerini kullanarak bir **değerlendirme çalışması** yapıyoruz.
- Katkımız yöntemde değil, değerlendirme tasarımında: modelleri bir şehirde eğitip başka bir şehirde test ediyoruz ve aynı test örnekleri üzerinde şehir içi ve şehirler arası performansı karşılaştırıyoruz.

## 2. Model: Ridge regresyonu

- Temel modelimiz Ridge regresyonudur . Ridge, doğrusal regresyona katsayıların büyüklüğünü cezalandıran bir L2 terimi ekler:

  $$\hat{\mathbf{w}} = \arg\min_{\mathbf{w}} \; \lVert \mathbf{y} - X\mathbf{w} \rVert_2^2 + \alpha \lVert \mathbf{w} \rVert_2^2$$

  Burada $\mathbf{y}$ LST değerleri, $X$ özellik matrisi, $\alpha$ ise düzenlileştirme (regularization) katsayısıdır.
- Ridge'i seçmemizin nedenleri: basit ve yorumlanabilir bir doğrusal model olması, katsayıları üzerinden özelliklerin etkisinin incelenebilmesi ve proposal'da belirlediğimiz Random Forest karşılaştırması için bir referans oluşturması.

## 3. İki veri seti

Çalışmada birbirini tamamlayan iki veri seti kullanıyoruz (ayrıntılar, sahne tarihleri ve satır sayıları Experimental Evaluation → Datasets kısmında verilecek):

- **Ana veri seti (2024–2025):** Her şehir için şehir merkezini çevreleyen **dairesel bir alan** seçilmiş ve bu alan grid hücrelerine bölünmüştür. Her hücre için NDVI, NDBI, albedo ve LST değerleri hücre içindeki piksellerin ortalaması olarak hesaplanmıştır. Bu veri seti urban/rural ayrımı yapmadan bölgenin tamamını kapsar; iki şehrin sahneleri aynı tarihlerde çekilmiştir.
- **İkinci veri seti (2021):** Her şehirde **şehir (urban)** ve **kırsal (rural)** olarak etiketlenmiş belirli alanlardan alınmış piksellerden oluşur. Her şehir için bir kış ve bir yaz sahnesi vardır; yaz sahneleri iki şehirde farklı tarihlerde çekilmiştir. Bu veri seti, sonuçların farklı bir örnekleme biçiminde ve farklı çekim tarihlerinde de geçerli olup olmadığını test etmemizi sağlar.

## 4. Girdiler ve ön işleme

- **Albedo:** Albedo doğrudan uydu ürünü değildir; Landsat 8 yüzey yansıtıcılığı (surface reflectance) bantlarından ön işleme aşamasında hesaplanmıştır. Ana veri setinde bu hesaplama Google Earth Engine'deki ön işleme sırasında yapılmıştır. 2021 veri setinde albedo dosyada bulunmadığı için aynı bantlardan Liang (2001) formülüyle biz hesapladık:

  $$\text{albedo} = 0.356\,\rho_2 + 0.130\,\rho_4 + 0.373\,\rho_5 + 0.085\,\rho_6 + 0.072\,\rho_7 - 0.0018$$

  Burada $\rho_i$, Landsat 8 OLI'nin $i$. bandının yüzey yansıtıcılığıdır (B2: mavi, B4: kırmızı, B5: yakın kızılötesi, B6 ve B7: kısa dalga kızılötesi). Yansıtıcılığı [0, 1] aralığının dışında kalan 49 piksel geçersiz kabul edilip çıkarılmıştır.
- **Sayısal özellikler:** NDVI, NDBI ve albedo. Bu özellikler standartlaştırılır (ortalama 0, standart sapma 1). Standartlaştırma parametreleri yalnızca eğitim verisinden hesaplanır; şehirler arası testte de modelin eğitildiği şehrin parametreleri kullanılır.
- **Kategorik özellik:** Uydu çekim tarihi (ana veri setinde) ya da mevsim (2021 veri setinde) one-hot kodlanır. Bu özellik, o günün genel hava koşullarından kaynaklanan sıcaklık seviyesini modelin öğrenmesini sağlar.
- Tüm adımlar scikit-learn (Pedregosa ve ark., 2011) ile tek bir pipeline içinde uygulanır.

## 5. Veri bölme ve hiperparametre seçimi

- Veri **grid hücresi bazında** %60 eğitim, %20 doğrulama (validation) ve %20 test olarak bölünür. Aynı hücrenin farklı tarihlerdeki gözlemleri her zaman aynı sette yer alır. Böylece model, test setindeki bir hücreyi başka bir tarihten "ezberleyemez".
- 2021 veri setinde grid hücresi yerine piksel konumu (boylam, enlem) grup olarak kullanılır.
- $\alpha$ değeri $10^{-3}$ ile $10^{4}$ arasında logaritmik olarak dağılmış 50 değer içinden, doğrulama setindeki RMSE'yi en aza indiren değer olarak seçilir.
- Seçilen $\alpha$ ile son model eğitim ve doğrulama verisi birlikte kullanılarak yeniden eğitilir. Test setine bu süreçte hiç dokunulmaz.

## 6. Mevsime ayrı modeller (2021 veri seti)

- 2021 veri setinde yaz ve kış arasında yaklaşık 30 °C fark vardır ve yüzey özelliklerinin LST ile ilişkisi mevsime göre değişir (örneğin NDVI–LST korelasyonu yazın yaklaşık −0.5, kışın yaklaşık −0.1).
- İki mevsim için tek bir model kullanıldığında kış tahminleri neredeyse hiç bilgi taşımadığı için (kış R² ≈ 0) her mevsim için ayrı bir Ridge modeli eğitilir.

## 7. Sonraki aşamada eklenecek modeller

- **Ortalama sıcaklık baseline'ı:** Eğitim verisindeki ortalama LST'yi tahmin eden basit bir model. Diğer modellerin gerçekten bir şey öğrenip öğrenmediğini göstermek için kullanılacak.
- **Random Forest:** Doğrusal olmayan ilişkileri yakalayabilen bir model. Hipotezimizdeki "RF, Ridge'den daha iyi olacak" iddiasını test etmek için kullanılacak. Aynı özellikler, aynı split ve aynı test örnekleri kullanılacak.

## Notlar (çeviriye dahil edilmeyecek)

- Denklem LaTeX'te düzgün görünecek; burada da aynı denklemi kullandım.
- "Kış R² ≈ 0" ve korelasyon değerleri notebook sonuçlarından (2021 verisi, seed 42). Experimental Evaluation'da tablo olarak da verilecek.
- **Kontrol edin (1):** Ana veri setinde albedo GEE'de hangi formülle hesaplandı? Liang formülü değilse 4. kısımdaki cümleyi düzeltin. (Bazı kaynaklar aynı formülü katsayıların toplamına, yani 1.016'ya bölerek kullanır; Ridge sonuçlarını etkilemez.)
- **Kontrol edin (2):** Dairesel alanın yarıçapı ve merkezi ile grid hücresi boyutu kaç? Biliyorsanız 3. kısma ekleyin; raporda somut sayı olması iyi olur.
- **Kontrol edin (3):** 2021 verisindeki urban ve rural alanlar nasıl belirlendi (elle çizilmiş poligonlar mı, bir arazi örtüsü haritası mı)? Biliyorsanız 3. kısma bir cümle ekleyin.
- İki veri setinin ayrıntılı tanıtımı (tablo ile) Experimental Evaluation → Datasets kısmında olacak; burada sadece kısa bir genel bakış var.
