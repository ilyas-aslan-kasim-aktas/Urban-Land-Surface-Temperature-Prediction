# Problem Description — Türkçe taslak

> Bu dosyayı istediğiniz gibi değiştirin. Bitince haber verin; son halini İngilizceye çevirip `main.tex` içindeki **Problem Description** bölümüne yerleştireceğim.
> Hedef uzunluk: ~yarım sayfa (2–3 paragraf).

## 1. Problem ve önemi

- Arazi yüzey sıcaklığı (LST), uydu ile ölçülen yüzey sıcaklığıdır.
- Kentlerde bitki örtüsünün azalması ve yapılaşmanın artmasıyla LST yükselir. Bu durum kentsel ısı adası, sağlık riskleri ve enerji tüketimi açısından önemlidir.
- LST, Landsat gibi uydulardan ücretsiz olarak hesaplanabiliyor. Bitki örtüsü (NDVI), yapılaşma (NDBI) ve yüzey yansıtıcılığı (albedo) ile ilişkili olduğu için bu özelliklerden makine öğrenmesiyle tahmin edilebilir.

## 2. Asıl soru: genelleme

- Literatürdeki çalışmaların çoğu modeli tek bir şehirde eğitip yine aynı şehirde test ediyor.
- Ancak şehirlerin kentsel yapısı, iklimi ve uydunun çekim tarihleri farklı. Bu yüzden bir şehirde iyi çalışan bir modelin başka bir şehirde de iyi çalışacağı garanti değil.
- Modeller yeni bir şehirde yeniden eğitilmeden kullanılabilirse, verisi az olan şehirler için de LST tahmini yapılabilir. Bu da şehir planlamasında zaman ve maliyet kazandırır.

## 3. Araştırma sorusu ve hipotez

- **Soru:** Bir şehirde Landsat'tan türetilen özelliklerle eğitilen bir model, daha önce hiç görmediği başka bir şehirde LST'yi ne kadar iyi tahmin edebilir?
- **Çalışma alanı:** Ankara ve Konya. İki şehir birbirine yakın ama kentsel yapıları farklı. *(Şehir seçme gerekçenizi kontrol edin.)*
- **Hipotez:** İlişkiler doğrusal değilse Random Forest, Ridge'den daha iyi sonuç verecek. Ancak iki modelin de başka şehirde performansı düşecek.
- **Bu raporun kapsamı:** Bu aşamada Ridge regresyonu ile şehir içi ve şehirler arası değerlendirme tamamlandı. Random Forest ve baseline sonraki aşamada eklenecek.

## Notlar (çeviriye dahil edilmeyecek)

- Kentsel ısı adası / sağlık / enerji cümlesini bir literatür kaynağıyla desteklemek isterseniz söyleyin, kaynak ekleriz.
