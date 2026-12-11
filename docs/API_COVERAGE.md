# API coverage · 2026-12-11

The official metadata service returned 309 method identifiers across 28 category entries (one empty group). This is the visible catalog at collection time. The method name is also the permission scope reported by the directory. Access labels describe application families. Seller includes specialist service-provider applications. Public denotes shared, signed application APIs. Individual grants, contracts, quota and OAuth requirements depend on the registered application. No authenticated business call was verified for this snapshot. [Official directory](https://open.pinduoduo.com/application/document/api) · [category metadata](https://open-api.pinduoduo.com/pop/doc/category/list).

The Python entry in each row accepts the listed method identifier and a parameter mapping. RPC rows share the HTTPS router. File fields use the upload endpoint and Ark methods use the Ark endpoint where indicated. The explicit interface handles operations with side effects and operations whose replay safety has not been established. Responses preserve the full gateway envelope. [High-level operations](HIGH_LEVEL.md) · [Third-party and local images](IMAGE_SEARCH.md).

## High-level operations

Each RPC links to its documentation. Official reads use Router. Rows marked third-party require an injected licensed catalog. Every row below has unverified live business status. The default image adapter and OAuth endpoints follow the table.

| Python | RPC та документація | Доступ | Реалізація | Межі / необхідні дозволи |
|---|---|---|---|---|
| `search_by_text` | [pdd.ddk.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.search) | affiliate | реалізовано | DDK-асортимент. Підтримує кілька сторінок і list_id. |
| `search_by_model` | [pdd.ddk.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.search)<br>[pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Точний збіг нормалізованого значення атрибута моделі конкретного SKU серед перших candidate_limit кандидатів. Потрібен спеціальний дозвіл DDK SKU. |
| `search_by_brand` | [pdd.ddk.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.search) | affiliate | реалізовано | Ключове слово плюс точний локальний фільтр brand_name. Рядки без бренду відкидаються. |
| `search_by_category` | [pdd.ddk.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.search) | affiliate | реалізовано | Стандартний cat_id з дерева категорій. |
| `search_by_url` | [pdd.ddk.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.search) | affiliate | реалізовано | Підтримуване товарне або партнерське посилання передається як keyword. Неоднозначний результат викликає помилку. |
| `search_by_barcode` | — | third-party | потрібен власний CatalogProvider | У каталозі не підтверджено індекс для глобального пошуку за штрихкодом. |
| `search_similar` | [pdd.ddk.goods.recommend.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.recommend.get) | affiliate | реалізовано | Канал 3, goods_sign_list. Зберігається порядок платформи. |
| `get_recommended_products` | [pdd.ddk.goods.recommend.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.recommend.get) | affiliate | реалізовано | Канал 4, посторінковий offset, limit і list_id. |
| `get_trending_products` | [pdd.ddk.goods.recommend.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.recommend.get) | affiliate | реалізовано | Канал 5, товари з поточного рейтингу продажів DDK. |
| `get_product` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Ідентифікатором DDK є goods_sign. |
| `get_product_details` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | need_sku_info=True потребує окремого дозволу. |
| `get_products_batch` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Окремий detail на кожен унікальний goods_sign. Відновлює порядок вхідних даних і дублікати. |
| `get_product_images` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Головне фото, галерея та мініатюра. |
| `get_product_description` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Партнерський опис goods_desc за наявності. |
| `get_product_skus` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail)<br>[pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | affiliate / seller | реалізовано | SKU у DDK потребують спеціального дозволу. seller=True очікує числовий goods_id авторизованого продавця. |
| `get_product_variants` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail)<br>[pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | affiliate / seller | реалізовано | Ідентифікатор варіанта та виміри специфікації SKU. |
| `get_product_specs` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail)<br>[pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | affiliate / seller | реалізовано | Для DDK атрибути SKU. Для продавця оригінальний goods_property_list. |
| `get_product_price` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail)<br>[pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | affiliate / seller | реалізовано | Результат Price. Вибір sku_id повертає ціни тільки відповідного SKU. У режимі продавця вибір SKU обов’язковий. |
| `get_product_stock` | [pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | seller | реалізовано | seller=True. Повертає кількість по кожному SKU. Для DDK функція недоступна. |
| `get_product_sales` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Ціле значення лише для точного числового sales_tip. Скорочені рядки лишаються в raw_data. |
| `get_product_shipping` | [pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | seller | реалізовано | seller=True. Термін відправлення й ID тарифного шаблону. Розрахунок доставки до України потребує окремого джерела. |
| `get_product_reviews` | — | third-party | потрібен власний CatalogProvider | Публічний потік відгуків покупців не підтверджено. |
| `get_product_coupons` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Товарний купон, поріг, період і залишок. Дані купонів магазину доступні у get_product_discounts. |
| `get_product_discounts` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Оригінальні coupon_, extra_coupon_, mall_coupon_, clt_cpn_ поля зі збереженням одиниць API. |
| `get_product_url` | — | third-party | потрібен власний CatalogProvider | Відомого канонічного URL у detail немає. Для створення партнерського посилання існує окремий writes.generate_affiliate_link. |
| `get_seller_product` | [pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | seller | реалізовано | Числовий goods_id. SKU, залишки та ціни авторизованого продавця. |
| `get_shop` | [pdd.mall.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.get) | seller | реалізовано | Метод прив’язаний до токена продавця. SDK перевіряє, що повернений mall_id збігається з shop_id. |
| `get_shop_details` | [pdd.mall.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.get) | seller | реалізовано | Поточний авторизований магазин. |
| `get_shop_products` | [pdd.mall.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.get)<br>[pdd.goods.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.list.get) | seller | реалізовано | Перевіряє магазин і обходить сторінки його асортименту. |
| `get_shop_rating` | — | third-party | потрібен власний CatalogProvider | Числовий загальний рейтинг магазину не підтверджено. |
| `get_shop_reviews` | — | third-party | потрібен власний CatalogProvider | Потік відгуків магазину не підтверджено. |
| `search_shops` | — | third-party | потрібен власний CatalogProvider | Пошук по всіх магазинах не підтверджено. |
| `get_categories` | [pdd.goods.cats.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cats.get) | public | реалізовано | Значення parent_id=0 повертає корені. |
| `get_subcategories` | [pdd.goods.cats.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cats.get) | public | реалізовано | Один рівень за parent_cat_id. |
| `get_category_tree` | [pdd.goods.cats.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cats.get) | public | реалізовано | До 4 рівнів. Може потребувати запиту на кожен вузол. Використовуйте parent_id і depth для обмеження обходу. |
| `get_category_attributes` | [pdd.goods.cat.rule.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cat.rule.get) | seller | реалізовано | Правила властивостей для кінцевої категорії продавця. |
| `get_brands` | [pdd.goods.cat.rule.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cat.rule.get)<br>[pdd.goods.template.property.value.search](https://open.pinduoduo.com/application/document/api?id=pdd.goods.template.property.value.search) | seller | реалізовано | Значення атрибута бренду в конкретній кінцевій категорії. Пошук за query потребує ref_pid. |
| `get_commission` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | affiliate | реалізовано | Повертає Decimal як частку: значення promotion_rate 125‰ відповідає 0.125. |
| `get_promotions` | [pdd.ddk.tmc.activity.list](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.tmc.activity.list) | affiliate | реалізовано | Сторінка календаря акцій TMC. Дати у локальному часі Китаю, розмір сторінки ≤50. Платформа обмежує вікно від −6 до +7 днів. |
| `get_affiliate_orders` | [pdd.ddk.order.list.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.order.list.increment.get) | affiliate | реалізовано | Одна сторінка у вікні ≤24 год за останні 90 днів. Для синхронізації від останньої сторінки до першої використовуйте total_count з call. |
| `get_affiliate_statistics` | [pdd.ddk.statistics.data.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.statistics.data.query) | affiliate | реалізовано | Статистика субсидій, statistics_type=1. Період 1 означає сім днів, 2 — календарний місяць. |
| `get_order` | [pdd.order.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.information.get) | seller | реалізовано | Деталі одного замовлення авторизованого продавця, зазвичай за останні три місяці. Сума pay_amount у юанях. |
| `get_logistics_companies` | [pdd.logistics.companies.get](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.companies.get) | seller | реалізовано | Довідник перевізників разом з прапорцем доступності. |
| `writes.generate_affiliate_link` | [pdd.ddk.goods.promotion.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.promotion.url.generate) | affiliate | реалізовано | Явна операція створення. Потрібен p_id та goods_sign_list. Передавайте search_id з результату пошуку за наявності. |
| `search_by_image` | [BatchSearchItemsFrame](https://docs.otapi.net/en/Documentations/Method/BatchSearchItemsFrame) | third-party | OT Commerce adapter | POST https://otapi.net/service-json/BatchSearchItemsFrame · Pinduoduo image-search entitlement, plus an image publisher for local input. |
| `search_by_image_url` | [BatchSearchItemsFrame](https://docs.otapi.net/en/Documentations/Method/BatchSearchItemsFrame) | third-party | OT Commerce adapter | Same endpoint and provider entitlement. Paid live call unverified. |
| `oauth.authorization_url` | [Consent flow](https://open.pinduoduo.com/application/document/browse?idStr=BD3A776A4D41D5F5) | seller / affiliate | official | Consent via https://fuwu.pinduoduo.com/service-market/auth or https://jinbao.pinduoduo.com/open.html and a registered redirect URI. |
| `oauth.exchange_code` | [pdd.pop.auth.token.create](https://open.pinduoduo.com/application/document/api?id=pdd.pop.auth.token.create) | seller / affiliate | official | Router. Requires matching state, code and application credentials. |
| `oauth.refresh_token` | [OAuth guide](https://open.pinduoduo.com/application/document/browse?idStr=BD3A776A4D41D5F5) | seller / affiliate | official | Router, pdd.pop.auth.token.refresh with a valid refresh token. |
| `LocalCatalogIndex.search` | [Image embeddings](https://sbert.net/examples/sentence_transformer/applications/image-search/README.html) | local | catalog index | In-process cosine search over supplied product images. No marketplace permission or network endpoint. |

## 订单API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.erp.order.sync](https://open.pinduoduo.com/application/document/api?id=pdd.erp.order.sync) | Router¹ | seller / `pdd.erp.order.sync` | official | raw RPC | unverified |
| `client.call` | [pdd.mille.query.buy.order.split.bill.amount](https://open.pinduoduo.com/application/document/api?id=pdd.mille.query.buy.order.split.bill.amount) | Router¹ | seller / `pdd.mille.query.buy.order.split.bill.amount` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.account.attachment.upload](https://open.pinduoduo.com/application/document/api?id=pdd.order.account.attachment.upload) | Router / upload¹ | seller / `pdd.order.account.attachment.upload` | official | raw RPC | unverified |
| `client.call` | [pdd.order.basic.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.basic.list.get) | Router¹ | seller / `pdd.order.basic.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.information.get) | Router¹ | seller / `pdd.order.information.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.list.get) | Router¹ | seller / `pdd.order.list.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.merge.ship.order.group](https://open.pinduoduo.com/application/document/api?id=pdd.order.merge.ship.order.group) | Router¹ | seller / `pdd.order.merge.ship.order.group` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.note.update](https://open.pinduoduo.com/application/document/api?id=pdd.order.note.update) | Router¹ | seller / `pdd.order.note.update` | official | raw RPC | unverified |
| `client.call` | [pdd.order.number.list.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.number.list.increment.get) | Router¹ | seller / `pdd.order.number.list.increment.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.promise.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.promise.info.get) | Router¹ | seller / `pdd.order.promise.info.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.promotion.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.promotion.get) | Router¹ | seller / `pdd.order.promotion.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.review.info](https://open.pinduoduo.com/application/document/api?id=pdd.order.review.info) | Router¹ | seller / `pdd.order.review.info` | official | raw RPC | unverified |
| `client.call` | [pdd.order.search.order](https://open.pinduoduo.com/application/document/api?id=pdd.order.search.order) | Router¹ | seller / `pdd.order.search.order` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.service.benefit.update](https://open.pinduoduo.com/application/document/api?id=pdd.order.service.benefit.update) | Router¹ | seller / `pdd.order.service.benefit.update` | official | raw RPC | unverified |
| `client.call` | [pdd.order.specific.order.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.specific.order.information.get) | Router¹ | seller / `pdd.order.specific.order.information.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.status.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.status.get) | Router¹ | seller / `pdd.order.status.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.submall.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.submall.information.get) | Router¹ | seller / `pdd.order.submall.information.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.submall.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.submall.list.get) | Router¹ | seller / `pdd.order.submall.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.order.tradein.info](https://open.pinduoduo.com/application/document/api?id=pdd.order.tradein.info) | Router¹ | seller / `pdd.order.tradein.info` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.tradein.post.sn](https://open.pinduoduo.com/application/document/api?id=pdd.order.tradein.post.sn) | Router¹ | seller / `pdd.order.tradein.post.sn` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.update.address](https://open.pinduoduo.com/application/document/api?id=pdd.order.update.address) | Router¹ | seller / `pdd.order.update.address` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.upload.delivery.feature](https://open.pinduoduo.com/application/document/api?id=pdd.order.upload.delivery.feature) | Router / upload¹ | seller / `pdd.order.upload.delivery.feature` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.upload.delivery.iden.info](https://open.pinduoduo.com/application/document/api?id=pdd.order.upload.delivery.iden.info) | Router / upload¹ | seller / `pdd.order.upload.delivery.iden.info` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.upload.extra.logistics](https://open.pinduoduo.com/application/document/api?id=pdd.order.upload.extra.logistics) | Router / upload¹ | seller / `pdd.order.upload.extra.logistics` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.order.upload.relation.logistics](https://open.pinduoduo.com/application/document/api?id=pdd.order.upload.relation.logistics) | Router / upload¹ | seller / `pdd.order.upload.relation.logistics` | official | raw RPC | unverified |
| `client.call` | [pdd.order.virtual.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.order.virtual.information.get) | Router¹ | seller / `pdd.order.virtual.information.get` | official | raw RPC | unverified |
| `client.call` | [pdd.survey.query.special.survey](https://open.pinduoduo.com/application/document/api?id=pdd.survey.query.special.survey) | Router¹ | seller / `pdd.survey.query.special.survey` | official | raw RPC | unverified |

## 售后API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.nextone.logistics.warehouse.update](https://open.pinduoduo.com/application/document/api?id=pdd.nextone.logistics.warehouse.update) | Router¹ | seller / `pdd.nextone.logistics.warehouse.update` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.rdc.pddgenius.sendgoods.cancel](https://open.pinduoduo.com/application/document/api?id=pdd.rdc.pddgenius.sendgoods.cancel) | Router¹ | seller / `pdd.rdc.pddgenius.sendgoods.cancel` | official | raw RPC | unverified |
| `client.call` | [pdd.refund.address.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.refund.address.list.get) | Router¹ | seller / `pdd.refund.address.list.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.refund.agree](https://open.pinduoduo.com/application/document/api?id=pdd.refund.agree) | Router¹ | seller / `pdd.refund.agree` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.refund.exchange.shipping](https://open.pinduoduo.com/application/document/api?id=pdd.refund.exchange.shipping) | Router¹ | seller / `pdd.refund.exchange.shipping` | official | raw RPC | unverified |
| `client.call` | [pdd.refund.images.get](https://open.pinduoduo.com/application/document/api?id=pdd.refund.images.get) | Router¹ | seller / `pdd.refund.images.get` | official | raw RPC | unverified |
| `client.call` | [pdd.refund.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.refund.information.get) | Router¹ | seller / `pdd.refund.information.get` | official | raw RPC | unverified |
| `client.call` | [pdd.refund.list.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.refund.list.increment.get) | Router¹ | seller / `pdd.refund.list.increment.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.refund.returngoods.agree](https://open.pinduoduo.com/application/document/api?id=pdd.refund.returngoods.agree) | Router¹ | seller / `pdd.refund.returngoods.agree` | official | raw RPC | unverified |
| `client.call` | [pdd.refund.status.check](https://open.pinduoduo.com/application/document/api?id=pdd.refund.status.check) | Router¹ | seller / `pdd.refund.status.check` | official | raw RPC | unverified |

## 物流API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.cross.pack.store.operate.notification](https://open.pinduoduo.com/application/document/api?id=pdd.cross.pack.store.operate.notification) | Router¹ | seller / `pdd.cross.pack.store.operate.notification` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.cross.tail.multi.site.sync](https://open.pinduoduo.com/application/document/api?id=pdd.cross.tail.multi.site.sync) | Router¹ | seller / `pdd.cross.tail.multi.site.sync` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.delivery.receipt.image.upload](https://open.pinduoduo.com/application/document/api?id=pdd.delivery.receipt.image.upload) | Router / upload¹ | seller / `pdd.delivery.receipt.image.upload` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.address.get](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.address.get) | Router¹ | seller / `pdd.logistics.address.get` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.available.company.recommend](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.available.company.recommend) | Router¹ | seller / `pdd.logistics.available.company.recommend` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.companies.get](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.companies.get) | Router¹ | seller / `pdd.logistics.companies.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.isv.trace.notify.sub](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.isv.trace.notify.sub) | Router¹ | seller / `pdd.logistics.isv.trace.notify.sub` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.online.send](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.online.send) | Router¹ | seller / `pdd.logistics.online.send` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.ordertrace.get](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.ordertrace.get) | Router¹ | seller / `pdd.logistics.ordertrace.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.promised.cloud.warehouse.assess](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.promised.cloud.warehouse.assess) | Router¹ | seller / `pdd.logistics.promised.cloud.warehouse.assess` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.tail.express.trace.sync](https://open.pinduoduo.com/application/document/api?id=pdd.tail.express.trace.sync) | Ark¹ | seller / `pdd.tail.express.trace.sync` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.conso.waybill.intercept.apply](https://open.pinduoduo.com/application/document/api?id=pdd.conso.waybill.intercept.apply) | Router¹ | seller / `pdd.conso.waybill.intercept.apply` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.cross.cabinet.recycle.order](https://open.pinduoduo.com/application/document/api?id=pdd.cross.cabinet.recycle.order) | Router¹ | seller / `pdd.cross.cabinet.recycle.order` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.tail.express.sync.jt](https://open.pinduoduo.com/application/document/api?id=pdd.tail.express.sync.jt) | Router¹ | seller / `pdd.tail.express.sync.jt` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.tail.rural.express.trace.sync](https://open.pinduoduo.com/application/document/api?id=pdd.tail.rural.express.trace.sync) | Router¹ | seller / `pdd.tail.rural.express.trace.sync` | official | raw RPC | unverified |

## 虚拟类目API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.service.ticket.contact.virtual.number.get](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.contact.virtual.number.get) | Router¹ | seller / `pdd.service.ticket.contact.virtual.number.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.ticket.express.callback](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.express.callback) | Router¹ | seller / `pdd.service.ticket.express.callback` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.ticket.express.return.get](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.express.return.get) | Router¹ | seller / `pdd.service.ticket.express.return.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.ticket.inspect.callback](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.inspect.callback) | Router¹ | seller / `pdd.service.ticket.inspect.callback` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.ticket.operation.change](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.operation.change) | Router¹ | seller / `pdd.service.ticket.operation.change` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.ticket.result.callback](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.result.callback) | Router¹ | seller / `pdd.service.ticket.result.callback` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.ticket.review.callback](https://open.pinduoduo.com/application/document/api?id=pdd.service.ticket.review.callback) | Router¹ | seller / `pdd.service.ticket.review.callback` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.sim.auth.id.sync](https://open.pinduoduo.com/application/document/api?id=pdd.sim.auth.id.sync) | Router¹ | seller / `pdd.sim.auth.id.sync` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.sim.process.result.notify](https://open.pinduoduo.com/application/document/api?id=pdd.sim.process.result.notify) | Router¹ | seller / `pdd.sim.process.result.notify` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.sim.serial.no.validate](https://open.pinduoduo.com/application/document/api?id=pdd.sim.serial.no.validate) | Router¹ | seller / `pdd.sim.serial.no.validate` | official | raw RPC | unverified |
| `client.call` | [pdd.virtual.game.server.query](https://open.pinduoduo.com/application/document/api?id=pdd.virtual.game.server.query) | Router¹ | seller / `pdd.virtual.game.server.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.virtual.mobile.charge.notify](https://open.pinduoduo.com/application/document/api?id=pdd.virtual.mobile.charge.notify) | Router¹ | seller / `pdd.virtual.mobile.charge.notify` | official | raw RPC | unverified |
| `client.call` | [pdd.warranty.orders.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.warranty.orders.increment.get) | Router¹ | seller / `pdd.warranty.orders.increment.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.sim.direct.order.push](https://open.pinduoduo.com/application/document/api?id=pdd.sim.direct.order.push) | Router¹ | seller / `pdd.sim.direct.order.push` | official | raw RPC | unverified |

## 商品API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.delete.draft.commit](https://open.pinduoduo.com/application/document/api?id=pdd.delete.draft.commit) | Router¹ | seller / `pdd.delete.draft.commit` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.delete.goods.commit](https://open.pinduoduo.com/application/document/api?id=pdd.delete.goods.commit) | Router¹ | seller / `pdd.delete.goods.commit` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.add](https://open.pinduoduo.com/application/document/api?id=pdd.goods.add) | Router¹ | seller / `pdd.goods.add` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.authorization.cats](https://open.pinduoduo.com/application/document/api?id=pdd.goods.authorization.cats) | Router¹ | seller / `pdd.goods.authorization.cats` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.cat.rule.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cat.rule.get) | Router¹ | seller / `pdd.goods.cat.rule.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.cat.template.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cat.template.get) | Router¹ | seller / `pdd.goods.cat.template.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.cats.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cats.get) | Router¹ | public / `pdd.goods.cats.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.certificate.create](https://open.pinduoduo.com/application/document/api?id=pdd.goods.certificate.create) | Router¹ | seller / `pdd.goods.certificate.create` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.certificate.delete](https://open.pinduoduo.com/application/document/api?id=pdd.goods.certificate.delete) | Router¹ | seller / `pdd.goods.certificate.delete` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.certificate.edit](https://open.pinduoduo.com/application/document/api?id=pdd.goods.certificate.edit) | Router¹ | seller / `pdd.goods.certificate.edit` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.certificate.image.upload](https://open.pinduoduo.com/application/document/api?id=pdd.goods.certificate.image.upload) | Router / upload¹ | seller / `pdd.goods.certificate.image.upload` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.certificate.query](https://open.pinduoduo.com/application/document/api?id=pdd.goods.certificate.query) | Router¹ | seller / `pdd.goods.certificate.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.child.sku.edit](https://open.pinduoduo.com/application/document/api?id=pdd.goods.child.sku.edit) | Router¹ | seller / `pdd.goods.child.sku.edit` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.commit.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.commit.detail.get) | Router¹ | seller / `pdd.goods.commit.detail.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.commit.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.commit.list.get) | Router¹ | seller / `pdd.goods.commit.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.commit.status.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.commit.status.get) | Router¹ | seller / `pdd.goods.commit.status.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.country.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.country.get) | Router¹ | seller / `pdd.goods.country.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.cps.mall.unit.change](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cps.mall.unit.change) | Router¹ | seller / `pdd.goods.cps.mall.unit.change` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.cps.mall.unit.query](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cps.mall.unit.query) | Router¹ | seller / `pdd.goods.cps.mall.unit.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.cps.unit.change](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cps.unit.change) | Router¹ | seller / `pdd.goods.cps.unit.change` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.cps.unit.create](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cps.unit.create) | Router¹ | seller / `pdd.goods.cps.unit.create` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.cps.unit.delete](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cps.unit.delete) | Router¹ | seller / `pdd.goods.cps.unit.delete` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.cps.unit.query](https://open.pinduoduo.com/application/document/api?id=pdd.goods.cps.unit.query) | Router¹ | seller / `pdd.goods.cps.unit.query` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.detail.get) | Router¹ | seller / `pdd.goods.detail.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.edit.goods.commit](https://open.pinduoduo.com/application/document/api?id=pdd.goods.edit.goods.commit) | Router¹ | seller / `pdd.goods.edit.goods.commit` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.file.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.file.info.get) | Router¹ | seller / `pdd.goods.file.info.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.filespace.image.upload](https://open.pinduoduo.com/application/document/api?id=pdd.goods.filespace.image.upload) | Upload¹ | seller / `pdd.goods.filespace.image.upload` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.get.relation](https://open.pinduoduo.com/application/document/api?id=pdd.goods.get.relation) | Router¹ | seller / `pdd.goods.get.relation` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.image.upload](https://open.pinduoduo.com/application/document/api?id=pdd.goods.image.upload) | Router / upload¹ | seller / `pdd.goods.image.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.img.upload](https://open.pinduoduo.com/application/document/api?id=pdd.goods.img.upload) | Upload¹ | seller / `pdd.goods.img.upload` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.information.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.information.get) | Router¹ | seller / `pdd.goods.information.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.information.update](https://open.pinduoduo.com/application/document/api?id=pdd.goods.information.update) | Router¹ | seller / `pdd.goods.information.update` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.latest.commit.status.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.latest.commit.status.get) | Router¹ | seller / `pdd.goods.latest.commit.status.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.list.get) | Router¹ | seller / `pdd.goods.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.logistics.ser.template.detail](https://open.pinduoduo.com/application/document/api?id=pdd.goods.logistics.ser.template.detail) | Router¹ | seller / `pdd.goods.logistics.ser.template.detail` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.logistics.ser.template.list](https://open.pinduoduo.com/application/document/api?id=pdd.goods.logistics.ser.template.list) | Router¹ | seller / `pdd.goods.logistics.ser.template.list` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.logistics.template.create](https://open.pinduoduo.com/application/document/api?id=pdd.goods.logistics.template.create) | Router¹ | seller / `pdd.goods.logistics.template.create` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.logistics.template.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.logistics.template.get) | Router¹ | seller / `pdd.goods.logistics.template.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.material.create](https://open.pinduoduo.com/application/document/api?id=pdd.goods.material.create) | Router¹ | seller / `pdd.goods.material.create` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.material.delete](https://open.pinduoduo.com/application/document/api?id=pdd.goods.material.delete) | Router¹ | seller / `pdd.goods.material.delete` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.material.query](https://open.pinduoduo.com/application/document/api?id=pdd.goods.material.query) | Router¹ | seller / `pdd.goods.material.query` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.opt.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.opt.get) | Router¹ | public / `pdd.goods.opt.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.outer.cat.mapping.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.outer.cat.mapping.get) | Router¹ | seller / `pdd.goods.outer.cat.mapping.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.price.check](https://open.pinduoduo.com/application/document/api?id=pdd.goods.price.check) | Router¹ | seller / `pdd.goods.price.check` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.quantity.update](https://open.pinduoduo.com/application/document/api?id=pdd.goods.quantity.update) | Router¹ | seller / `pdd.goods.quantity.update` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.sale.status.set](https://open.pinduoduo.com/application/document/api?id=pdd.goods.sale.status.set) | Router¹ | seller / `pdd.goods.sale.status.set` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.sizespec.class.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.sizespec.class.get) | Router¹ | seller / `pdd.goods.sizespec.class.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.sizespec.meta.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.sizespec.meta.get) | Router¹ | seller / `pdd.goods.sizespec.meta.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.sizespec.templates.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.sizespec.templates.get) | Router¹ | seller / `pdd.goods.sizespec.templates.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.sku.price.update](https://open.pinduoduo.com/application/document/api?id=pdd.goods.sku.price.update) | Router¹ | seller / `pdd.goods.sku.price.update` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.skus.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.skus.get) | Router¹ | seller / `pdd.goods.skus.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.sn.img.upload](https://open.pinduoduo.com/application/document/api?id=pdd.goods.sn.img.upload) | Router / upload¹ | seller / `pdd.goods.sn.img.upload` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.spec.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.spec.get) | Router¹ | seller / `pdd.goods.spec.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.spec.id.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.spec.id.get) | Router¹ | seller / `pdd.goods.spec.id.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.spu.get](https://open.pinduoduo.com/application/document/api?id=pdd.goods.spu.get) | Router¹ | seller / `pdd.goods.spu.get` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.spu.search](https://open.pinduoduo.com/application/document/api?id=pdd.goods.spu.search) | Router¹ | seller / `pdd.goods.spu.search` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.submit.goods.commit](https://open.pinduoduo.com/application/document/api?id=pdd.goods.submit.goods.commit) | Router¹ | seller / `pdd.goods.submit.goods.commit` | official | raw RPC | unverified |
| `client.call` | [pdd.goods.template.property.value.search](https://open.pinduoduo.com/application/document/api?id=pdd.goods.template.property.value.search) | Router¹ | seller / `pdd.goods.template.property.value.search` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.video.upload](https://open.pinduoduo.com/application/document/api?id=pdd.goods.video.upload) | Upload¹ | seller / `pdd.goods.video.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.video.upload.part](https://open.pinduoduo.com/application/document/api?id=pdd.goods.video.upload.part) | Router / upload¹ | seller / `pdd.goods.video.upload.part` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.video.upload.part.complete](https://open.pinduoduo.com/application/document/api?id=pdd.goods.video.upload.part.complete) | Router / upload¹ | seller / `pdd.goods.video.upload.part.complete` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.goods.video.upload.part.init](https://open.pinduoduo.com/application/document/api?id=pdd.goods.video.upload.part.init) | Router / upload¹ | seller / `pdd.goods.video.upload.part.init` | official | raw RPC | unverified |
| `client.call` | [pdd.gooods.sku.measurement.list](https://open.pinduoduo.com/application/document/api?id=pdd.gooods.sku.measurement.list) | Router¹ | seller / `pdd.gooods.sku.measurement.list` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.one.express.cost.template](https://open.pinduoduo.com/application/document/api?id=pdd.one.express.cost.template) | Router¹ | seller / `pdd.one.express.cost.template` | official | raw RPC | unverified |

## 多多客API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.ddk.cashgift.create](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.cashgift.create) | Router¹ | affiliate / `pdd.ddk.cashgift.create` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.cashgift.data.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.cashgift.data.query) | Router¹ | affiliate / `pdd.ddk.cashgift.data.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.cashgift.status.update](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.cashgift.status.update) | Router¹ | affiliate / `pdd.ddk.cashgift.status.update` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.cms.prom.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.cms.prom.url.generate) | Router¹ | affiliate / `pdd.ddk.cms.prom.url.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.detail) | Router¹ | affiliate / `pdd.ddk.goods.detail` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.goods.pid.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.pid.generate) | Router¹ | affiliate / `pdd.ddk.goods.pid.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.goods.pid.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.pid.query) | Router¹ | affiliate / `pdd.ddk.goods.pid.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.goods.promotion.right.auth](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.promotion.right.auth) | Router¹ | affiliate / `pdd.ddk.goods.promotion.right.auth` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.goods.promotion.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.promotion.url.generate) | Router¹ | affiliate / `pdd.ddk.goods.promotion.url.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.goods.recommend.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.recommend.get) | Router¹ | affiliate / `pdd.ddk.goods.recommend.get` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.search) | Router¹ | affiliate / `pdd.ddk.goods.search` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.goods.zs.unit.url.gen](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.goods.zs.unit.url.gen) | Router¹ | affiliate / `pdd.ddk.goods.zs.unit.url.gen` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.member.authority.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.member.authority.query) | Router¹ | affiliate / `pdd.ddk.member.authority.query` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.order.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.order.detail.get) | Router¹ | affiliate / `pdd.ddk.order.detail.get` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.order.list.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.order.list.increment.get) | Router¹ | affiliate / `pdd.ddk.order.list.increment.get` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.order.list.range.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.order.list.range.get) | Router¹ | affiliate / `pdd.ddk.order.list.range.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.pid.mediaid.bind](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.pid.mediaid.bind) | Router¹ | affiliate / `pdd.ddk.pid.mediaid.bind` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.promotion.goods.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.promotion.goods.query) | Router¹ | affiliate / `pdd.ddk.promotion.goods.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.report.img.upload](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.report.img.upload) | Upload¹ | affiliate / `pdd.ddk.report.img.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.report.video.upload](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.report.video.upload) | Upload¹ | affiliate / `pdd.ddk.report.video.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.report.video.upload.part](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.report.video.upload.part) | Upload¹ | affiliate / `pdd.ddk.report.video.upload.part` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.report.video.upload.part.complete](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.report.video.upload.part.complete) | Upload¹ | affiliate / `pdd.ddk.report.video.upload.part.complete` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.report.video.upload.part.init](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.report.video.upload.part.init) | Upload¹ | affiliate / `pdd.ddk.report.video.upload.part.init` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.resource.url.gen](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.resource.url.gen) | Router¹ | affiliate / `pdd.ddk.resource.url.gen` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.rp.prom.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.rp.prom.url.generate) | Router¹ | affiliate / `pdd.ddk.rp.prom.url.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.statistics.data.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.statistics.data.query) | Router¹ | affiliate / `pdd.ddk.statistics.data.query` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.tmc.activity.list](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.tmc.activity.list) | Router¹ | affiliate / `pdd.ddk.tmc.activity.list` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.url.short.parse](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.url.short.parse) | Router¹ | affiliate / `pdd.ddk.url.short.parse` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.weapp.qrcode.url.gen](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.weapp.qrcode.url.gen) | Router¹ | affiliate / `pdd.ddk.weapp.qrcode.url.gen` | official | raw RPC | unverified |

## 多多客工具API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.ddk.all.order.list.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.all.order.list.increment.get) | Router¹ | affiliate / `pdd.ddk.all.order.list.increment.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.cashgift.create](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.cashgift.create) | Router¹ | affiliate / `pdd.ddk.oauth.cashgift.create` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.cashgift.status.update](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.cashgift.status.update) | Router¹ | affiliate / `pdd.ddk.oauth.cashgift.status.update` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.cms.prom.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.cms.prom.url.generate) | Router¹ | affiliate / `pdd.ddk.oauth.cms.prom.url.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.goods.detail](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.detail) | Router¹ | affiliate / `pdd.ddk.oauth.goods.detail` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.goods.pid.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.pid.generate) | Router¹ | affiliate / `pdd.ddk.oauth.goods.pid.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.goods.pid.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.pid.query) | Router¹ | affiliate / `pdd.ddk.oauth.goods.pid.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.goods.prom.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.prom.url.generate) | Router¹ | affiliate / `pdd.ddk.oauth.goods.prom.url.generate` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.goods.recommend.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.recommend.get) | Router¹ | affiliate / `pdd.ddk.oauth.goods.recommend.get` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.goods.search](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.search) | Router¹ | affiliate / `pdd.ddk.oauth.goods.search` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.goods.zs.unit.url.gen](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.goods.zs.unit.url.gen) | Router¹ | affiliate / `pdd.ddk.oauth.goods.zs.unit.url.gen` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.member.authority.query](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.member.authority.query) | Router¹ | affiliate / `pdd.ddk.oauth.member.authority.query` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.order.detail.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.order.detail.get) | Router¹ | affiliate / `pdd.ddk.oauth.order.detail.get` | official | raw RPC | unverified |
| `client.call` | [pdd.ddk.oauth.order.list.increment.get](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.order.list.increment.get) | Router¹ | affiliate / `pdd.ddk.oauth.order.list.increment.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.pid.mediaid.bind](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.pid.mediaid.bind) | Router¹ | affiliate / `pdd.ddk.oauth.pid.mediaid.bind` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.resource.url.gen](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.resource.url.gen) | Router¹ | affiliate / `pdd.ddk.oauth.resource.url.gen` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.rp.prom.url.generate](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.rp.prom.url.generate) | Router¹ | affiliate / `pdd.ddk.oauth.rp.prom.url.generate` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ddk.oauth.weapp.qrcode.url.gen](https://open.pinduoduo.com/application/document/api?id=pdd.ddk.oauth.weapp.qrcode.url.gen) | Router¹ | affiliate / `pdd.ddk.oauth.weapp.qrcode.url.gen` | official | raw RPC | unverified |

## 营销API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.promotion.goods.coupon.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.goods.coupon.list.get) | Router¹ | seller / `pdd.promotion.goods.coupon.list.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.promotion.limited.activity.cancel](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.limited.activity.cancel) | Router¹ | seller / `pdd.promotion.limited.activity.cancel` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.promotion.limited.activity.create](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.limited.activity.create) | Router¹ | seller / `pdd.promotion.limited.activity.create` | official | raw RPC | unverified |
| `client.call` | [pdd.promotion.limited.discount.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.limited.discount.list.get) | Router¹ | seller / `pdd.promotion.limited.discount.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.promotion.limited.qualified.goods.get](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.limited.qualified.goods.get) | Router¹ | seller / `pdd.promotion.limited.qualified.goods.get` | official | raw RPC | unverified |
| `client.call` | [pdd.promotion.limited.qualified.sku.get](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.limited.qualified.sku.get) | Router¹ | seller / `pdd.promotion.limited.qualified.sku.get` | official | raw RPC | unverified |
| `client.call` | [pdd.promotion.merchant.coupon.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.promotion.merchant.coupon.list.get) | Router¹ | seller / `pdd.promotion.merchant.coupon.list.get` | official | raw RPC | unverified |

## 卡券API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.reserved.medicine.logistics.upload](https://open.pinduoduo.com/application/document/api?id=pdd.reserved.medicine.logistics.upload) | Router / upload¹ | seller / `pdd.reserved.medicine.logistics.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.appointment.info.send](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.appointment.info.send) | Router¹ | seller / `pdd.voucher.appointment.info.send` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.ota.card.prepare.verification](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.ota.card.prepare.verification) | Router¹ | seller / `pdd.voucher.ota.card.prepare.verification` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.ota.card.verification](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.ota.card.verification) | Router¹ | seller / `pdd.voucher.ota.card.verification` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.physical.goods.send](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.physical.goods.send) | Router¹ | seller / `pdd.voucher.physical.goods.send` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.realtime.verify.sync](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.realtime.verify.sync) | Router¹ | seller / `pdd.voucher.realtime.verify.sync` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.virtual.card.batch.add](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.virtual.card.batch.add) | Router¹ | seller / `pdd.voucher.virtual.card.batch.add` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.virtual.card.verification](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.virtual.card.verification) | Router¹ | seller / `pdd.voucher.virtual.card.verification` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.voucher.complain](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.voucher.complain) | Router¹ | seller / `pdd.voucher.voucher.complain` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.voucher.voucher.info.send](https://open.pinduoduo.com/application/document/api?id=pdd.voucher.voucher.info.send) | Router¹ | seller / `pdd.voucher.voucher.info.send` | official | raw RPC | unverified |

## 发票服务API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.einvoice.info.query](https://open.pinduoduo.com/application/document/api?id=pdd.einvoice.info.query) | Router¹ | seller / `pdd.einvoice.info.query` | official | raw RPC | unverified |
| `client.call` | [pdd.invoice.application.query](https://open.pinduoduo.com/application/document/api?id=pdd.invoice.application.query) | Router¹ | seller / `pdd.invoice.application.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.invoice.detail.invalid](https://open.pinduoduo.com/application/document/api?id=pdd.invoice.detail.invalid) | Router¹ | seller / `pdd.invoice.detail.invalid` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.invoice.detail.upload](https://open.pinduoduo.com/application/document/api?id=pdd.invoice.detail.upload) | Router / upload¹ | seller / `pdd.invoice.detail.upload` | official | raw RPC | unverified |

## 店铺API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.mall.cps.protocol.status.query](https://open.pinduoduo.com/application/document/api?id=pdd.mall.cps.protocol.status.query) | Router¹ | seller / `pdd.mall.cps.protocol.status.query` | official | raw RPC | unverified |
| `client.call` | [pdd.mall.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.get) | Router¹ | seller / `pdd.mall.info.get` | official | raw RPC | unverified |
| `client.call` | [pdd.mall.notification.type.show.check](https://open.pinduoduo.com/application/document/api?id=pdd.mall.notification.type.show.check) | Router¹ | seller / `pdd.mall.notification.type.show.check` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.trace.source.upload.code.info](https://open.pinduoduo.com/application/document/api?id=pdd.trace.source.upload.code.info) | Ark¹ | seller / `pdd.trace.source.upload.code.info` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.trace.source.upload.plan.info](https://open.pinduoduo.com/application/document/api?id=pdd.trace.source.upload.plan.info) | Ark¹ | seller / `pdd.trace.source.upload.plan.info` | official | raw RPC | unverified |
| `client.call` | [pdd.trace.source.query.goods.info](https://open.pinduoduo.com/application/document/api?id=pdd.trace.source.query.goods.info) | Ark¹ | seller / `pdd.trace.source.query.goods.info` | official | raw RPC | unverified |

## 工具API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.open.decrypt.batch](https://open.pinduoduo.com/application/document/api?id=pdd.open.decrypt.batch) | Router¹ | seller / `pdd.open.decrypt.batch` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.open.decrypt.mask.batch](https://open.pinduoduo.com/application/document/api?id=pdd.open.decrypt.mask.batch) | Router¹ | seller / `pdd.open.decrypt.mask.batch` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.open.kms.encrypt.batch](https://open.pinduoduo.com/application/document/api?id=pdd.open.kms.encrypt.batch) | Router¹ | seller / `pdd.open.kms.encrypt.batch` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.open.virtual.number.check](https://open.pinduoduo.com/application/document/api?id=pdd.open.virtual.number.check) | Router¹ | seller / `pdd.open.virtual.number.check` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.pop.auth.token.create](https://open.pinduoduo.com/application/document/api?id=pdd.pop.auth.token.create) | Router¹ | seller / `pdd.pop.auth.token.create` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.pop.mall.bind.relation.report](https://open.pinduoduo.com/application/document/api?id=pdd.pop.mall.bind.relation.report) | Router¹ | seller / `pdd.pop.mall.bind.relation.report` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.pop.mall.bind.ticket.get](https://open.pinduoduo.com/application/document/api?id=pdd.pop.mall.bind.ticket.get) | Router¹ | seller / `pdd.pop.mall.bind.ticket.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.pop.mall.bind.token.get](https://open.pinduoduo.com/application/document/api?id=pdd.pop.mall.bind.token.get) | Router¹ | seller / `pdd.pop.mall.bind.token.get` | official | raw RPC | unverified |
| `client.call` | [pdd.time.get](https://open.pinduoduo.com/application/document/api?id=pdd.time.get) | Router¹ | public / `pdd.time.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.conso.trck.relation.sync](https://open.pinduoduo.com/application/document/api?id=pdd.conso.trck.relation.sync) | Router¹ | seller / `pdd.conso.trck.relation.sync` | official | raw RPC | unverified |

## 仓储API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.express.add.depot](https://open.pinduoduo.com/application/document/api?id=pdd.express.add.depot) | Router¹ | seller / `pdd.express.add.depot` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.express.change.depot.info](https://open.pinduoduo.com/application/document/api?id=pdd.express.change.depot.info) | Router¹ | seller / `pdd.express.change.depot.info` | official | raw RPC | unverified |
| `client.call` | [pdd.express.depot.info.get](https://open.pinduoduo.com/application/document/api?id=pdd.express.depot.info.get) | Router¹ | seller / `pdd.express.depot.info.get` | official | raw RPC | unverified |
| `client.call` | [pdd.express.depot.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.express.depot.list.get) | Router¹ | seller / `pdd.express.depot.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.express.search.depot](https://open.pinduoduo.com/application/document/api?id=pdd.express.search.depot) | Router¹ | seller / `pdd.express.search.depot` | official | raw RPC | unverified |
| `client.call` | [pdd.stock.goods.id.to.sku.query](https://open.pinduoduo.com/application/document/api?id=pdd.stock.goods.id.to.sku.query) | Router¹ | seller / `pdd.stock.goods.id.to.sku.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.stock.ware.create](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.create) | Router¹ | seller / `pdd.stock.ware.create` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.stock.ware.delete](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.delete) | Router¹ | seller / `pdd.stock.ware.delete` | official | raw RPC | unverified |
| `client.call` | [pdd.stock.ware.detail.query](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.detail.query) | Router¹ | seller / `pdd.stock.ware.detail.query` | official | raw RPC | unverified |
| `client.call` | [pdd.stock.ware.info.list](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.info.list) | Router¹ | seller / `pdd.stock.ware.info.list` | official | raw RPC | unverified |
| `client.call` | [pdd.stock.ware.list](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.list) | Router¹ | seller / `pdd.stock.ware.list` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.stock.ware.move](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.move) | Router¹ | seller / `pdd.stock.ware.move` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.stock.ware.sku.update](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.sku.update) | Router¹ | seller / `pdd.stock.ware.sku.update` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.stock.ware.update](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.update) | Router¹ | seller / `pdd.stock.ware.update` | official | raw RPC | unverified |
| `client.call` | [pdd.stock.ware.warehouse.query](https://open.pinduoduo.com/application/document/api?id=pdd.stock.ware.warehouse.query) | Router¹ | seller / `pdd.stock.ware.warehouse.query` | official | raw RPC | unverified |

## 消息服务API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.pmc.accrue.query](https://open.pinduoduo.com/application/document/api?id=pdd.pmc.accrue.query) | Router¹ | seller / `pdd.pmc.accrue.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.pmc.user.cancel](https://open.pinduoduo.com/application/document/api?id=pdd.pmc.user.cancel) | Router¹ | seller / `pdd.pmc.user.cancel` | official | raw RPC | unverified |
| `client.call` | [pdd.pmc.user.get](https://open.pinduoduo.com/application/document/api?id=pdd.pmc.user.get) | Router¹ | seller / `pdd.pmc.user.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.pmc.user.permit](https://open.pinduoduo.com/application/document/api?id=pdd.pmc.user.permit) | Router¹ | seller / `pdd.pmc.user.permit` | official | raw RPC | unverified |

## 电子面单API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.cloud.print](https://open.pinduoduo.com/application/document/api?id=pdd.cloud.print) | Router¹ | seller / `pdd.cloud.print` | official | raw RPC | unverified |
| `client.call` | [pdd.cloud.print.task.query](https://open.pinduoduo.com/application/document/api?id=pdd.cloud.print.task.query) | Router¹ | seller / `pdd.cloud.print.task.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.cloud.print.verify.code](https://open.pinduoduo.com/application/document/api?id=pdd.cloud.print.verify.code) | Router¹ | seller / `pdd.cloud.print.verify.code` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.cloud.printer.bind](https://open.pinduoduo.com/application/document/api?id=pdd.cloud.printer.bind) | Router¹ | seller / `pdd.cloud.printer.bind` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.cloud.printer.setting](https://open.pinduoduo.com/application/document/api?id=pdd.cloud.printer.setting) | Router¹ | seller / `pdd.cloud.printer.setting` | official | raw RPC | unverified |
| `client.call` | [pdd.cloud.printer.status.query](https://open.pinduoduo.com/application/document/api?id=pdd.cloud.printer.status.query) | Router¹ | seller / `pdd.cloud.printer.status.query` | official | raw RPC | unverified |
| `client.call` | [pdd.cloudprint.customares.get](https://open.pinduoduo.com/application/document/api?id=pdd.cloudprint.customares.get) | Router¹ | seller / `pdd.cloudprint.customares.get` | official | raw RPC | unverified |
| `client.call` | [pdd.cloudprint.stdtemplates.get](https://open.pinduoduo.com/application/document/api?id=pdd.cloudprint.stdtemplates.get) | Router¹ | seller / `pdd.cloudprint.stdtemplates.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.waybill.cancel](https://open.pinduoduo.com/application/document/api?id=pdd.waybill.cancel) | Router¹ | seller / `pdd.waybill.cancel` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.waybill.get](https://open.pinduoduo.com/application/document/api?id=pdd.waybill.get) | Router¹ | seller / `pdd.waybill.get` | official | raw RPC | unverified |
| `client.call` | [pdd.waybill.query.by.waybillcode](https://open.pinduoduo.com/application/document/api?id=pdd.waybill.query.by.waybillcode) | Router¹ | seller / `pdd.waybill.query.by.waybillcode` | official | raw RPC | unverified |
| `client.call` | [pdd.waybill.search](https://open.pinduoduo.com/application/document/api?id=pdd.waybill.search) | Router¹ | seller / `pdd.waybill.search` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.waybill.update](https://open.pinduoduo.com/application/document/api?id=pdd.waybill.update) | Router¹ | seller / `pdd.waybill.update` | official | raw RPC | unverified |

## 财务API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.finance.balance.daily.bill.url.get](https://open.pinduoduo.com/application/document/api?id=pdd.finance.balance.daily.bill.url.get) | Router¹ | seller / `pdd.finance.balance.daily.bill.url.get` | official | raw RPC | unverified |

## 短信服务API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.open.msg.service.send.express.msg](https://open.pinduoduo.com/application/document/api?id=pdd.open.msg.service.send.express.msg) | Router¹ | seller / `pdd.open.msg.service.send.express.msg` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.open.msg.send.result.receive](https://open.pinduoduo.com/application/document/api?id=pdd.open.msg.send.result.receive) | Router¹ | seller / `pdd.open.msg.send.result.receive` | official | raw RPC | unverified |

## 服务市场API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.servicemarket.contract.search](https://open.pinduoduo.com/application/document/api?id=pdd.servicemarket.contract.search) | Router¹ | seller / `pdd.servicemarket.contract.search` | official | raw RPC | unverified |
| `client.call` | [pdd.servicemarket.settlementbill.get](https://open.pinduoduo.com/application/document/api?id=pdd.servicemarket.settlementbill.get) | Router¹ | seller / `pdd.servicemarket.settlementbill.get` | official | raw RPC | unverified |
| `client.call` | [pdd.servicemarket.tradelist.get](https://open.pinduoduo.com/application/document/api?id=pdd.servicemarket.tradelist.get) | Router¹ | seller / `pdd.servicemarket.tradelist.get` | official | raw RPC | unverified |
| `client.call` | [pdd.vas.order.search](https://open.pinduoduo.com/application/document/api?id=pdd.vas.order.search) | Router¹ | seller / `pdd.vas.order.search` | official | raw RPC | unverified |

## 短信供应商API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.sms.detailbill.push](https://open.pinduoduo.com/application/document/api?id=pdd.sms.detailbill.push) | Router¹ | seller / `pdd.sms.detailbill.push` | official | raw RPC | unverified |

## 电子面单代打API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.fds.order.get](https://open.pinduoduo.com/application/document/api?id=pdd.fds.order.get) | Router¹ | seller / `pdd.fds.order.get` | official | raw RPC | unverified |
| `client.call` | [pdd.fds.order.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.fds.order.list.get) | Router¹ | seller / `pdd.fds.order.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.fds.role.get](https://open.pinduoduo.com/application/document/api?id=pdd.fds.role.get) | Router¹ | seller / `pdd.fds.role.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.fds.waybill.cancel](https://open.pinduoduo.com/application/document/api?id=pdd.fds.waybill.cancel) | Router¹ | seller / `pdd.fds.waybill.cancel` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.fds.waybill.get](https://open.pinduoduo.com/application/document/api?id=pdd.fds.waybill.get) | Router¹ | seller / `pdd.fds.waybill.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.fds.waybill.return](https://open.pinduoduo.com/application/document/api?id=pdd.fds.waybill.return) | Router¹ | seller / `pdd.fds.waybill.return` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.fds.waybill.return.slave](https://open.pinduoduo.com/application/document/api?id=pdd.fds.waybill.return.slave) | Router¹ | seller / `pdd.fds.waybill.return.slave` | official | raw RPC | unverified |

## 门店API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.mall.info.group.add.store.post](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.group.add.store.post) | Router¹ | seller / `pdd.mall.info.group.add.store.post` | official | raw RPC | unverified |
| `client.call` | [pdd.mall.info.group.list.store.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.group.list.store.get) | Router¹ | seller / `pdd.mall.info.group.list.store.get` | official | raw RPC | unverified |
| `client.call` | [pdd.mall.info.group.query.post](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.group.query.post) | Router¹ | seller / `pdd.mall.info.group.query.post` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.mall.info.group.remove.store.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.group.remove.store.get) | Router¹ | seller / `pdd.mall.info.group.remove.store.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.mall.info.store.create.post.nopoi](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.store.create.post.nopoi) | Router¹ | seller / `pdd.mall.info.store.create.post.nopoi` | official | raw RPC | unverified |
| `client.call` | [pdd.mall.info.store.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.store.get) | Router¹ | seller / `pdd.mall.info.store.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.mall.info.store.update.post.nopoi](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.store.update.post.nopoi) | Router¹ | seller / `pdd.mall.info.store.update.post.nopoi` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.qrpay.payee.register](https://open.pinduoduo.com/application/document/api?id=pdd.qrpay.payee.register) | Router¹ | seller / `pdd.qrpay.payee.register` | official | raw RPC | unverified |

## 多多国际API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.customs.send.goods.record](https://open.pinduoduo.com/application/document/api?id=pdd.customs.send.goods.record) | Router¹ | seller / `pdd.customs.send.goods.record` | official | raw RPC | unverified |
| `client.call` | [pdd.mall.info.bonded.warehouse.get](https://open.pinduoduo.com/application/document/api?id=pdd.mall.info.bonded.warehouse.get) | Router¹ | seller / `pdd.mall.info.bonded.warehouse.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.oversea.clearance.get](https://open.pinduoduo.com/application/document/api?id=pdd.oversea.clearance.get) | Router¹ | seller / `pdd.oversea.clearance.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.oversea.declaration.fail.notify](https://open.pinduoduo.com/application/document/api?id=pdd.oversea.declaration.fail.notify) | Router¹ | seller / `pdd.oversea.declaration.fail.notify` | official | raw RPC | unverified |

## 旅游门票API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.ticket.areacode.get](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.areacode.get) | Router¹ | seller / `pdd.ticket.areacode.get` | official | raw RPC | unverified |
| `client.call` | [pdd.ticket.goods.query](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.goods.query) | Router¹ | seller / `pdd.ticket.goods.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ticket.goods.upload](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.goods.upload) | Router / upload¹ | seller / `pdd.ticket.goods.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ticket.order.create.notifycation](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.order.create.notifycation) | Router¹ | seller / `pdd.ticket.order.create.notifycation` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ticket.order.refund.notifycation](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.order.refund.notifycation) | Router¹ | seller / `pdd.ticket.order.refund.notifycation` | official | raw RPC | unverified |
| `client.call` | [pdd.ticket.scenic.get](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.scenic.get) | Router¹ | seller / `pdd.ticket.scenic.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ticket.sku.rule.add](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.sku.rule.add) | Router¹ | seller / `pdd.ticket.sku.rule.add` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ticket.sku.rule.edit](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.sku.rule.edit) | Router¹ | seller / `pdd.ticket.sku.rule.edit` | official | raw RPC | unverified |
| `client.call` | [pdd.ticket.sku.rule.get](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.sku.rule.get) | Router¹ | seller / `pdd.ticket.sku.rule.get` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.ticket.verification.notifycation](https://open.pinduoduo.com/application/document/api?id=pdd.ticket.verification.notifycation) | Router¹ | seller / `pdd.ticket.verification.notifycation` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.service.aftersales.appoint.notify](https://open.pinduoduo.com/application/document/api?id=pdd.service.aftersales.appoint.notify) | Router¹ | seller / `pdd.service.aftersales.appoint.notify` | official | raw RPC | unverified |

## 自媒体API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.writes.call` | [pdd.live.img.mall.upload](https://open.pinduoduo.com/application/document/api?id=pdd.live.img.mall.upload) | Router / upload¹ | seller / `pdd.live.img.mall.upload` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.live.video.mall.create](https://open.pinduoduo.com/application/document/api?id=pdd.live.video.mall.create) | Router¹ | seller / `pdd.live.video.mall.create` | official | raw RPC | unverified |
| `client.call` | [pdd.live.video.mall.querymallvideoauditstatus](https://open.pinduoduo.com/application/document/api?id=pdd.live.video.mall.querymallvideoauditstatus) | Router¹ | seller / `pdd.live.video.mall.querymallvideoauditstatus` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.live.video.mall.upload.part](https://open.pinduoduo.com/application/document/api?id=pdd.live.video.mall.upload.part) | Router / upload¹ | seller / `pdd.live.video.mall.upload.part` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.live.video.mall.upload.part.complete](https://open.pinduoduo.com/application/document/api?id=pdd.live.video.mall.upload.part.complete) | Router / upload¹ | seller / `pdd.live.video.mall.upload.part.complete` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.live.video.mall.upload.part.init](https://open.pinduoduo.com/application/document/api?id=pdd.live.video.mall.upload.part.init) | Router / upload¹ | seller / `pdd.live.video.mall.upload.part.init` | official | raw RPC | unverified |

## 视频推荐API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.vivodeskwindow.queryresources](https://open.pinduoduo.com/application/document/api?id=pdd.vivodeskwindow.queryresources) | Router¹ | seller / `pdd.vivodeskwindow.queryresources` | official | raw RPC | unverified |

## 方舟数据传输API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.erp.order.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.erp.order.list.get) | Ark¹ | seller / `pdd.erp.order.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.erp.oub.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.erp.oub.list.get) | Ark¹ | seller / `pdd.erp.oub.list.get` | official | raw RPC | unverified |
| `client.call` | [pdd.erp.refund.list.get](https://open.pinduoduo.com/application/document/api?id=pdd.erp.refund.list.get) | Ark¹ | seller / `pdd.erp.refund.list.get` | official | raw RPC | unverified |

## 商家寄件API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|
| `client.call` | [pdd.logistics.onlinedelivery.courier.query](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.courier.query) | Router¹ | seller / `pdd.logistics.onlinedelivery.courier.query` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.payment.status](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.payment.status) | Router¹ | seller / `pdd.logistics.onlinedelivery.payment.status` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.predict.price](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.predict.price) | Router¹ | seller / `pdd.logistics.onlinedelivery.predict.price` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.receipt.cancel](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.cancel) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.cancel` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.receipt.cancel.audit](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.cancel.audit) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.cancel.audit` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.receipt.create](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.create) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.create` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.receipt.detail](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.detail) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.detail` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.receipt.list](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.list) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.list` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.receipt.not.pay.list](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.not.pay.list) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.not.pay.list` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.receipt.trigger.pay](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.trigger.pay) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.trigger.pay` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.send.address.query](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.send.address.query) | Router¹ | seller / `pdd.logistics.onlinedelivery.send.address.query` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.subsiby.weight.appeal](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.subsiby.weight.appeal) | Router¹ | seller / `pdd.logistics.onlinedelivery.subsiby.weight.appeal` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.receipt.cancel.apply](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.receipt.cancel.apply) | Router¹ | seller / `pdd.logistics.onlinedelivery.receipt.cancel.apply` | official | raw RPC | unverified |
| `client.call` | [pdd.logistics.onlinedelivery.subsiby.appeal.result](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.subsiby.appeal.result) | Router¹ | seller / `pdd.logistics.onlinedelivery.subsiby.appeal.result` | official | raw RPC | unverified |
| `client.writes.call` | [pdd.logistics.onlinedelivery.subsiby.shipbill.send](https://open.pinduoduo.com/application/document/api?id=pdd.logistics.onlinedelivery.subsiby.shipbill.send) | Router¹ | seller / `pdd.logistics.onlinedelivery.subsiby.shipbill.send` | official | raw RPC | unverified |

## 先鉴后发API

| Python function | RPC method and documentation | Endpoint | Access / required scope | Provider | Implementation | Live business call |
|---|---|---|---|---|---|---|

¹ Router: `https://gw-api.pinduoduo.com/api/router`. File transport: `https://gw-upload.pinduoduo.com/api/upload`. Ark: `https://ark-api.pinduoduo.com/ark/router`. The request schema determines whether a field is a file or a string. OAuth refresh is additionally available through the OAuth helper.

Field-level documentation may require portal login. Third-party source cross-checks included [whalesky-labs](https://github.com/whalesky-labs/pdd-sdk-php) and [bububa](https://github.com/bububa/openpdd).
