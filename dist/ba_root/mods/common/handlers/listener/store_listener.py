from ... import event
from models.store import StoreItem


@event.suscribe('add_item_store')
def handle_store_add_item_event(item: StoreItem):
    print(f'{item.name} Has Been Added Succesfully!')


@event.suscribe('add_item_store')
def handle_batch_store_item_event(result):
    print(result)
