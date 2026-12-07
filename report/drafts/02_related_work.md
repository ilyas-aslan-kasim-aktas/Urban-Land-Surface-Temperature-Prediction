# Related Work — Türkçe taslak

> Bu dosyayı istediğiniz gibi değiştirin. Bitince haber verin; son halini İngilizceye çevirip `main.tex` içindeki **Related Work** bölümüne yerleştireceğim.
> Hedef uzunluk: ~yarım sayfa (2–3 paragraf).

## 1. Mekânsal regresyon ile LST modelleme

- Ismaila ve ark. (2023), Nijerya'nın Yola şehrinde LST'yi Landsat 8 ve SRTM rakım verisiyle (30 m) modellemiştir.
- Açıklayıcı değişken olarak NDBI, NDVI, MNDWI (su indeksi), albedo ve rakım kullanılmıştır.
- Yakın piksellerin birbirine benzemesinden (mekânsal otokorelasyon) kaynaklanan sorunu ele almak için klasik regresyon yerine spatial lag ve spatial error modelleri kullanılmış, modeller 5-fold çapraz doğrulama ile değerlendirilmiştir.
- Bu çalışma, mekânsal bağımlılığın LST modellemesinde göz ardı edilmemesi gerektiğini gösteriyor. Biz de bu yüzden veriyi grid hücresi bazında bölüyoruz.

## 2. Yorumlanabilir makine öğrenmesi ile LST modelleme

- Hoang ve ark. (2025), Vietnam'ın Da Nang şehir merkezinde Landsat 8 verisiyle 2014, 2019 ve 2024 yıllarının kurak mevsimi için LST'yi modellemiştir.
- Yapı yoğunluğu, yeşil alan yoğunluğu, NDVI, NDBI, su indeksi, kıyıya/nehre uzaklık ve topoğrafya gibi 12 değişken kullanılmıştır.
- LightGBM, Random Forest, SVM ve derin sinir ağı karşılaştırılmış; en iyi model LightGBM olmuş ve R² değerleri 0.85–0.92 arasında çıkmıştır.
- SHAP analizine göre LST'yi en çok yapı yoğunluğu ve yeşil alan yoğunluğu etkilemektedir.
- Ancak model tek bir şehirde eğitilip yine aynı şehirde test edilmiştir; başka bir şehre aktarılabilirliği incelenmemiştir.

## 3. Şehirler arası aktarılabilirlik

- Zaki ve ark. (2026), LST'yi 30 m'den 10 m çözünürlüğe indirgeyen (downscaling) bir yöntemin farklı iklim bölgelerindeki 16 şehirde ne kadar aktarılabilir olduğunu incelemiştir.
- Bu çalışma, LST modellerinin farklı şehirlere aktarılabilirliğinin güncel bir araştırma konusu olduğunu gösteriyor. *(Makalenin tam metnine erişemedik; sonuçları hakkında yorum yapmıyoruz.)*

## 4. Bizim çalışmamızın farkı

- İncelenen çalışmaların çoğu modeli tek bir şehirde eğitip yine aynı şehirde test etmektedir.
- Bizim çalışmamız ise modeli bir şehirde eğitip daha önce görmediği başka bir şehirde test ediyor, deneyi iki yönde (Ankara → Konya ve Konya → Ankara) tekrarlıyor ve uydu çekim tarihinin sonuçlara etkisini de inceliyor.

## Notlar (çeviriye dahil edilmeyecek)

- Hoang ve ark. sayıları makalenin özetinden alındı (R² 0.85 / 0.92 / 0.91). Makalede birkaç iç tutarsızlık var (tarih aralıkları, 2019 RMSE değerleri); bu yüzden sadece özetteki R² değerlerini kullandık.
- Zaki ve ark. (2026) makalesini üniversite ağından açabilirseniz özetini paylaşın; 3. paragrafı gerçek bulgularıyla güçlendirebiliriz.
- Ismaila ve ark. (2023) bir yöntem makalesi, sayısal sonuç vermiyor; bu yüzden sayı yazmadık.
