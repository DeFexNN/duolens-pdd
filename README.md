# DuoLens · Pinduoduo SDK

**An independent Python SDK for Pinduoduo product discovery, affiliate reporting and seller operations.**

Python 3.11+ клієнт для підписаних запитів до Pinduoduo Open Platform, пошуку в партнерському каталозі Jinbao та роботи з даними авторизованого магазину. Пакет містить синхронний і асинхронний інтерфейси, CLI та окремі провайдери пошуку за фото.

[Каталог API](docs/API_COVERAGE.md) · [Методи Python](docs/HIGH_LEVEL.md) · [Пошук за фото](docs/IMAGE_SEARCH.md) · [Приклади](examples)

## Встановлення

```bash
git clone https://github.com/DeFexNN/duolens-pdd.git
cd duolens-pdd
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
pdd doctor
```

## Доступ

1. Зареєструйте розробника, створіть застосунок відповідного типу, додайте потрібні API permissions та пройдіть погодження. У консолі застосунку отримайте `client_id` і `client_secret`. Запишіть їх у `PDD_CLIENT_ID` та `PDD_CLIENT_SECRET`. Навіть спільні методи використовують підпис застосунку. [Портал розробника](https://open.pinduoduo.com/) · [Документація протоколу](https://open.pinduoduo.com/application/document/browse?idStr=8EC06C399636041E)
2. Для партнерської роботи зареєструйтеся в Jinbao, прив’яжіть потрібний канал і створіть рекламну позицію. Її ідентифікатор зберігайте в `PDD_PID`. Доступ до пошуку, SKU, партнерських замовлень та статистики визначають права вашого застосунку. [Jinbao](https://jinbao.pinduoduo.com/)
3. Для seller API отримайте згоду продавця через OAuth і задайте `PDD_ACCESS_TOKEN`. Для інструментів DDK OAuth використовуйте affiliate consent і відповідні методи `pdd.ddk.oauth.*`. [OAuth](https://open.pinduoduo.com/application/document/browse?idStr=BD3A776A4D41D5F5)
4. Команда `pdd capabilities` показує налаштовані провайдери й статуси методів. За бажанням укажіть відомі назви scopes через пробіл у `PDD_GRANTED_SCOPES`. Це звіт про локальну конфігурацію. Фактичний доступ визначає шлюз при виклику.

## Пошук та ціна SKU

```python
from decimal import Decimal
from pinduoduo import PinduoduoClient

with PinduoduoClient.from_env() as client:
    products = client.search_by_text(
        "RTX 4060", limit=50, min_price=Decimal("100"), sort="sales_desc"
    )
    for item in products:
        print(item.title, item.min_price, item.currency, item.id)
```

`limit` обмежує кількість унікальних результатів, `page_size` визначає розмір сторінки, `max_pages` обмежує обсяг пошуку. Пошук за брендом перевіряє поле бренду, пошук за точною моделлю звіряє значення характеристики SKU серед кандидатів. Для листингів з аксесуарами ціна від може стосуватися чохла або кабелю. `min_price` містить рекламний мінімум. `price` залишається `None`, якщо джерело не встановлює ціну конкретного товару. Виберіть відповідну комплектацію через `get_product_skus(item.id)`, потім передайте її ідентифікатор у `get_product_price(item.id, sku_id=...)`. Групова, звичайна, партнерська й купонна величини мають окремі поля. Купони залежать від кошика, строків і права покупця. Грошові значення SDK використовують `Decimal` у базових одиницях валюти.

DDK приймає непрозорий `goods_sign`, seller API — числовий `goods_id` свого магазину, а OT Commerce використовує власні ідентифікатори. Зберігайте `source` разом із `id`. Вкладений `raw_data` містить вихідний запис провайдера. Виклик `call` повертає повну відповідь шлюзу.

## Асинхронний клієнт і універсальний RPC

```python
from pinduoduo import AsyncPinduoduoClient


async def search():
    async with AsyncPinduoduoClient.from_env() as client:
        return await client.call(
            method="pdd.ddk.goods.search",
            params={"keyword": "机械键盘"},
        )
```

Методи в таблиці read-only працюють через `client.call`. Для операцій запису й нових методів, яких ще немає в каталозі SDK, використовуйте `client.writes.call(method, params)` або явно передайте `allow_write=True` в універсальний метод. Генерація партнерського посилання доступна через `client.writes.generate_affiliate_link(goods_sign, search_id=...)`. Для параметра типу FILE передавайте `UploadFile(filename, content, content_type)` з пакета `pinduoduo`. Для нового RPC з особливим шлюзом можна задати JSON-мапу `PDD_GATEWAY_OVERRIDES` зі значеннями `router`, `ark`, `upload`.

SDK підписує значення параметрів у UTF-8, сортує їх за ключем і розраховує uppercase MD5 із секретом на обох кінцях. Відповіді HTTP та API мають окремі типи винятків. Записи виконуються одноразово. Після тайм-ауту запису перевірте стан операції через відповідний read API. Для читання підтримуються пул з’єднань, TTL-кеш у пам’яті клієнта, обмеження частоти й паралельності, повтори транзитних HTTP-помилок із jitter та Retry-After. Конкретні квоти залежать від застосунку і методу. Значення за замовчуванням у `.env.example` належать SDK. Для даних, чутливих до часу, як-от залишки чи ціни, задайте потрібний TTL або `PDD_CACHE_ENABLED=false`. Кожен синхронний клієнт належить одному потоку. В активному event loop використовуйте асинхронний клієнт.

## OAuth

`client.oauth.authorization_url(redirect_uri, state, audience="seller")` повертає URL згоди. Згенеруйте випадковий state через `secrets.token_urlsafe(32)`, збережіть його в сесії користувача та зареєструйте callback URI у консолі. У callback викличте `await client.oauth.exchange_code(code, state=returned_state, expected_state=session_state)`. Метод перевіряє state і встановлює access token для цього екземпляра клієнта. Збережіть видані токени та строк дії у своєму сховищі секретів. Для поновлення викличте `await client.oauth.refresh_token(refresh_token)` і збережіть нові значення. Синхронний клієнт має ті самі методи без `await`.

## Пошук за фото

```python
with PinduoduoClient.from_env() as client:
    for product in client.search_by_image("product.jpg", limit=30):
        print(product.title, product.similarity_score, product.url)
```

Глобальний пошук потребує OT Commerce з доступом до Pinduoduo. Для URL достатньо ключа з відповідним дозволом. Локальні файли, bytes, BytesIO та PIL потребують також завантаження через S3 або власний ImagePublisher. Для власного каталогу є окремий `LocalCatalogIndex` і опціональний CLIP. [Інструкція, ліміти розмірів і приклади](docs/IMAGE_SEARCH.md)

## CLI

```bash
pdd search "RTX 4060" --limit 30 --format json
pdd image-search ./product.jpg
pdd product GOODS_SIGN
pdd similar GOODS_SIGN
pdd categories --format csv
pdd shop SHOP_ID
pdd capabilities --format json
pdd doctor
```

## Арбітраж і додаткові джерела

У `pinduoduo.utils.arbitrage` є нормалізація назв, порівняння характеристик, дедуплікація за парою джерело/ідентифікатор і пошук ознак моделі, комплектації, стану, аксесуара чи репліки. Словникові правила розпізнають частину електроніки й повертають знайдені текстові ознаки. Для остаточного зіставлення використовуйте SKU та його характеристики.

`await cny_to_uah(amount, day, NBUCurrencyProvider(http))` з модуля `pinduoduo.utils.currency` отримує офіційний курс за конкретний день і округлює результат до копійок. Для перекладу використовуйте `translate_title(title, DeepLTranslationProvider(http, key), target="uk")`. Провайдер із модуля `pinduoduo.utils.translation` приймає SecretStr та переданий застосунком httpx.AsyncClient. Обидва сервіси викликаються лише за явним зверненням. [API НБУ](https://bank.gov.ua/admin_uploads/article/Instr_API_KURS_VAL_data.pdf) · [DeepL API](https://developers.deepl.com/api-reference/translate/request-translation)

Щоб підключити договірний товарний фід, передайте `catalog_provider=` при створенні клієнта. Протокол `CatalogProvider` має колекцію `features` з назвами підтриманих методів (наприклад, `search_by_barcode`) та coroutine `lookup(feature, arguments)`. SDK передає іменовані аргументи, перевіряє тип результату й використовує офіційні методи для решти операцій. Недоступні функції піднімають `FeatureNotSupportedError`.

## Перевірка

Після встановлення dev-залежностей запустіть `./scripts/check` для локальної перевірки коду, офлайн-тестів і збірки. Для запуску цих перевірок на GitHub збережіть [шаблон GitHub Actions](docs/github-actions.yml) у `.github/workflows/ci.yml`.

```bash
pip install -e '.[dev]'
pytest -q
ruff check .
mypy
PDD_LIVE_TEST=1 pytest -m integration tests/test_integration.py
```

Остання команда виконує підписаний read-only запит часу за налаштованими ключами. Платний тест пошуку за зображенням вмикається окремо. У каталозі дослідження перевірено перелік методів, у тестах — поведінку клієнта з mock-відповідями. Доступ конкретного production-акаунта потребує окремого інтеграційного прогону. [Таблиця покриття API](docs/API_COVERAGE.md) · [Високорівневі методи](docs/HIGH_LEVEL.md)
