from pinduoduo import PinduoduoClient

with PinduoduoClient.from_env() as client:
    for product in client.search_by_text("RTX 4060", limit=50):
        print(product.id, product.title, product.min_price, product.currency)
