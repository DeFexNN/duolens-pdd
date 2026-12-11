# Пошук за фотографією

## Глобальний пошук

`search_by_image` і `search_by_image_url` повертають `list[Product]` із каталогу вибраного провайдера. У досліджених матеріалах Pinduoduo та Jinbao не вдалося підтвердити публічний RPC для такого пошуку. OT Commerce описує пошук за фото у своєму каталозі Pinduoduo. Його покриття залежить від доступного асортименту та договору облікового запису. Платний пошук з реальним ключем тут не перевірявся. [Pinduoduo](https://open.pinduoduo.com/) · [Jinbao](https://jinbao.pinduoduo.com/) · [Можливості OT Commerce](https://otcommerce.com/pinduoduo-api-dropshipping/) · [Умови сервісу](https://otcommerce.com/documents-terms/)

1. Отримайте instance key OT Commerce з доступом до каталогу Pinduoduo та пошуку за фото.
2. Вкажіть `PDD_IMAGE_SEARCH_PROVIDER=otapi` і `PDD_IMAGE_SEARCH_API_KEY` у середовищі або `.env`. Для стандартного шлюзу залиште `PDD_IMAGE_SEARCH_BASE_URL` порожнім. Базовий URL приватного шлюзу має включати шлях до JSON API.
3. Передайте URL через `client.search_by_image_url(url, limit=30)`. SDK перевірить доступність, розмір і формат зображення. OT Commerce отримує вихідний URL разом із query string. Використовуйте зображення, які можна передати за умовами вашого договору.
4. Для локальних файлів встановіть `pip install -e '.[image-upload]'`, задайте `PDD_IMAGE_UPLOAD_BUCKET` та надайте процесу стандартні AWS credentials і регіон вашого бакета. Потрібні права PutObject, GetObject та DeleteObject на префікс `pdd-image-search/`. Для версійованого бакета додатково потрібні GetObjectVersion і DeleteObjectVersion. Після цього працює `client.search_by_image("product.webp", limit=30)`.

SDK розпізнає JPEG, PNG і WebP за вмістом. Підходять шлях, `bytes`, `BytesIO`, PIL Image або публічний HTTP(S) URL. Для файлів і URL обмеження SDK становить 12 MiB і 20 млн пікселів. SDK перевіряє кожен редирект, застосовує орієнтацію EXIF, зменшує довшу сторону до 1600 пікселів та готує JPEG без метаданих. S3 отримує цей JPEG. Підписаний GET URL дійсний до 15 хвилин, а після завершення пошуку SDK видаляє об’єкт. Для прибирання після зупинки процесу налаштуйте правило lifecycle на тимчасовому префіксі. Власний бекенд може реалізувати `ImagePublisher.publish(jpeg)` як асинхронний контекстний менеджер з тимчасовим URL. [AWS S3 presigned URLs](https://docs.aws.amazon.com/boto3/latest/guide/s3-presigned-urls.html)

Адаптер надсилає форму через POST на `https://otapi.net/service-json/BatchSearchItemsFrame`. XML містить `Provider=Pinduoduo` і `ImageUrl`. Користувацька сесія для пошуку опціональна. Для instance key з додатковим секретом створіть `OTAPIImageSearchProvider(api_key, secret=secret)` та передайте його як `image_provider`; після використання закрийте його методом `aclose()`. Код пагінації використовує зміщення елементів та розмір порції. Підтримані параметри фільтрації — `min_price`, `max_price`, `category_id`, `brand_id`, `shop_id`, `min_sales`, `max_sales`, `min_shop_rating`. Сумісність комбінацій визначає OT Commerce. Фільтри поза цим набором породжують `FeatureNotSupportedError`. [Опис методу та приклади результатів](https://docs.otapi.net/en/Documentations/Method/BatchSearchItemsFrame) · [Провайдери OT API](https://docs.otapi.net/en/Documentations/Method/GetProviderInfo) · [Підпис](https://docs.otapi.net/en/Documentations/Description/MethodSignature) · [Сесії](https://docs.otapi.net/en/Documentations/Description/Sessions)

OT Commerce повертає власні ідентифікатори. Для переходу на маркетплейс використовуйте `Product.url`, якщо він присутній. Оригінальна структура ціни залишається в `raw_data["Price"]`. Визначення ціни конкретного SKU вимагає окремих даних. Приклади відповіді не встановлюють числової оцінки подібності, тому OT API зберігає порядок провайдера і повертає `similarity_score=None`. Власний адаптер може передати документовані оцінки в цьому полі, тоді SDK відсортує результати за спаданням.

## Локальний каталог

`LocalCatalogIndex` індексує по одному зображенню для кожної пари `(source, id)` у пам’яті поточного процесу. Пошук перебирає лише додані записи. Кожен результат має косинусну подібність, обчислену з нормалізованих векторів. Для оцінки збігу SKU порівнюйте також модель, комплектацію та характеристики. [Пошук зображень у Sentence Transformers](https://sbert.net/examples/sentence_transformer/applications/image-search/README.html)

```bash
pip install -e '.[clip]'
```

```python
from pinduoduo.models import Product
from pinduoduo.providers.image_search import ClipEncoder, LocalCatalogIndex

# При першому створенні бібліотека може завантажити ваги моделі.
# Для автономного запуску передайте шлях до локальної моделі.
index = LocalCatalogIndex(ClipEncoder())
record = Product(id="catalog-101", title="Клавіатура", source="local_inventory")
index.add(record, "catalog/keyboard.jpg")

for match in index.search("query.png", limit=5):
    print(match.id, match.similarity_score)
```

Для іншої моделі передайте функцію `PIL.Image.Image -> Sequence[float]`. Усі вектори індексу повинні мати однакову розмірність. Локальна перевірка використовує детермінований encoder, окремо від важких ваг CLIP. Щоб самостійно виконати платний integration-тест OT Commerce, задайте в середовищі `PDD_RUN_IMAGE_INTEGRATION=1`, `PDD_IMAGE_SEARCH_API_KEY`, `PDD_TEST_IMAGE_URL` і запустіть `pytest -m integration tests/test_images.py`.
